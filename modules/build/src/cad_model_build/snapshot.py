"""Adapter for the independently rebuilt Forge engine.

Native identifiers are observed during execution, not assumed replayable.
"""
from __future__ import annotations

import json
from pathlib import Path


def execute_model(*, source: Path, saved: Path, commands: Path, workspace: Path) -> None:
    """Compile and execute once; persist neutral IR and observed wire evidence."""
    from forge.backend.solidcraft import SolidCraftBackend
    from forge.forge import Forge

    engine = Forge()
    backend = SolidCraftBackend(workspace=workspace)
    engine.configure_backend(backend)
    model = engine.load_file_model(source)
    with engine:
        engine.execute(model)
        engine.save(saved)
    evidence = list(backend.trace)
    observed = [
        entry["request"]["params"]["arguments"]
        for entry in evidence
        if entry.get("request", {}).get("method") == "tools/call"
        and entry["request"]["params"].get("name") == "execute"
    ]
    _write(commands, {
        "format": "forge-dev-observed-native-commands",
        "replayable": False,
        "commands": observed,
    })
    _write(commands.with_name("ir.json"), model.to_dict())
    _write(commands.with_name("session.json"), evidence)


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
