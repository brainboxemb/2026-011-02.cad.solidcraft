"""Adapter for the independently rebuilt Forge engine.

Native identifiers are observed during execution, not assumed replayable.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .measurements import verify_measurements
from .model_probe import verify_model_checks
from .assembly_verification import observe_assembly
from .performance import phase
from .parameter_verification import verify_current_parameters, verify_saved_parameters
from .snapshot_batch import SnapshotBatch, reset_document
from .reference_verification import verify_saved_reference


def execute_model(*, source: Path, saved: Path, commands: Path,
                  batch: SnapshotBatch, verification: str = "full") -> None:
    """Compile and execute once; persist per-document neutral and wire evidence."""
    if verification not in ("baseline", "focused", "full"):
        raise ValueError("invalid native verification mode")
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
    has_model_checks = source.with_suffix(".verify.py").is_file()
    run_model_checks = verification == "focused" or (verification == "full" and has_model_checks)
    if run_model_checks and not expectation.is_file():
        raise RuntimeError("Focused verification needs a model contract")
    if expectation.is_file():
        contract = json.loads(expectation.read_text(encoding="utf-8"))
        required_checks = contract.get("model_checks", False)
        if type(required_checks) is not bool:
            raise RuntimeError("model_checks must be a boolean")
        if required_checks and not has_model_checks:
            raise RuntimeError("Model contract requires its model-owned Python tests")
        verify_measurements(measured, contract)
        print(f"Native geometry verified: {expectation}", flush=True)
        assembly_before = None
        if "assembly" in contract:
            assembly_before = observe_assembly(
                backend, measured, contract["assembly"],
                tolerance_mm=contract["tolerance_mm"],
                tolerance_mm3=contract["tolerance_mm3"],
            )
            _write(commands.with_name("assembly-verification.json"), assembly_before)
            if "parameters" not in contract:
                raise RuntimeError("Assembly contract requires explicit parameters (empty for fixed models)")
        if "parameters" in contract:
            if verification == "full":
                with phase("parameter_verification"):
                    verify_saved_parameters(saved=saved, batch=batch, contract=contract,
                                            evidence=commands.with_name("parameter-verification.json"),
                                            assembly_before=assembly_before)
            else:
                with phase("baseline_parameter_verification"):
                    _write(commands.with_name("parameter-baseline.json"),
                           verify_current_parameters(backend, measured, contract))
        if run_model_checks:
            with phase("focused_model_checks"):
                verify_model_checks(saved=saved, source=source, batch=batch,
                                    contract=contract, assembly_before=assembly_before,
                                    evidence=commands.with_name("model-checks.json"))
        if verification == "full" and "reference_step" in contract:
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
    _write(commands.with_name("verification-scope.json"), {
        "profile": verification,
        "model_contract": expectation.is_file(),
        "model_checks": run_model_checks,
        "qualification": ("deferred" if verification != "full" else
                          "performed" if expectation.is_file() else "no-contract"),
    })
    _write(commands, {
        "format": "forge-dev-observed-native-commands",
        "replayable": False,
        "commands": observed,
    })


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
