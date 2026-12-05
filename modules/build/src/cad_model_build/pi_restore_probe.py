"""Temporary independent Pi correction qualification; never merge this runner."""
import argparse
import base64
from pathlib import Path
from .runtime import run_snapshot_batch
from dataclasses import asdict
import hashlib
import json
import math
from .snapshot_batch import SnapshotBatch, query, reset_document
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference

DEFAULT={"board_width_mm":85,"board_depth_mm":56,"height_mm":24,
         "wall_mm":2,"corner_radius_mm":5}
CHANGES=[{"board_width_mm":87},{"board_depth_mm":58},{"height_mm":26},
         {"wall_mm":2.2},{"corner_radius_mm":6},DEFAULT]


def replay_state(engine,backend,commands,values):
    reset_document(engine,backend)
    w=(values["board_width_mm"]+10)/2
    d=(values["board_depth_mm"]+10)/2
    h=values["height_mm"]
    wall=values["wall_mm"]
    names={"board_w":"board_width_mm","board_d":"board_depth_mm",
           "height":"height_mm","wall":"wall_mm"}
    top=None
    for i,row in enumerate(commands):
        command=row["command"]
        p=dict(row["params"])
        if i<4:
            p["expression"]=str(values[names[p["name"]]])
        elif i==5:
            p["radius"]=values["corner_radius_mm"]
            p["edges"]=[[x,y,h/2] for x,y in ((-w,-d),(w,-d),(w,d),(-w,d))]
        elif i==7:
            assert top
            p["faces"]=[top]
        elif i==8:
            p["edges"]=[[0,d,h]]
        elif 9<=i<=12:
            p["position"]=[*p["position"][:2],wall]
        elif i in (13,19,23,31):
            plane=dict(p["plane"])
            plane["origin"]={13:[0,-d,0],19:[w,0,0],23:[0,0,wall],31:[0,0,wall]}[i]
            p["plane"]=plane
        result=query(backend,command,p)
        if i==6:
            faces=[f for f in result["faces"] if f.get("plane_normal")==[0,0,1]
                   and f.get("point") and math.isclose(f["point"][2],h,abs_tol=1e-8)
                   and f.get("exact") and f.get("name")]
            assert len(faces)==1,faces
            top=faces[0]["name"]
    (body,)=engine.measure()
    assert body.closed
    assert all(math.isclose(a,b,abs_tol=.0001,rel_tol=0) for a,b in
               zip((*body.minimum,*body.maximum),(-w,-d,0,w,d,h),strict=True))
    return {k:v for k,v in asdict(body).items() if k!="name"}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    root=args.plan.parent
    plan=json.loads(args.plan.read_text())
    assert len(plan["models"])==1 and plan["models"][0]["id"]=="plastic-enclosure-pi"
    source=Path("/workspace")/plan["models"][0]["source"]
    out=root/"pi-restored-oracle"
    out.mkdir(parents=True,exist_ok=True)
    raw=source.with_name("production-replay.json").read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()=="3e40bc2825ac499647a3d8f7c9ecd5664da498ec"
    corrected=source.with_name("restored-replay.json").read_bytes()
    old=json.loads(raw)["commands"]
    commands=json.loads(corrected)["commands"]
    assert len(commands)==len(old)==37
    assert {i for i,(a,b) in enumerate(zip(old,commands,strict=True)) if a!=b}=={14,15,16,20,24,25,26,27,28}
    states=[]
    values=dict(DEFAULT)
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("reference")
        for idx,changes in enumerate([{},*CHANGES]):
            values.update(changes)
            body=replay_state(engine,backend,commands,values)
            path=out/("restored-reference.step" if idx==0 else f"edit-reference-{idx}.step")
            query(backend,"file.export_step",{"path":str(path.resolve())})
            blob=path.read_bytes()
            states.append({"changes":changes,"values":dict(values),"bodies":[body],
                "reference_step":{"file":path.name,
                 "git_blob":hashlib.sha1(f"blob {len(blob)}\0".encode()+blob).hexdigest(),
                 "tolerance_mm":.05,"volume_tolerance_mm3":.05,"spacing_mm":.25}})
            print("PI RESTORED ORACLE "+json.dumps(states[-1]),flush=True)
    assert states[0]["bodies"]==states[-1]["bodies"]
    contract=json.loads(source.with_suffix(".expected.json").read_text())
    contract.update(bodies=states[0]["bodies"],reference_step=states[0]["reference_step"],
                    edits=[{"changes":s["changes"],"bodies":s["bodies"]} for s in states[1:]])
    candidate=out/"model.py"
    candidate.write_bytes(source.read_bytes())
    candidate.with_suffix(".expected.json").write_text(json.dumps(contract,indent=2)+"\n")
    # Keep the original contract and STEP in the repository. Standard native
    # qualification reads the independent corrected oracle in private output.
    plan["models"][0]["source"]=str(candidate.resolve())
    run_snapshot_batch(root,plan,root,version_probes=1)
    saved=root/plan["models"][0]["native"]["sc"]
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        for i,state in enumerate(states[1:],1):
            changed=query(backend,"parameters.change",{"changes":state["changes"]})
            assert not changed["errors"] and (changed["recomputed"] or changed.get("restored")),changed
            engine.save(out/f"edit-{i}.sc")
    with SnapshotBatch(root) as batch:
        for i,state in enumerate(states[1:],1):
            verify_saved_reference(saved=out/f"edit-{i}.sc",source=candidate,
                batch=batch,contract=state["reference_step"],evidence=out/f"edit-{i}-comparison.json")
    print("PI RESTORED FULL SAVED EDITS AND STEP QUALIFIED",flush=True)
    print("PI RESTORED CONTRACT "+json.dumps(contract),flush=True)
    # Transfer the public model reference without regenerating it from the candidate.
    data=base64.b64encode((out/"restored-reference.step").read_bytes()).decode()
    for i in range(0,len(data),4096):
        print(f"PI RESTORED STEP {i//4096:04d} "+data[i:i+4096],flush=True)

if __name__=="__main__":
    main()
