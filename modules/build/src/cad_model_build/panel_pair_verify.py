"""Independent source pose and world geometry checks for linked panel hierarchy."""
from dataclasses import asdict
import hashlib
import itertools
import json
import math
from .snapshot_batch import SnapshotBatch, query, reset_document

# Housing reference measured independently in run 47447599028, commit
# 752b051668f96fdd63f95324967aefe47d81108d. Same qualified candidate blob.
HOUSING = {"station":[0,0,0],"body":{"minimum":[-79.85,-159.855,0],
    "maximum":[79.85,159.855,17.5],"volume_mm3":321824.066089855}}
SOURCE_FILES = {
    "hub75-screen-2panel-couplers-clamp.json":"2c2d566ff80d00b798f63758b751fc98117999f1",
    "hub75-screen-2panel-couplers-clamp(3).json":"11d33d7c67e54bb993df1cb6c1005bf351d4a7c3",
}


def source_poses(source):
    base=source.parents[3]/"subassemblies/hub75_display_frame_2panel/reference"
    matrices=[]
    for filename,blob in SOURCE_FILES.items():
        raw=(base/filename).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob
        data=json.loads(raw)
        poses=sorted((o["transform"] for o in data["occurrences"] if o["component"]==1),
                     key=lambda m:m[3][0])
        assert len(poses)==2
        matrices.append(poses)
    assert matrices[0]==matrices[1],"Source frame panel poses disagree"
    return matrices[0]


def world_point(matrix, point):
    # Retained native occurrences store row-vector transforms.
    return [sum(point[i]*matrix[i][j] for i in range(3))+matrix[3][j] for j in range(3)]


def expected_world(records,poses):
    result=[]
    for side,pose in zip(("left","right"),poses,strict=True):
        for label,record in records.items():
            body=record["body"]
            corners=itertools.product(*zip(body["minimum"],body["maximum"],strict=True))
            points=[world_point(pose,[v+s for v,s in zip(c,record["station"],strict=True)]) for c in corners]
            result.append({"label":f"{side}/{label}","volume_mm3":body["volume_mm3"],
                "minimum":[min(p[i] for p in points) for i in range(3)],
                "maximum":[max(p[i] for p in points) for i in range(3)]})
    return result


def near(a,b,tol):
    return math.isclose(a,b,abs_tol=tol,rel_tol=0)


def verify(root,records,source):
    out=root/"panel-detail-oracle"
    poses=source_poses(source)
    expected=expected_world({**records,"housing":HOUSING},poses)
    assert len(expected)==16
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        try:
            result=engine.execute(engine.load_file_model(source))
        except Exception:
            (out/"pair-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
            print("PANEL PAIR FAILURE "+json.dumps(backend.trace[-5:],default=str),flush=True)
            raise
        assert not result.simulated
        def check(stage):
            bodies=[asdict(b) for b in engine.measure()]
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            components=query(backend,"component.list",{"compact":True})
            (out/f"panel-pair-{stage}.json").write_text(json.dumps({
                "bodies":bodies,"mass":mass,"components":components,"expected":expected,
                "result":asdict(result)},indent=2)+"\n")
            rows=[o for o in mass["occurrences"] if o["bodies"]]
            print("PANEL PAIR INVENTORY "+json.dumps({"stage":stage,"bodies":len(bodies),
                "placements":len(rows),"definitions":len({o["component"] for o in rows}),
                "occurrences":[{"name":o["name"],"component":o["component"],"occurrence":o["occurrence"]}
                               for o in rows]}),flush=True)
            assert len(bodies)==len(rows)==16,(bodies,rows)
            assert all(len(o["bodies"])==1 and o["bodies"][0]["closed"] for o in rows)
            # Unique definitions: housing, data, power, down, right.
            # Two instances of a panel, each with its own linked detail placements.
            counts={}
            for o in rows:
                counts[o["component"]]=counts.get(o["component"],0)+1
            assert sorted(counts.values())==[2,2,4,4,4],counts
            remaining=bodies.copy()
            for e in expected:
                matches=[b for b in remaining if b["closed"]
                    and near(b["volume_mm3"],e["volume_mm3"],.05)
                    and all(near(x,y,.0001) for key in ("minimum","maximum")
                            for x,y in zip(b[key],e[key],strict=True))]
                assert len(matches)==1,(e,matches,remaining)
                remaining.remove(matches[0])
            assert not remaining
            # Preserve exact observed native occurrence/definition relationships
            # (a nested instance may repeat a local occurrence ID on another path).
            return sorted(json.dumps({k:o.get(k) for k in ("occurrence","component","name","path","frame")},
                                     sort_keys=True) for o in rows)
        before=check("before")
        saved=out/"panel-pair.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        assert check("reopened")==before,"Native hierarchy identities or poses changed"
        interference=query(backend,"inspect.interference",{"budget_s":120})
        (out/"panel-pair-interference.json").write_text(json.dumps(interference,indent=2)+"\n")
        assert not interference["unchecked"] and not interference["budget_exceeded"]
        assert not interference["interferences"],interference
        query(backend,"file.export_step",{"path":str((out/"panel-pair.step").resolve())})
        batch.snapshot(out/"panel-pair.png",{"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":520,"fov":0})
        print("PANEL PAIR QUALIFIED 16 placements / 5 body definitions, reopened",flush=True)
