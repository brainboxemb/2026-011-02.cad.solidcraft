"""Batch-owned Forge sessions; preserve document isolation and native evidence."""

from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
from time import perf_counter


class SnapshotBatch:
    """Keep modeling and independent saved-design verification processes alive."""

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace
        self._stack = ExitStack()
        self._sessions = {}
        self.starts = []
        self.models = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return self._stack.__exit__(*exc)

    def session(self, role: str):
        """Open a role once, using Forge's existing native process connector."""
        if role not in self._sessions:
            from forge.backend.solidcraft import SolidCraftBackend, SolidCraftConnector
            from forge.forge import Forge

            starts = self.starts

            class ObservedConnector(SolidCraftConnector):
                def open(self):
                    super().open()
                    starts.append({"role": role, "pid": self._process.pid})

            connector = ObservedConnector(("solidcraft-cli",), self.workspace.resolve())
            backend = SolidCraftBackend(connector=connector)
            engine = Forge()
            engine.configure_backend(backend)
            started = perf_counter()
            self._stack.enter_context(engine)
            self.starts[-1]["startup_seconds"] = perf_counter() - started
            self._sessions[role] = (engine, backend)
        return self._sessions[role]


def query(backend, command: str, params: dict) -> dict:
    """Use the existing native transport, pending a public Forge lifecycle API."""
    return backend._payload(backend._require_session().call(
        "execute", {"command": command, "params": params}))


def reset_document(engine, backend):
    """Replace the active native document and fail closed on leaked state."""
    before = query(backend, "document.revision", {})["document_id"]
    query(backend, "file.new", {})
    after = query(backend, "document.revision", {})["document_id"]
    if not after or before == after:
        raise RuntimeError("SolidCraft did not create a new document identity")
    if engine.measure():
        raise RuntimeError("New SolidCraft document contains bodies")
    parameters = query(backend, "parameters.list", {"filter": "all"})
    if parameters["parameters"] or parameters["cycles"]:
        raise RuntimeError("New SolidCraft document contains parameters")
    return after


def export_model(backend, target: Path, *, format: str, quality=None):
    """Export current native geometry without launching another CLI."""
    target.parent.mkdir(parents=True, exist_ok=True)
    params = {"path": str(target.resolve()), "format": format}
    if quality is not None:
        params["quality"] = quality
    query(backend, "file.export", params)
    if not target.is_file() or not target.stat().st_size:
        raise RuntimeError(f"SolidCraft produced no {format} artifact: {target}")
