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
    run(args.plan)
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

if __name__ == "__main__":
    main()
