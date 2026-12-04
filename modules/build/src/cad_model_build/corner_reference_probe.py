"""Temporary corner oracle, never merge."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
from .runtime import _solidcraft_version, run

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    actual = _solidcraft_version()
    if actual != plan["solidcraft"]["version"] or actual != os.environ["EXPECTED_SOLIDCRAFT_VERSION"]:
        raise RuntimeError("Source oracle runtime pin mismatch")
    path = Path("/workspace/models/components/hub75_frame_coupler_edge_plain/forge/corner-reference-probe.py")
    spec = importlib.util.spec_from_file_location("corner_source", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.generate(args.plan.parent / "corner-reference")
    run(args.plan)
    from .snapshot_batch import SnapshotBatch
    from .reference_verification import verify_saved_reference
    import hashlib
    root = args.plan.parent
    with SnapshotBatch(root) as batch:
        for row in plan["models"]:
            side = "right" if row["id"].endswith("right-plain") else "left"
            reference = root / "corner-reference" / f"{side}-medium-plain.step"
            data = reference.read_bytes()
            blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
            verify_saved_reference(
                saved=root / row["native"]["sc"],
                source=reference.with_name("unused.py"), batch=batch,
                contract={"file": reference.name, "git_blob": blob,
                          "tolerance_mm": 0.05, "volume_tolerance_mm3": 0.05,
                          "spacing_mm": 0.25},
                evidence=root / "corner-reference" / f"{side}-candidate-comparison.json",
            )

    # Transfer independently verified reference bytes only from this probe.
    import base64
    for side in ("left", "right"):
        data = (root / "corner-reference" / f"{side}-medium-plain.step").read_bytes()
        encoded = base64.b64encode(data).decode("ascii")
        blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        for start in range(0, len(encoded), 2048):
            print(f"Corner STEP transfer {side} {start:08d}: {encoded[start:start+2048]}", flush=True)
        print(f"Corner STEP transfer complete {side}: {len(data)} bytes; Git blob {blob}", flush=True)

if __name__ == "__main__":
    main()
