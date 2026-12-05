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
    base=source.parents[4]/"subassemblies/hub75_display_frame_2panel/reference"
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


def grid_poses(source):
    # Independent legacy source contract: pinned five-panel SCPF layout,
    # axis-angle rotations converted to row-vector world transforms.
    legacy=source.parents[4]/"subassemblies/hub75_screen/scpf/model.py"
    raw=legacy.read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()=="a55baa8f36f98e8aa47b95a1dd078282696edb92"
    poses=[]
    for index in range(5):
        axis,degrees=([0,1,-1],180) if index in (1,3) else ([1,0,0],90)
        x,y,z=[v/math.hypot(*axis) for v in axis]
        angle=math.radians(degrees)
        c,s,t=math.cos(angle),math.sin(angle),1-math.cos(angle)
        rot=[[c+x*x*t,x*y*t-z*s,x*z*t+y*s],
             [y*x*t+z*s,c+y*y*t,y*z*t-x*s],
             [z*x*t-y*s,z*y*t+x*s,c+z*z*t]]
        poses.append([[rot[j][i] for j in range(3)]+[0] for i in range(3)]
                     +[[(index-2)*160,0,160,1]])
    return poses


def world_point(matrix, point):
    # Retained native occurrences store row-vector transforms.
    return [sum(point[i]*matrix[i][j] for i in range(3))+matrix[3][j] for j in range(3)]


def expected_world(records,poses):
    result=[]
    for index,pose in enumerate(poses):
        side=f"panel-{index}"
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


def verify(root,records,source,*,grid=False,edit=False):
    out=root/"panel-detail-oracle"
    poses=grid_poses(source) if grid else source_poses(source)
    count=5 if grid else 2
    assert not (grid and edit)
    prefix="panel-pair-edit" if edit else ("panel-grid" if grid else "panel-pair")
    tag="PANEL PAIR EDIT" if edit else ("PANEL GRID" if grid else "PANEL PAIR")
    expected=expected_world({**records,"housing":HOUSING},poses)
    assert len(expected)==8*count
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        try:
            result=engine.execute(engine.load_file_model(source))
        except Exception:
            (out/f"{prefix}-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
            print(tag+" FAILURE "+json.dumps(backend.trace[-5:],default=str),flush=True)
            raise
        assert not result.simulated
        # S96 native taper is required, not a geometrically equivalent Loft.
        commands=[row["request"]["params"]["arguments"] for row in backend.trace
                  if "request" in row and "command" in row["request"].get("params",{}).get("arguments",{})]
        drafts=[c["params"] for c in commands if c["command"]=="solid.extrude" and "taper" in c["params"]]
        assert len(drafts)==1 and drafts[0]["operation"]=="join",drafts
        assert not any(c["command"]=="solid.loft" for c in commands)
        (out/f"{prefix}-native-taper.json").write_text(json.dumps(drafts,indent=2)+"\n")
        print(tag+" NATIVE TAPER "+json.dumps(drafts),flush=True)
        def check(stage):
            bodies=[asdict(b) for b in engine.measure()]
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            components=query(backend,"component.list",{"compact":True})
            (out/f"{prefix}-{stage}.json").write_text(json.dumps({
                "bodies":bodies,"mass":mass,"components":components,"expected":expected,
                "result":asdict(result)},indent=2)+"\n")
            rows=[o for o in mass["occurrences"] if o["bodies"]]
            print(tag+" INVENTORY "+json.dumps({"stage":stage,"bodies":len(bodies),
                "placements":len(rows),"definitions":len({o["component"] for o in rows}),
                "occurrences":[{"name":o["name"],"component":o["component"],"occurrence":o["occurrence"]}
                               for o in rows]}),flush=True)
            assert len(bodies)==len(rows)==8*count,(bodies,rows)
            assert all(len(o["bodies"])==1 and o["bodies"][0]["closed"] for o in rows)
            # Unique definitions: housing, data, power, down, right.
            # Two instances of a panel, each with its own linked detail placements.
            counts={}
            for o in rows:
                counts[o["component"]]=counts.get(o["component"],0)+1
            assert sorted(counts.values())==[count,count,2*count,2*count,2*count],counts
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
        saved=out/f"{prefix}.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        assert check("reopened")==before,"Native hierarchy identities or poses changed"
        if edit:
            from .parameter_verification import _parameter_table, verify_table
            # The standalone independent retained source bore-state oracle
            # (47447599028) measured 321748.10237949115 mm³ at diameter 3.2.
            # Only the bore changes; envelope and all detail stations remain fixed.
            parameter="hole_diameter_mm"
            verify_table(_parameter_table(backend),{parameter:{"unit":"mm","value":3.0}},[])
            changes=[]
            for value,volume in ((3.2,321748.10237949115),(3.0,HOUSING["body"]["volume_mm3"])):
                change=query(backend,"parameters.change",{"name":parameter,"expression":value})
                assert not change["errors"] and (change["recomputed"]>0 or change.get("restored",0)>0),change
                table=_parameter_table(backend)
                verify_table(table,{parameter:{"unit":"mm","value":value}},[])
                for row in expected:
                    if row["label"].endswith("/housing"):
                        row["volume_mm3"]=volume
                assert check(f"bore-{value}")==before,"Shared geometry edit changed occurrence identity or pose"
                report=query(backend,"inspect.interference",{"budget_s":120})
                assert not report["unchecked"] and not report["budget_exceeded"] and not report["interferences"],report
                changes.append({"value":value,"housing_volume_mm3":volume,"change":change,
                                "table":table,"interference":report})
                print(f"{tag} BORE {value} BOTH LINKED HOUSINGS QUALIFIED",flush=True)
            (out/f"{prefix}-edits.json").write_text(json.dumps(changes,indent=2)+"\n")
            engine.save(out/f"{prefix}-restored.sc")
        interference=query(backend,"inspect.interference",{"budget_s":120})
        (out/f"{prefix}-interference.json").write_text(json.dumps(interference,indent=2)+"\n")
        assert not interference["unchecked"] and not interference["budget_exceeded"]
        assert not interference["interferences"],interference
        query(backend,"file.export_step",{"path":str((out/f"{prefix}.step").resolve())})
        batch.snapshot(out/f"{prefix}.png",{"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":920 if grid else 520,"fov":0})
        print(f"{tag} QUALIFIED {8*count} placements / 5 body definitions, reopened",flush=True)
