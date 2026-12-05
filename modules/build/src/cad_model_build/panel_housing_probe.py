"""Temporary source/candidate qualification for the parked panel owner."""
import argparse
import importlib.util
import json
from pathlib import Path
from .runtime import run
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference
from .snapshot_batch import SnapshotBatch, query, reset_document


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    root=args.plan.parent
    out=root/"panel-housing-oracle"
    source=Path("/workspace/models/components/hub75_panel/detailed/forge/reference-replay.py")
    spec=importlib.util.spec_from_file_location("panel_source",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Reuse the already successful independent replay evidence as the
    # diagnostic baseline; preflight the candidate first to preserve the
    # precise failing native command instead of re-running the oracle on failure.
    out.mkdir(parents=True,exist_ok=True)
    with SnapshotBatch(root) as preflight:
        engine,backend=preflight.session("build")
        try:
            candidate=engine.load_file_model(source.with_name("housing.py"))
            result=engine.execute(candidate)
            assert not result.simulated
            commands=[row["request"]["params"]["arguments"] for row in backend.trace
                      if "request" in row and "command" in row["request"].get("params",{}).get("arguments",{})]
            drafts=[c["params"] for c in commands if c["command"]=="solid.extrude" and "taper" in c["params"]]
            assert len(drafts)==1 and drafts[0]["operation"]=="join",drafts
            assert not any(c["command"]=="solid.loft" for c in commands)
            angle=drafts[0]["taper"]
            assert isinstance(angle,str) and all(name in angle for name in ("rear_inset_mm","depth_mm","front_depth_mm")),drafts
            (out/"native-taper.json").write_text(json.dumps(drafts,indent=2)+"\n")
            print("HOUSING NATIVE TAPER "+json.dumps(drafts),flush=True)
        except Exception:
            (out/"candidate-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
            print("PANEL CANDIDATE FAILURE TAIL "+json.dumps(backend.trace[-4:],default=str),flush=True)
            raise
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
    # Independently compare every edited native saved/reopened design to the
    # unchanged numeric source replay, not just its volume or default STEP.
    edited=[]
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        for state,edit in zip(("depth","rail","bore","restored"),contract["edits"],strict=True):
            changed=query(backend,"parameters.change",{"changes":edit["changes"]})
            assert not changed["errors"] and (changed["recomputed"]>0 or changed.get("restored",0)>0),changed
            destination=out/f"native-taper-{state}.sc"
            engine.save(destination)
            edited.append((state,destination))
        for state,destination in edited:
            evidence=out/f"native-taper-{state}-reference"
            evidence.mkdir(exist_ok=True)
            verify_saved_reference(saved=destination,source=out/"unused.py",batch=batch,
                contract={**reference,"file":f"{state}.step","git_blob":records[state]["step_git_blob"]},
                evidence=evidence/"comparison.json")
            print("PANEL NATIVE TAPER EDIT STEP QUALIFIED "+state,flush=True)
    print("PANEL HOUSING QUALIFIED",flush=True)
    from .panel_single_cut_verify import verify as verify_single_cut
    verify_single_cut(root,out,source,contract,reference)
    from .panel_full_verify import verify
    verify(root,default,source)
    from .panel_embedded_verify import verify as verify_embedded
    verify_embedded(root,source)
    from .panel_frame_fit_probe import verify as verify_frame
    verify_frame(root)


if __name__=="__main__":
    main()
