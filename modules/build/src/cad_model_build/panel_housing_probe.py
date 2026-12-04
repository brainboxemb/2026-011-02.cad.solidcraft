"""Temporary source/candidate qualification for the parked panel owner."""
import argparse
import importlib.util
import json
from pathlib import Path
from .runtime import run
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference
from .snapshot_batch import SnapshotBatch


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    root=args.plan.parent
    out=root/"panel-housing-oracle"
    source=Path("/workspace/models/components/hub75_panel/forge/reference-replay.py")
    spec=importlib.util.spec_from_file_location("panel_source",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    records=module.generate(out)
    run(args.plan)
    plan=json.loads(args.plan.read_text())
    (row,)=plan["models"]
    saved=root/row["native"]["sc"]
    def bodies(record):
        return [{k:v for k,v in record["body"].items() if k!="name"}]
    default=records["default"]
    contract={"tolerance_mm":0.0001,"tolerance_mm3":0.05,
        "bodies":bodies(default),"parameters":{k+"_mm":{"value":v,"unit":"mm"} for k,v in default["parameters"].items()},
        "edits":[], "presentation":{"material":"HUB75 housing","density_g_cm3":1.2,"color":"#B8B8B8"}}
    previous=default["parameters"]
    for state in ("depth","rail","bore","restored"):
        record=records[state]
        changes={k+"_mm":v for k,v in record["parameters"].items() if v!=previous[k]}
        contract["edits"].append({"changes":changes,"bodies":bodies(record)})
        previous=record["parameters"]
    reference={"file":"default.step","git_blob":default["step_git_blob"],
        "tolerance_mm":0.05,"volume_tolerance_mm3":0.05,"spacing_mm":0.25}
    (out/"housing.expected.json").write_text(json.dumps({**contract,"reference_step":reference},indent=2)+"\n")
    with SnapshotBatch(root) as batch:
        verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,
            contract=reference,evidence=out/"comparison.json")
        verify_saved_parameters(saved=saved,batch=batch,contract=contract,evidence=out/"edits.json")
    print("PANEL HOUSING QUALIFIED",flush=True)


if __name__=="__main__":
    main()
