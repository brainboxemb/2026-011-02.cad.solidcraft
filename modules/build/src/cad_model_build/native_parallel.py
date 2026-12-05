"""Measured, dependency-safe native shards in a single pinned runtime."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from .performance import runtime_environment


def partition(rows: list[dict], count: int, weights: dict[str, float]) -> list[list[dict]]:
    """Schedule independent variants longest-first; keep selected dependencies together.

    Only generated-artifact dependencies require co-location. Source-only
    dependencies still select affected consumers and order the original plan.
    """
    if type(count) is not int or not 1 <= count <= 4:
        raise ValueError("invalid native worker count")
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate native variant")
    if not rows:
        return []
    if any(type(w) not in (int, float) or not math.isfinite(w) or w <= 0
           for w in weights.values()):
        raise ValueError("invalid native scheduling weights")
    owners = defaultdict(list)
    for index, row in enumerate(rows):
        owners[row["owner"]].append(index)
    parents = list(range(len(rows)))

    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def union(a, b):
        parents[find(b)] = find(a)

    for index, row in enumerate(rows):
        dependencies = row.get("dependencies", [])
        execution = row.get("execution_dependencies", dependencies)
        if not set(execution) <= set(dependencies):
            raise ValueError("execution dependencies must be a subset of dependencies")
        for dep in execution:
            for dependency_index in owners.get(dep, []):
                if dependency_index >= index:
                    raise ValueError("native plan is not in dependency order")
                union(index, dependency_index)
    groups = defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(i)
    units = list(groups.values())

    def cost(unit):
        return sum(weights.get(ids[i], 1.0) for i in unit)

    count = min(count, len(units))
    shards = [[] for _ in range(count)]
    totals = [0.0] * count
    for unit in sorted(units, key=lambda group: (-cost(group), group[0])):
        worker = min(range(count), key=lambda i: (totals[i], i))
        shards[worker].extend(unit)
        totals[worker] += cost(unit)
    return [[rows[i] for i in sorted(shard)] for shard in shards]


def validate_output_paths(root: Path, rows: list[dict]) -> None:
    """Disallow declared artifact paths outside the variant's exclusive directory."""
    seen = set()
    for row in rows:
        variant = row["id"]
        if Path(variant).name != variant or variant in (".", ".."):
            raise ValueError("invalid variant output directory")
        target = (root / "models" / variant).resolve()
        if target != root.resolve() / "models" / variant:
            raise ValueError("variant directory is not exclusive")
        paths = [row["commands"], *[p for p in row["native"].values() if p]]
        paths += [s["path"] for s in row.get("snapshots", [])]
        for drawing in row.get("drawings", []):
            paths.extend(drawing[k] for k in ("path", "preview", "inspect") if k in drawing)
        for value in paths:
            path = (root / value).resolve()
            if target not in path.parents or path in seen:
                raise ValueError(f"conflicting native artifact path: {value}")
            seen.add(path)


def load_weights(path: Path, verification: str = "full") -> dict[str, float]:
    """Use versioned measured durations as hints, not cached test outcomes."""
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema") != 1 or not isinstance(raw.get("variant_seconds"), dict):
        raise ValueError("invalid native scheduling weights")
    if verification == "baseline" and isinstance(raw.get("baseline_variant_seconds"), dict):
        return raw["baseline_variant_seconds"]
    return raw["variant_seconds"]


def _launch(root: Path, plan_path: Path) -> int:
    work = plan_path.parent
    env = {**os.environ, "TMPDIR": str(work), "PYTHONUNBUFFERED": "1"}
    result = subprocess.run(
        [sys.executable, "-m", "cad_model_build.native_parallel",
         "--worker-plan", str(plan_path), "--output-root", str(root)],
        env=env, check=False,
    )
    return result.returncode


def validate_worker(report: dict, profile: dict, plan: dict, rows: list[dict]) -> None:
    """Require exact completed inventory, pin identity and one persistent role pair."""
    expected = [r["id"] for r in rows]
    if (report["status"] != "passed" or profile["status"] != "passed"
            or profile.get("verification", "full") != plan.get("verification", "full")
            or profile["source_sha"] != plan.get("source_sha")
            or profile["forge"] != plan["forge"] or profile["solidcraft"] != plan["solidcraft"]
            or report["version_probe_invocations"] != 0
            or [m["id"] for m in report["models"]] != expected
            or [m["id"] for m in profile["models"]] != expected
            or any(m["status"] != "passed" for m in profile["models"])):
        raise RuntimeError("incomplete or mismatched native worker evidence")
    roles = [s["role"] for s in report["process_starts"]]
    if roles.count("build") != 1 or roles.count("verify") > 1 or set(roles) - {"build", "verify"}:
        raise RuntimeError("unexpected native worker lifecycle")


