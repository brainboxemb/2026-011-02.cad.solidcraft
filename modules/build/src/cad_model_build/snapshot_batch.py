"""Batch-owned Forge sessions; preserve document isolation and native evidence."""

from __future__ import annotations

import base64
import hashlib
import struct
from contextlib import ExitStack
from pathlib import Path
import subprocess

from .performance import native_command
from time import perf_counter


class SnapshotBatch:
    """Keep modeling and independent saved-design verification processes alive."""

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace
        self._stack = ExitStack()
        self._sessions = {}
        self.starts = []
        self.models = []
        self.snapshot_process_starts = []
        self.native_snapshots = []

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
            self.starts[-1]["initialization"] = list(backend.trace)
            self._sessions[role] = (engine, backend)
        return self._sessions[role]

    def snapshot(self, target: Path, camera: dict | None) -> bool:
        """Render in the existing model process when the native camera is supported."""
        if not supports_snapshot_camera(camera):
            return False
        engine, backend = self.session("build")
        target.parent.mkdir(parents=True, exist_ok=True)
        started = perf_counter()
        if camera is None:
            engine.screenshot(target, view="iso", width=1280, height=800,
                              grid=False, axes=False)
        else:
            # S58 public Forge.screenshot only takes named views. The native
            # explicit camera contract is qualified against the CLI output;
            # use the existing transport until upstream Forge DEV #247 lands.
            result = backend._require_session().call("screenshot", {
                "camera": camera, "width": 1280, "height": 800,
                "grid": False, "axes": False,
            })
            images = [item["data"] for item in result.get("content", [])
                      if item.get("type") == "image" and item.get("mimeType") == "image/png"]
            if len(images) != 1:
                raise RuntimeError("Expected one native PNG preview")
            target.write_bytes(base64.b64decode(images[0], validate=True))
        png = target.read_bytes()
        if not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) < 24:
            raise RuntimeError(f"Invalid native PNG: {target}")
        if struct.unpack(">II", png[16:24]) != (1280, 800):
            raise RuntimeError(f"Unexpected native PNG dimensions: {target}")
        blob = hashlib.sha1(f"blob {len(png)}\0".encode() + png).hexdigest()
        self.native_snapshots.append({
            "path": str(target), "camera": camera, "bytes": len(png),
            "git_blob": blob, "sha256": hashlib.sha256(png).hexdigest(),
            "elapsed_seconds": perf_counter() - started,
        })
        return True

    def run_snapshot_cli(self, command, **kwargs):
        """Count CLI presentation process invocations separately from MCP starts."""
        row = {"command": command, "status": "attempted"}
        self.snapshot_process_starts.append(row)
        started = perf_counter()
        try:
            result = subprocess.run(command, **kwargs)
            row["status"] = "passed"
            return result
        finally:
            row["elapsed_seconds"] = perf_counter() - started


def supports_snapshot_camera(camera: dict | None) -> bool:
    """Keep the original CLI for partial/unsupported camera or presentation modes."""
    if camera is None:
        return True
    if not isinstance(camera, dict):
        return False
    required = {"target", "yaw", "pitch", "distance"}
    allowed = required | {"fov", "roll", "frame"}
    return required.issubset(camera) and set(camera).issubset(allowed)


def query(backend, command: str, params: dict) -> dict:
    """Use the existing native transport, pending a public Forge lifecycle API."""
    items = len(params["rays"]) if command == "view.pick" and "rays" in params else None
    with native_command(command, items=items):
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
    document = query(backend, "document.inspect", {"bodies": "names", "timeline": "summary"})
    if any(document[key] for key in ("bodies", "params", "sketches", "selection", "timeline")):
        raise RuntimeError("New SolidCraft document contains residual design state")
    if document["active_sketch"] is not None or document["path"] is not None:
        raise RuntimeError("New SolidCraft document has an active sketch or file")
    components = query(backend, "component.list", {"compact": True})
    roots = components["components"]
    if (components["active"] != 0 or components["active_path"] or components["pending_moves"]
            or len(roots) != 1 or roots[0]["id"] != 0
            or any(roots[0][key] for key in
                   ("bodies", "features", "sketches", "construction", "occurrences", "children"))):
        raise RuntimeError("New SolidCraft document contains residual component state")
    return after


def export_model(backend, target: Path, *, format: str, quality=None, chord_mm=None):
    """Export current native geometry without launching another CLI."""
    target.parent.mkdir(parents=True, exist_ok=True)
    params = {"path": str(target.resolve()), "format": format}
    if quality is not None:
        params["quality"] = quality
    if chord_mm is not None:
        if quality is not None:
            raise RuntimeError("STL quality and chord_mm are mutually exclusive")
        params["chord"] = chord_mm
    query(backend, "file.export", params)
    if not target.is_file() or not target.stat().st_size:
        raise RuntimeError(f"SolidCraft produced no {format} artifact: {target}")
