"""Temporary isolated source-oracle probe; not a normal model build."""
import argparse
import importlib.util
import json
import os
from pathlib import Path

from .runtime import _solidcraft_version

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    actual = _solidcraft_version()
    if actual != plan["solidcraft"]["version"] or actual != os.environ["EXPECTED_SOLIDCRAFT_VERSION"]:
        raise RuntimeError("Source oracle runtime pin mismatch")
    path = Path("/workspace/models/components/hub75_frame_coupler/forge/reference_replay.py")
    spec = importlib.util.spec_from_file_location("edge_reference_replay", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.verify_candidate_arc_points(args.plan.parent / "edge-reference")
    module.generate(args.plan.parent / "edge-reference")
    from .runtime import run
    # Disposable probe only: measure after native solid operations, with
    # no change to the authored model, native operation or acceptance limits.
    from forge.backend.mcp_session import McpSession
    from unittest.mock import patch
    original = McpSession.call
    def measured(session, name, arguments):
        result = original(session, name, arguments)
        command = arguments.get("command", "")
        if name == "execute" and command.startswith("solid."):
            observation = original(session, "measure", {"summary": True})
            print("Edge candidate stage: " + json.dumps({
                "command": command, "params": arguments.get("params"),
                "measurement": observation.get("structuredContent", observation.get("content")),
            }), flush=True)
        return result
    try:
        with patch.object(McpSession, "call", measured):
            run(args.plan)
    except Exception:
        # Keep the actual rejected wire request, not just the backend error.
        from shutil import copyfile
        evidence = args.plan.parent / "edge-reference"
        for row in plan["models"]:
            directory = (args.plan.parent / row["commands"]).parent
            for name in ("ir.json", "session.json", "measurements.json",
                         "parameter-verification.json"):
                candidate = directory / name
                if candidate.is_file():
                    copyfile(candidate, evidence / ("candidate-" + name))
            session = directory / "session.json"
            if session.is_file():
                entries = json.loads(session.read_text())
                requests = [item["request"] for item in entries
                            if item.get("request", {}).get("method") == "tools/call"
                            and item["request"]["params"].get("name") == "execute"]
                for request in requests[-3:]:
                    print("Edge last native request: " + json.dumps(request), flush=True)
        raise
    from .snapshot_batch import SnapshotBatch
    from .reference_verification import verify_saved_reference
    import hashlib
    row, = plan["models"]
    root = args.plan.parent
    reference = root / "edge-reference" / "medium-plain.step"
    data = reference.read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    with SnapshotBatch(root) as batch:
        verify_saved_reference(
            saved=root / row["native"]["sc"],
            source=reference.with_name("unused.py"), batch=batch,
            contract={"file": reference.name, "git_blob": blob,
                      "tolerance_mm": 0.05, "volume_tolerance_mm3": 0.05,
                      "spacing_mm": 0.25},
            evidence=root / "edge-reference" / "candidate-comparison.json",
        )
    # One-off transfer of the independently generated, verified STEP bytes
    # to the normal Git reference fixture. Never merge this probe.
    import base64
    encoded = base64.b64encode(data).decode("ascii")
    for start in range(0, len(encoded), 2048):
        print(f"Edge STEP transfer {start:08d}: {encoded[start:start+2048]}", flush=True)
    print(f"Edge STEP transfer complete: {len(data)} bytes; Git blob {blob}", flush=True)

if __name__ == "__main__":
    main()
