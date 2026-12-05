"""Adapter for the independently rebuilt Forge engine.

Native identifiers are observed during execution, not assumed replayable.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .measurements import verify_measurements
from .performance import phase
from .parameter_verification import verify_saved_parameters
from .snapshot_batch import SnapshotBatch, reset_document
from .reference_verification import verify_saved_reference


def execute_model(*, source: Path, saved: Path, commands: Path,
                  batch: SnapshotBatch) -> None:
    """Compile and execute once; persist per-document neutral and wire evidence."""
    engine, backend = batch.session("build")
    trace_start = len(backend.trace)
    with phase("build_document_reset"):
        document_id = reset_document(engine, backend)
    batch.models.append({"source": str(source), "document_id": document_id})
    authored_start = len(backend.trace)
    with phase("load_model"):
        model = engine.load_file_model(source)
        _write(commands.with_name("ir.json"), model.to_dict())
    try:
        with phase("execute_model"):
            result = engine.execute(model)
            if result.simulated:
                raise RuntimeError("Native model execution must not be simulated")
        with phase("measure_save"):
            measurements = engine.measure()
            engine.save(saved)
    finally:
        _write(commands.with_name("session.json"), list(backend.trace[trace_start:]))
    measured = [asdict(body) for body in measurements]
    _write(commands.with_name("measurements.json"), measured)
    print(f"Native measurements for {source}: {json.dumps(measured)}", flush=True)
    expectation = source.with_suffix(".expected.json")
    if expectation.is_file():
        verify_measurements(measured, json.loads(expectation.read_text(encoding="utf-8")))
        print(f"Native geometry verified: {expectation}", flush=True)
    if expectation.is_file():
        contract = json.loads(expectation.read_text(encoding="utf-8"))
        if "parameters" in contract:
            with phase("parameter_verification"):
                verify_saved_parameters(saved=saved, batch=batch, contract=contract,
                                        evidence=commands.with_name("parameter-verification.json"))
        if "reference_step" in contract:
            with phase("reference_verification"):
                verify_saved_reference(saved=saved, source=source, batch=batch,
                                       contract=contract["reference_step"],
                                       evidence=commands.with_name("reference-comparison.json"))
    evidence = list(backend.trace[authored_start:])
    observed = [
        entry["request"]["params"]["arguments"]
        for entry in evidence
        if entry.get("request", {}).get("method") == "tools/call"
        and entry["request"]["params"].get("name") == "execute"
    ]
    if expectation.is_file() and "native_commands" in contract:
        from collections import Counter

        counts = Counter(entry["command"] for entry in observed)
        for name, count in contract["native_commands"].items():
            if counts[name] != count:
                raise RuntimeError(f"Expected {count} native {name}, got {counts[name]}")
        print(f"Native command counts verified: {dict(counts)}", flush=True)
    # Temporary focused PR diagnostic: removed before integration.
    through = [entry["params"] for entry in observed
               if entry["command"] == "solid.extrude"
               and entry["params"].get("through_all") is True]
    if len(through) != 1 or through[0].get("operation") != "cut" or "distance" in through[0]:
        raise RuntimeError(f"Expected exactly one native through-all cut without distance: {through}")
    print("PI FLOOR NATIVE THROUGH-ALL VERIFIED " + json.dumps(through[0]), flush=True)
    _write(commands, {
        "format": "forge-dev-observed-native-commands",
        "replayable": False,
        "commands": observed,
    })


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
