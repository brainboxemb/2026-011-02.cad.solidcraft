"""Exploratory same-container A/B benchmark; never used for publication."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event, Thread
from time import perf_counter


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def _text(path: str):
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def _cpu_usec():
    value = _text("/sys/fs/cgroup/cpu.stat")
    if value:
        for line in value.splitlines():
            key, number = line.split()
            if key == "usage_usec":
                return int(number)
    return None


def _memory_bytes():
    value = _text("/sys/fs/cgroup/memory.current")
    return int(value) if value is not None else None


def _sample_memory(stop, samples):
    while not stop.is_set():
        value = _memory_bytes()
        if value is not None:
            samples.append(value)
        stop.wait(0.1)


def signature(root: Path, plan: dict, performance: dict, sessions: dict) -> dict:
    """Compare exact model, verification, ray and observed command inventory."""
    expected = [r["id"] for r in plan["models"]]
    if (performance["status"] != "passed" or sessions["status"] != "passed"
            or performance["source_sha"] != plan["source_sha"]
            or performance["forge"] != plan["forge"]
            or performance["solidcraft"] != plan["solidcraft"]
            or [m["id"] for m in performance["models"]] != expected
            or sessions["version_probe_invocations"] != 1):
        raise RuntimeError("benchmark qualification inventory mismatch")
    profiles = {m["id"]: m for m in performance["models"]}
    result = {}
    for row in plan["models"]:
        variant = row["id"]
        commands = root / row["commands"]
        directory = commands.parent
        native = _json(commands)
        geometry = _json(directory / "measurements.json")
        observed = {
            "commands": [c["command"] for c in native["commands"]],
            "body_count": len(geometry),
            "closed": [body["closed"] for body in geometry],
            "rpc": {name: {"count": v["count"], "items": v.get("items", 0)}
                    for name, v in profiles[variant]["direct_rpc"].items()},
        }
        if profiles[variant]["status"] != "passed":
            raise RuntimeError(f"unqualified model {variant}")
        params_path = directory / "parameter-verification.json"
        if params_path.is_file():
            params = _json(params_path)
            if params["status"] != "passed":
                raise RuntimeError(f"unqualified parameter verification {variant}")
            observed["parameter_edits"] = len(params["edits"])
        ref_path = directory / "reference-comparison.json"
        if ref_path.is_file():
            ref = _json(ref_path)
            if ref["status"] != "passed" or ref["comparison"]["identical"] is not True:
                raise RuntimeError(f"unqualified reference comparison {variant}")
            observed["reference_git_blob"] = ref["reference_git_blob"]
        artifacts = [p for p in row["native"].values() if p]
        artifacts += [s["path"] for s in row.get("snapshots", [])]
        for path in artifacts:
            target = root / path
            if not target.is_file() or target.stat().st_size == 0:
                raise RuntimeError(f"missing benchmark artifact: {path}")
        observed["artifacts"] = artifacts
        result[variant] = observed
    snapshots = sorted(str(Path(s["path"]).relative_to(root)) for s in sessions["native_snapshots"])
    return {"variants": result, "snapshots": snapshots,
            "snapshot_cli_invocations": len(sessions["snapshot_cli_invocations"])}


def benchmark(plan_path: Path) -> None:
    plan = _json(plan_path)
    root = plan_path.parent
    log_root = root / "native-benchmark-logs"
    log_root.mkdir()
    sequence = [1, 3, 2, 4, 1]
    result = {
        "schema": 1, "source_sha": plan["source_sha"],
        "forge": plan["forge"], "solidcraft": plan["solidcraft"],
        "cpu_count": os.cpu_count(),
        "cpu_affinity": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        "cpu_quota": _text("/sys/fs/cgroup/cpu.max"),
        "memory_limit": _text("/sys/fs/cgroup/memory.max"),
        "sequence": sequence, "runs": [],
    }
    baseline = None
    for index, count in enumerate(sequence, 1):
        record = {"index": index, "requested_workers": count, "status": "failed"}
        result["runs"].append(record)
        name = f"run-{index}-workers-{count}"
        print(f"Native benchmark starting {name}", flush=True)
        try:
            with tempfile.TemporaryDirectory(prefix=name + "-", dir=root) as tmp:
                work = Path(tmp)
                local_plan = work / "build-plan.json"
                _write(local_plan, {**plan, "execution": {"native_workers": count}})
                stop = Event()
                samples = []
                thread = Thread(target=_sample_memory, args=(stop, samples), daemon=True)
                cpu_start = _cpu_usec()
                started = perf_counter()
                thread.start()
                try:
                    with (log_root / f"{name}.log").open("w", encoding="utf-8") as log:
                        subprocess.run([sys.executable, "-m", "cad_model_build.runtime",
                                        "--plan", str(local_plan)], stdout=log,
                                       stderr=subprocess.STDOUT, check=True)
                finally:
                    stop.set()
                    thread.join()
                    record["wall_seconds"] = perf_counter() - started
                    record["sampled_cgroup_peak_bytes"] = max(samples) if samples else None
                    cpu_end = _cpu_usec()
                    record["cgroup_cpu_seconds"] = ((cpu_end - cpu_start) / 1e6
                        if cpu_start is not None and cpu_end is not None else None)
                    for filename in ("performance.json", "native-batch-sessions.json"):
                        if (work / filename).is_file():
                            shutil.copyfile(work / filename, log_root / f"{name}-{filename}")
                profile = _json(work / "performance.json")
                sessions = _json(work / "native-batch-sessions.json")
                observed = signature(work, plan, profile, sessions)
                _write(log_root / f"{name}-signature.json", observed)
                if baseline is None:
                    baseline = observed
                elif observed != baseline:
                    raise RuntimeError("benchmark signature differs from serial baseline")
                record.update(
                    status="passed", native_seconds=profile["elapsed_seconds"],
                    actual_workers=len(sessions.get("workers", [])) or 1,
                    native_processes=len(sessions["process_starts"]),
                    variant_count=len(profile["models"]),
                    edits=sum(v.get("parameter_edits", 0) for v in observed["variants"].values()),
                    rays=sum(v["rpc"].get("view.pick", {}).get("items", 0)
                             for v in observed["variants"].values()),
                    snapshots=len(observed["snapshots"]),
                    signature_sha256=hashlib.sha256(json.dumps(observed, sort_keys=True).encode()).hexdigest(),
                    worker_seconds=[w["elapsed_seconds"] for w in profile.get("workers", [])],
                )
        except Exception as exc:
            record["error"] = str(exc)
            path = log_root / f"{name}.log"
            if path.is_file():
                print("\n".join(path.read_text(errors="replace").splitlines()[-12:]), flush=True)
        _write(root / "native-benchmark.json", result)
        print(f"Native benchmark result: {json.dumps(record)}", flush=True)
    result["status"] = "passed" if all(r["status"] == "passed" for r in result["runs"]) else "failed"
    _write(root / "native-benchmark.json", result)
    print(f"Native benchmark summary: {json.dumps(result)}", flush=True)
    if result["status"] != "passed":
        raise RuntimeError("native benchmark failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    benchmark(parser.parse_args().plan)
