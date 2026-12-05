"""Read-only native ownership observations around mirror and later rebuilds."""

from contextlib import contextmanager
import json
from unittest.mock import patch


@contextmanager
def observe_mirror_owners(backend, target):
    """Record definition membership before/after commands, not Forge's result.

    This is a diagnostic-only observer. Calls still use their original transport
    and arguments. Read failures are recorded without hiding the original error.
    """
    session = backend._require_session()
    call = session.call
    rows = []
    errors = []
    watching = False

    def snapshot():
        try:
            tree = backend._payload(call("execute", {
                "command": "component.list", "params": {},
            }))
            return {
                "active": tree["active"],
                "active_path": tree.get("active_path"),
                "components": [
                    {"id": c["id"], "name": c.get("name"), "bodies": c["bodies"]}
                    for c in tree["components"]
                ],
            }
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            errors.append(error)
            return {"error": error}

    def observed_call(name, arguments):
        nonlocal watching
        command = arguments.get("command", "") if name == "execute" else ""
        if command == "solid.mirror":
            watching = True
        relevant = watching and (
            command.startswith("solid.")
            or command in {"component.create", "component.activate", "occurrence.copy",
                           "occurrence.move", "appearance.assign", "material.assign"}
        )
        if not relevant:
            return call(name, arguments)
        row = {"command": command, "params": arguments.get("params", {}),
               "before": snapshot()}
        rows.append(row)
        try:
            return call(name, arguments)
        except Exception as exc:
            row["command_error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            row["after"] = snapshot()

    try:
        with patch.object(session, "call", side_effect=observed_call):
            yield
    finally:
        target.write_text(json.dumps({"observations": rows, "read_errors": errors},
                                     indent=2, default=str) + "\n")
    assert rows, "No native mirror ownership observations captured"
    assert not errors, f"Native ownership observation failed: {errors}"
