"""Temporary full Pi model diagnostic; keep the qualified shell/vent control."""
import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from .runtime import run
from .snapshot_batch import SnapshotBatch, query, reset_document
from .reference_verification import reference_bytes, verify_saved_reference


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    run(args.plan)
    root=args.plan.parent
    out=root/"pi-full-oracle"
    out.mkdir(parents=True,exist_ok=True)
    source=Path("/workspace/models/basic/plastic_enclosure_pi/forge/full_probe.py")
    contract={"file":"production-reference.step","git_blob":"f87bd1aee2550576a062562db10febfcb99bf8fd",
              "tolerance_mm":0.05,"volume_tolerance_mm3":0.05,"spacing_mm":0.25}
    reference=out/"reference.step"
    data=reference_bytes(source,contract)
    reference.write_bytes(data)
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        imported=query(backend,"file.insert_step",{"path":str(reference.resolve()),"name":"Retained","link":False})
        assert imported["content_sha256"]==hashlib.sha256(data).hexdigest()
        (body,)=engine.measure()
        assert body.closed
        (out/"reference.json").write_text(json.dumps(asdict(body),indent=2)+"\n")
        print("PI RETAINED REFERENCE "+json.dumps(asdict(body)),flush=True)
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        try:
            model=engine.load_file_model(source)
            (out/"ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
            result=engine.execute(model)
            assert not result.simulated
            bodies=[asdict(b) for b in engine.measure()]
            (out/"candidate.json").write_text(json.dumps(bodies,indent=2)+"\n")
            print("PI FULL CANDIDATE "+json.dumps(bodies),flush=True)
            for name in ("Pi ports","USB and Ethernet","Floor vents","Pi 4 engraving"):
                info=query(backend,"sketch.inspect",{"sketch":name})
                points=[p["world"] for p in info.get("points",[]) if "world" in p]
                summary={"name":name,"plane":info.get("plane"),"world_plane":info.get("world_plane"),
                         "bounds":[[min(p[i] for p in points) for i in range(3)],
                                   [max(p[i] for p in points) for i in range(3)]] if points else None,
                         "profiles":[{"area_mm2":p.get("area_mm2"),"centroid_sketch":p.get("centroid_sketch")}
                                     for p in info.get("profiles",[])],"links":info.get("links")}
                (out/(name.replace(" ","-")+".json")).write_text(json.dumps(info,indent=2)+"\n")
                print("PI SKETCH "+json.dumps(summary),flush=True)
            engine.save(out/"candidate.sc")
            query(backend,"file.export_step",{"path":str((out/"candidate.step").resolve())})
        finally:
            (out/"session.json").write_text(json.dumps(backend.trace,indent=2,default=str)+"\n")
    from .pi_stage_verify import verify as verify_stages
    verify_stages(root,out,source,body.volume_mm3)
    with SnapshotBatch(root) as batch:
        verify_saved_reference(saved=out/"candidate.sc",source=source,batch=batch,
                               contract=contract,evidence=out/"comparison.json")
    print("PI FULL DEFAULT STEP QUALIFIED",flush=True)
    from .pi_edit_verify import verify as verify_edits
    verify_edits(root,out,source,body.volume_mm3)


if __name__=="__main__":
    main()
