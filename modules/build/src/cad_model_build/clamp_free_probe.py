"""Temporary source/candidate Free clamp verification. Never merge."""
import argparse
import importlib.util
import json
from pathlib import Path

from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference
from .runtime import run
from .snapshot_batch import SnapshotBatch


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    root=args.plan.parent
    out=root/"clamp-free-oracle"
    source=Path("/workspace/models/components/hub75_tube_clamp/forge/reference-replay.py")
    spec=importlib.util.spec_from_file_location("clamp_source",source)
    oracle=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    reports=oracle.generate(out)
    run(args.plan)
    plan=json.loads(args.plan.read_text())
    for row in plan["models"]:
        family="male" if row["id"].endswith("-male") else "female"
        record=reports[f"{family}-default"]
        saved=root/row["native"]["sc"]
        def bodies(item):
            return [{k:v for k,v in item["body"].items() if k!="name"}]
        contract={"tolerance_mm":0.0001,"tolerance_mm3":0.05,
            "bodies":bodies(record),"parameters":{
                "tube_d_mm":{"unit":"mm","value":10},
                "clamp_interference_mm":{"unit":"mm","value":0.4}},
            "edits":[]}
        for state,changes in (
            ("fit-03",{"clamp_interference_mm":0.3}),
            ("fit-05",{"clamp_interference_mm":0.5}),
            ("tube-11",{"tube_d_mm":11,"clamp_interference_mm":0.4}),
            ("restored",{"tube_d_mm":10}),
        ):
            contract["edits"].append({"changes":changes,"bodies":bodies(reports[f"{family}-{state}"])})
        (out/f"{family}.expected.json").write_text(json.dumps(contract,indent=2)+"\n")
        with SnapshotBatch(root) as batch:
            verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,
                contract={"file":f"{family}-default.step","git_blob":record["step_git_blob"],
                          "tolerance_mm":0.05,"volume_tolerance_mm3":0.05,"spacing_mm":0.25},
                evidence=out/f"{family}-comparison.json")
            verify_saved_parameters(saved=saved,batch=batch,contract=contract,
                evidence=out/f"{family}-edits.json")
        print(f"CLAMP FREE QUALIFIED {family}",flush=True)


if __name__=="__main__":
    main()
