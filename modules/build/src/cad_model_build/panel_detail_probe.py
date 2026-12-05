"""Temporary independent part-reference verification; never merge."""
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
    out=root/"panel-detail-oracle"
    source=Path("/workspace/models/components/hub75_panel/detailed/forge/detail-reference-replay.py")
    spec=importlib.util.spec_from_file_location("detail_source",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    records=module.generate(out)
    run(args.plan)
    plan=json.loads(args.plan.read_text())
    with SnapshotBatch(root) as batch:
        for row in plan["models"]:
            label=row["id"].removeprefix("hub75-panel-detail-").replace("-","_")
            record=records[label]
            saved=root/row["native"]["sc"]
            contract={"tolerance_mm":0.0001,"tolerance_mm3":0.05,
                      "bodies":[{k:v for k,v in record["body"].items() if k!="name"}],
                      "parameters":{}}
            if label.startswith("arrow"):
                contract["presentation"]={"material":"Witte opdruk","density_g_cm3":1.2,"color":"#FFFFFF"}
            reference={"file":f"{label}.step","git_blob":record["step_git_blob"],
                       "tolerance_mm":0.05,"volume_tolerance_mm3":0.05,"spacing_mm":0.25}
            (out/f"{label}.expected.json").write_text(json.dumps({**contract,"reference_step":reference},indent=2)+"\n")
            verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,contract=reference,
                evidence=out/f"{label}-comparison.json")
            verify_saved_parameters(saved=saved,batch=batch,contract=contract,evidence=out/f"{label}-parameters.json")
            print("PANEL DETAIL QUALIFIED "+label,flush=True)
    from .panel_detail_assembly_verify import verify
    verify(root,records,source.with_name("detail_assembly_probe.py"))
    from .panel_pair_verify import verify as verify_pair
    verify_pair(root,records,source.with_name("panel_pair_probe.py"))
    verify_pair(root,records,source.with_name("panel_grid_probe.py"),grid=True)
    verify_pair(root,records,source.with_name("panel_pair_edit_probe.py"),edit=True)
    from .cabinet_panel_verify import verify as verify_cabinet
    verify_cabinet(root,source)
    from .panel_parametric_model_verify import verify as verify_parametric_panel
    verify_parametric_panel(root,source,records)

if __name__=="__main__":
    main()
