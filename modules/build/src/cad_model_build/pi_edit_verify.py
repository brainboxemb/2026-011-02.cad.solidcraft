"""Independent numeric source replay for saved native full Pi edits.

Keep the original source commands, profile coordinates, material and point-pick
fillet behavior. Reposition only the source supports whose intended datum
moves with the envelope, floor or wall. Build an independent fresh oracle
for each state, not a second invocation of the Forge candidate.
"""
from dataclasses import asdict
import hashlib
import json
import math
from .snapshot_batch import SnapshotBatch, query, reset_document
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference
from .pi_stage_verify import SOURCE_BLOB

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


def verify(root,out,source,reference_volume):
    raw=source.with_name("production-replay.json").read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==SOURCE_BLOB
    commands=json.loads(raw)["commands"]
    assert len(commands)==37
    states=[]
    values=dict(DEFAULT)
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("reference")
        for idx,changes in enumerate([{},*CHANGES]):
            values.update(changes)
            body=replay_state(engine,backend,commands,values)
            path=out/f"pi-edit-reference-{idx}.step"
            query(backend,"file.export_step",{"path":str(path.resolve())})
            blob=path.read_bytes()
            states.append({"changes":changes,"values":dict(values),"bodies":[body],
                "reference_step":{"file":path.name,
                 "git_blob":hashlib.sha1(f"blob {len(blob)}\0".encode()+blob).hexdigest(),
                 "tolerance_mm":.05,"volume_tolerance_mm3":.05,"spacing_mm":.25}})
            print("PI EDIT ORACLE "+json.dumps(states[-1]),flush=True)
    assert math.isclose(states[0]["bodies"][0]["volume_mm3"],reference_volume,abs_tol=.05,rel_tol=0)
    assert states[0]["bodies"]==states[-1]["bodies"]
    contract={"tolerance_mm":.0001,"tolerance_mm3":.05,
        "bodies":states[0]["bodies"],
        "parameters":{k:{"value":v,"unit":"mm"} for k,v in DEFAULT.items()},
        "presentation":{"material":"PETG","density_g_cm3":1.27,"color":"#2A8696"},
        "edits":[{"changes":s["changes"],"bodies":s["bodies"]} for s in states[1:]]}
    (out/"full.expected.json").write_text(json.dumps(contract,indent=2)+"\n")
    with SnapshotBatch(root) as batch:
        verify_saved_parameters(saved=out/"candidate.sc",batch=batch,contract=contract,
                                evidence=out/"full-edits.json")
    # Repeat the same saved-edit sequence, saving each state, then compare
    # every reopened state against its own independent source STEP.
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str((out/"candidate.sc").resolve())})
        for i,state in enumerate(states[1:],1):
            changed=query(backend,"parameters.change",{"changes":state["changes"]})
            assert not changed["errors"] and (changed["recomputed"] or changed.get("restored")),changed
            engine.save(out/f"pi-edit-{i}.sc")
    with SnapshotBatch(root) as batch:
        for i,state in enumerate(states[1:],1):
            verify_saved_reference(saved=out/f"pi-edit-{i}.sc",source=out/"unused.py",
                batch=batch,contract=state["reference_step"],evidence=out/f"pi-edit-{i}-comparison.json")
    print("PI FULL SAVED EDITS AND STEP QUALIFIED",flush=True)
