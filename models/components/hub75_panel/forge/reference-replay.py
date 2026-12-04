"""Independent retained v2 housing replay in the original XY/Z local frame."""
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path

from cad_model_build.snapshot_batch import SnapshotBatch, query, reset_document

OWNER = Path(__file__).resolve().parents[1]
SOURCE = OWNER / "reference/hub75_improved_v2.json"
SOURCE_SHA256 = "6ca80ad1c6c0e790ab7607097f5a6e9f2450c5b4f90406d94c76a66664ab3ce0"
SOURCE_BLOB = "0f6421023ee2089e9c4b44746376222f28b275fd"
STATES = {
    "default": {},
    "depth": {"depth": 15.0},
    "rail": {"rear_side_rail": 13.0},
    "bore": {"hole_diameter": 3.2},
    "restored": {},
}
# Reuse the independent numeric expression evaluator, not any CAD candidate.
spec = importlib.util.spec_from_file_location("edge_numeric_source",
    OWNER.parent / "hub75_frame_coupler_edge_plain/forge/reference-replay.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()


class PanelSource(module.NumericSource):
    def point(self, coordinates):
        return [self.number(v) for v in coordinates]

    def sketch(self, backend, feature_id):
        f = self.features[feature_id]
        p = f["plane"]
        kind = p["type"]
        if kind == "origin":
            assert p["name"] == "XY"
            origin, x_dir, y_dir = [0,0,0], [1,0,0], [0,1,0]
        elif kind == "offset":
            assert p["base"]["name"] == "XY"
            origin, x_dir, y_dir = [0,0,self.number(p["distance"])], [1,0,0], [0,1,0]
        elif kind == "face":
            assert feature_id == 54 and p["name"] == "F5:end"
            origin, x_dir, y_dir = [0,0,self.name("depth")], [1,0,0], [0,1,0]
        elif kind == "placed":
            origin, x_dir, y_dir = self.point(p["origin"]), p["x_dir"], p["y_dir"]
        else:
            raise ValueError(kind)
        identity = query(backend, "sketch.create", {"name":f"Source {feature_id}",
            "plane":{"origin":origin,"x_dir":x_dir,"y_dir":y_dir},"frame":"component"})["sketch"]
        s = f["sketch"]

        def point(i):
            q = s["points"][i]
            return [self.number(q.get("exprs",{}).get(k,q["pos"][j]))
                    for j,k in enumerate(("x","y"))]

        for c in s["curves"]:
            if c.get("construction"):
                continue
            start,end=point(c["a"]),point(c["b"])
            if c["type"]=="line":
                query(backend,"sketch.line",{"points":[start,end]})
            elif c["type"]=="arc":
                # All retained bay arcs are exact quarter circles with
                # expression-driven centers and endpoints. Derive their midpoint
                # from those three source points, never a candidate contour.
                assert feature_id==54
                center=point(c["c"])
                u=[a-b for a,b in zip(start,center,strict=True)]
                v=[a-b for a,b in zip(end,center,strict=True)]
                rad=math.hypot(*u)
                assert math.isclose(rad,math.hypot(*v),abs_tol=1e-8)
                assert abs(sum(a*b for a,b in zip(u,v,strict=True)))<1e-7
                mid=[a+(b+c)/math.sqrt(2) for a,b,c in zip(center,u,v,strict=True)]
                query(backend,"sketch.arc.three_point",{"start":start,"through":mid,"end":end,"connect":True})
            else:
                raise ValueError(c["type"])
        assert query(backend,"sketch.finish",{})["profiles"]=={1:1,3:1,4:1,54:4,46:2}[feature_id]
        return identity

    def execute(self,backend,f):
        kind=f["type"]
        if kind=="sketch":
            return
        assert not f["suppressed"]
        if kind=="hole":
            assert f["hole"]["type"]=="simple"
            query(backend,"solid.hole",{"targets":["Retained"],"position":self.point(f["at"]),
                "direction":f["direction"],"diameter":self.number(f["diameter"]),
                "depth":self.number(f["depth"])})
            return
        op="new" if f["operation"]=="new_body" else f["operation"]
        args={"operation":op}
        if op=="new":
            args["body_name"]="Retained"
        else:
            args["targets"]=["Retained"]
        if kind=="extrude":
            args.update(sketch=self.sketch(backend,f["sketch"]),
                distance=self.number(f["extent"]["distance"]), direction=f["extent"]["direction"])
        elif kind=="loft":
            args["sections"]=[{"sketch":self.sketch(backend,section["sketch"])} for section in f["sections"]]
        elif kind=="cylinder":
            args.update(base=self.point(f["base"]),axis=f["axis"],
                diameter=2*self.number(f["radius"]),height=self.number(f["height"]))
        else:
            raise ValueError(kind)
        query(backend,f"solid.{kind}",args)


def generate(out):
    raw=SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA256
    assert blob_id(raw)==SOURCE_BLOB
    source=json.loads(raw)
    # The retained feature list is chronological; 54 precedes cut 7.
    features=[f for f in source["features"] if f["id"]<=47 or f["id"]==54]
    operations=[f for f in features if f["type"]!="sketch"]
    assert [f["id"] for f in operations]==[2,5,7,*range(8,46),47]
    out.mkdir(parents=True,exist_ok=True)
    records={}
    with SnapshotBatch(out) as batch:
        engine,backend=batch.session("reference")
        for label,changes in STATES.items():
            reset_document(engine,backend)
            replay=PanelSource(source,changes)
            stages=[]
            for feature in operations:
                try:
                    replay.execute(backend,feature)
                except Exception as exc:
                    raise RuntimeError(f"Retained housing {label}, feature {feature['id']}") from exc
                (body,)=engine.measure()
                assert body.closed and body.volume_mm3>0
                stages.append({"feature":feature["id"],"volume_mm3":body.volume_mm3})
            path=out/f"{label}.step"
            query(backend,"file.export_step",{"path":str(path.resolve()),"bodies":[body.name]})
            data=path.read_bytes()
            records[label]={"body":asdict(body),"parameters":{p["name"]:replay.name(p["name"]) for p in source["params"]},
                "features":stages,"step_git_blob":blob_id(data),"step_sha256":hashlib.sha256(data).hexdigest()}
            print("PANEL ORACLE "+json.dumps({"state":label,**records[label]}),flush=True)
            (out/"report.json").write_text(json.dumps(records,indent=2)+"\n")
    return records
