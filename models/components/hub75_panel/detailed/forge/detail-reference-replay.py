"""Independent source replay of purchased connector/print mark envelopes."""
import hashlib
import importlib.util
import json
import math
from dataclasses import asdict
from pathlib import Path

from cad_model_build.snapshot_batch import SnapshotBatch, query, reset_document

OWNER = Path(__file__).resolve().parents[2]
SOURCE = OWNER/"reference/hub75_improved_v2.json"
spec = importlib.util.spec_from_file_location("edge_numeric_source",
    OWNER.parent/"hub75_frame_coupler/forge/edge/reference-replay.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def generate(out, changes=None):
    raw=SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="6ca80ad1c6c0e790ab7607097f5a6e9f2450c5b4f90406d94c76a66664ab3ce0"
    source=json.loads(raw)
    model=module.NumericSource(source,changes or {})
    out.mkdir(parents=True,exist_ok=True)
    records={}

    def numbers(xs):
        return [model.number(v) for v in xs]

    def feature(fid):
        return model.features[fid]

    def save(backend,engine,label,station):
        (body,)=engine.measure()
        assert body.closed and body.volume_mm3>0
        path=out/f"{label}.step"
        query(backend,"file.export_step",{"path":str(path.resolve()),"bodies":[body.name]})
        data=path.read_bytes()
        records[label]={"body":asdict(body),"station":station,
            "step_git_blob":hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest(),
            "step_sha256":hashlib.sha256(data).hexdigest()}
        print("PANEL DETAIL ORACLE "+json.dumps({"label":label,**records[label]}),flush=True)

    def box(backend,f,origin):
        size={k:model.number(f[k]) for k in ("length","width","height")}
        corner=[v-o for v,o in zip(numbers(f["corner"]),origin,strict=True)]
        args={"corner":corner,**size,"operation":"new" if f["operation"]=="new_body" else "cut"}
        if args["operation"]=="new":
            args["body_name"]="Retained"
        else:
            args["targets"]=["Retained"]
        query(backend,"solid.box",args)

    with SnapshotBatch(out) as batch:
        engine,backend=batch.session("reference")
        for label,outer,cut in (("data",48,49),("data_upper",50,51),("power",52,None)):
            reset_document(engine,backend)
            f=feature(outer)
            x,y,z=numbers(f["corner"])
            origin=[x+model.number(f["length"])/2,y+model.number(f["width"])/2,z]
            box(backend,f,origin)
            if cut:
                box(backend,feature(cut),origin)
            save(backend,engine,label,origin)
        s=feature(56)["sketch"]
        assert feature(55)["rotate_axis"]==[1,0,0]
        assert model.number(feature(55)["angle"])==90
        assert numbers(feature(55)["translate"])==[0,0,model.name("height")/2]
        assert feature(56)["plane"]["x_dir"]==[1,0,0] and feature(56)["plane"]["y_dir"]==[0,0,1]
        assert len(s["curves"])==28
        for i,label in enumerate(("arrow_down","arrow_right","arrow_down_lower","arrow_right_lower")):
            reset_document(engine,backend)
            curves=s["curves"][i*7:i*7+7]
            def point(index):
                p=s["points"][index]
                x,y=[model.number(p.get("exprs",{}).get(k,p["pos"][j])) for j,k in enumerate(("x","y"))]
                # Invert the source presentation-only X=90 rotation and Z translation.
                return [x,y-model.name("height")/2]
            points=[point(c["a"]) for c in curves]
            center=[(min(p[j] for p in points)+max(p[j] for p in points))/2 for j in (0,1)]
            local=lambda i:[v-o for v,o in zip(point(i),center,strict=True)]
            identity=query(backend,"sketch.create",{"name":"Retained mark",
                "plane":{"origin":[0,0,0],"x_dir":[1,0,0],"y_dir":[0,1,0]},"frame":"component"})["sketch"]
            for c in curves:
                assert c["type"]=="line" and not c.get("construction")
                query(backend,"sketch.line",{"points":[local(c["a"]),local(c["b"])]})
            assert query(backend,"sketch.finish",{})["profiles"]==1
            query(backend,"solid.extrude",{"sketch":identity,"distance":model.number(feature(57)["extent"]["distance"]),
                "direction":"positive","operation":"new","body_name":"Retained"})
            save(backend,engine,label,[*center,model.name("front_depth")])
        # Copy stations are independent source occurrences, not candidate copies.
        for first,second in (("data","data_upper"),("arrow_down","arrow_down_lower"),("arrow_right","arrow_right_lower")):
            a,b=records[first]["body"],records[second]["body"]
            for key in ("minimum","maximum"):
                assert all(math.isclose(x,y,abs_tol=1e-8) for x,y in zip(a[key],b[key],strict=True))
            assert math.isclose(a["volume_mm3"],b["volume_mm3"],abs_tol=1e-8)
    (out/"report.json").write_text(json.dumps(records,indent=2)+"\n")
    return records
