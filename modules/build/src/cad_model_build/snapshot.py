"""Adapter for the independently rebuilt Forge engine.

Native identifiers are observed during execution, not assumed replayable.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .measurements import verify_measurements
from .parameter_verification import verify_saved_parameters


def execute_model(*, source: Path, saved: Path, commands: Path, workspace: Path) -> None:
    """Compile and execute once; persist neutral IR and observed wire evidence."""
    from forge.backend.solidcraft import SolidCraftBackend
    from forge.forge import Forge

    engine = Forge()
    backend = SolidCraftBackend(workspace=workspace)
    engine.configure_backend(backend)
    model = engine.load_file_model(source)
    _write(commands.with_name("ir.json"), model.to_dict())
    try:
        with engine:
            result = engine.execute(model)
            if result.simulated:
                raise RuntimeError("Native model execution must not be simulated")
            measurements = engine.measure()
            engine.save(saved)
    finally:
        _write(commands.with_name("session.json"), list(backend.trace))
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
            verify_saved_parameters(saved=saved, workspace=workspace, contract=contract,
                                    evidence=commands.with_name("parameter-verification.json"))
    evidence = list(backend.trace)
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
    _write(commands, {
        "format": "forge-dev-observed-native-commands",
        "replayable": False,
        "commands": observed,
    })


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
