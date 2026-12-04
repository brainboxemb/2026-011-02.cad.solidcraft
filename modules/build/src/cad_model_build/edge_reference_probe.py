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
    module.generate(args.plan.parent / "edge-reference")

if __name__ == "__main__":
    main()