def run_parallel(root: Path, plan: dict, count: int) -> None:
    """One container, N isolated Python workers, no per-model runtime starts."""
    from .runtime import run_snapshot_batch, write_reports

    rows = plan["models"]
    validate_output_paths(root, rows)
    weights = load_weights(Path("/workspace/modules/build/native-weights.json"), plan.get("verification", "full"))
    shards = partition(rows, count, weights)
    if len(shards) <= 1:
        run_snapshot_batch(root, plan, root, version_probes=1)
        return
    started = perf_counter()
    reports = []
    profiles = []
    workers = []
    errors = []
    with TemporaryDirectory(prefix="native-workers-", dir=root) as tmp:
        paths = []
        for index, shard in enumerate(shards, 1):
            work = Path(tmp) / f"worker-{index}"
            work.mkdir()
            path = work / "plan.json"
            path.write_text(json.dumps({**plan, "models": shard}), encoding="utf-8")
            paths.append(path)
        with ThreadPoolExecutor(max_workers=len(paths)) as pool:
            futures = [pool.submit(_launch, root, path) for path in paths]
            for index, (path, shard, future) in enumerate(zip(paths, shards, futures), 1):
                worker = {"worker": index, "variants": [r["id"] for r in shard],
                          "estimated_seconds": sum(weights.get(r["id"], 1.0) for r in shard)}
                workers.append(worker)
                try:
                    worker["returncode"] = future.result()
                    report = json.loads((path.parent / "native-batch-sessions.json").read_text())
                    profile = json.loads((path.parent / "performance.json").read_text())
                    reports.append(report)
                    profiles.append(profile)
                    worker.update(python_pid=report["python_pid"],
                                  elapsed_seconds=report["elapsed_seconds"],
                                  process_starts=[{k: s[k] for k in ("role", "pid")} for s in report["process_starts"]])
                    if worker["returncode"] != 0:
                        raise RuntimeError("native subprocess failed")
                    validate_worker(report, profile, plan, shard)
                except Exception as exc:
                    errors.append(f"worker {index}: {exc}")
                    worker["error"] = str(exc)
    models = [m for r in reports for m in r["models"]]
    measured = [m for p in profiles for m in p["models"]]
    starts = [s for r in reports for s in r["process_starts"]]
    pids = [r["python_pid"] for r in reports] + [s["pid"] for s in starts]
    if len(pids) != len(set(pids)):
        errors.append("duplicate native worker/process identity")
    order = {row["id"]: i for i, row in enumerate(rows)}
    if sorted(m.get("id", "") for m in models) != sorted(order) or sorted(m["id"] for m in measured) != sorted(order):
        errors.append("incomplete combined native inventory")
    elapsed = perf_counter() - started
    status = "failed" if errors else "passed"
    report = {
        "status": status, "python_pid": os.getpid(), "workers": workers,
        "process_starts": starts,
        "models": sorted(models, key=lambda m: order.get(m.get("id"), len(order))),
        "snapshot_cli_invocations": [s for r in reports for s in r["snapshot_cli_invocations"]],
        "native_snapshots": [s for r in reports for s in r["native_snapshots"]],
        "version_probe_invocations": 1, "elapsed_seconds": elapsed,
        "worker_errors": errors,
    }
    performance = {
        "schema": 1, "status": status, "source_sha": plan.get("source_sha"),
        "forge": plan["forge"], "solidcraft": plan["solidcraft"],
        "elapsed_seconds": elapsed, "workers": workers,
        "verification": plan.get("verification", "full"),
        "requested_workers": count, "actual_workers": len(shards),
        "environment": runtime_environment(),
        "models": sorted(measured, key=lambda m: order.get(m["id"], len(order))),
    }
    write_reports(root, report, performance)
    if errors:
        raise RuntimeError("native parallel qualification failed: " + "; ".join(errors))


def main(argv=None):
    """Internal subprocess entry point; parent already checked the runtime version."""
    from .runtime import run_snapshot_batch

    parser = argparse.ArgumentParser()
    parser.add_argument("--worker-plan", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    plan = json.loads(args.worker_plan.read_text(encoding="utf-8"))
    run_snapshot_batch(args.output_root, plan, args.worker_plan.parent, version_probes=0)


if __name__ == "__main__":
    main()
