"""Independent numeric replay of the retained Free clamp authoring documents.

Never imports the candidate. Use original point/through expressions and the
active source operations, not coordinates derived from candidate contours.
"""
import ast
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path

from cad_model_build.snapshot_batch import SnapshotBatch, query, reset_document

OWNER = Path(__file__).resolve().parents[1]
PARENT = OWNER.parents[1] / "subassemblies/hub75_display_frame_2panel/reference/hub75-screen-2panel-couplers-clamp.json"
SOURCES = {
    "female": ("HUB75 – losse Ø10 proefklem.json", "eb9c5d2cd3bbdd3bd6a586a96adefc38d37e7322", (2,13,15)),
    "male": ("HUB75 – losse 10 proefklem2.json", "6a4c6b53489faa7d78671b2b79c814f5c69c2dc7", (2,23,25)),
}
STATES = {"default": (10,0.4), "fit-03": (10,0.3), "fit-05": (10,0.5),
          "tube-11": (11,0.4), "restored": (10,0.4)}

# Reuse only the retained-source expression evaluator; never the Forge model.
spec = importlib.util.spec_from_file_location("edge_numeric_source",
    OWNER.parent / "hub75_frame_coupler_edge_plain/forge/reference-replay.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()


class ClampSource(module.NumericSource):
    def _visit(self, node):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            trig = {"sin":math.sin, "cos":math.cos, "tan":math.tan}
            if node.func.id in trig:
                assert len(node.args)==1 and not node.keywords
                return trig[node.func.id](math.radians(self._visit(node.args[0])))
        return super()._visit(node)

    def sketch(self, backend, feature_id):
        f = self.features[feature_id]
        plane = f["plane"]
        assert plane["type"]=="offset"
        kind = plane["base"]["name"]
        offset = self.number(plane["distance"])
        assert kind in ("XY","XZ")
        origin = [0,0,offset] if kind=="XY" else [0,offset,0]
        y_dir = [0,1,0] if kind=="XY" else [0,0,1]
        identity = query(backend,"sketch.create",{"name":f"Source {feature_id}",
            "plane":{"origin":origin,"x_dir":[1,0,0],"y_dir":y_dir},"frame":"component"})["sketch"]
        s = f["sketch"]

        def point(i):
            p=s["points"][i]
            x,y=[self.number(p.get("exprs",{}).get(k,p["pos"][j]))
                 for j,k in enumerate(("x","y"))]
            return [x,y] if kind=="XY" else [x,-y]

        for index,c in enumerate(s["curves"]):
            if c.get("construction"):
                continue
            if c["type"]=="line":
                query(backend,"sketch.line",{"points":[point(c["a"]),point(c["b"])]})
            elif c["type"]=="arc":
                through=[k["p"] for k in s["constraints"]
                         if k["type"]=="point_on_curve" and k["c"]==index]
                assert len(through)==1, (feature_id,index,through)
                a,b=c["a"],c["b"]
                if c.get("reversed"):
                    a,b=b,a
                query(backend,"sketch.arc.three_point",{"start":point(a),
                    "through":point(through[0]),"end":point(b),"connect":True})
            else:
                raise ValueError(c["type"])
        assert query(backend,"sketch.finish",{})["profiles"]==(2 if feature_id==24 else 1)
        return identity,kind

    def execute(self,backend,feature_id):
        f=self.features[feature_id]
        assert f["type"]=="extrude" and not f["suppressed"]
        sketch,kind=self.sketch(backend,f["sketch"])
        operation="new" if f["operation"]=="new_body" else f["operation"]
        direction=f["extent"]["direction"]
        if kind=="XZ":
            direction={"positive":"negative","negative":"positive"}[direction]
        params={"sketch":sketch,"distance":self.number(f["extent"]["distance"]),
                "direction":direction,"operation":operation}
        if operation=="new":
            params["body_name"]="Retained"
        else:
            params["targets"]=["Retained"]
        query(backend,"solid.extrude",params)


def generate(out):
    out.mkdir(parents=True,exist_ok=True)
    raw=PARENT.read_bytes()
    assert blob_id(raw)=="2c2d566ff80d00b798f63758b751fc98117999f1"
    chamfer=next(f for f in json.loads(raw)["features"] if f["id"]==199)
    assert chamfer["type"]=="chamfer" and not chamfer["suppressed"]
    reports={}
    with SnapshotBatch(out) as batch:
        engine,backend=batch.session("reference")
        for family,(name,digest,operations) in SOURCES.items():
            raw=(OWNER/"reference"/name).read_bytes()
            assert blob_id(raw)==digest
            source=json.loads(raw)
            assert source["configs"]["active"]=="Vrij – printstand"
            for state,(tube,fit) in STATES.items():
                reset_document(engine,backend)
                model=ClampSource(source,{"tube_d":tube,"clamp_interference":fit})
                assert math.isclose(model.name("clamp_bore"),tube-fit)
                stages=[]
                for operation in operations:
                    model.execute(backend,operation)
                    (body,)=engine.measure()
                    assert body.closed
                    stages.append({"feature":operation,"body":asdict(body)})
                if family=="female":
                    # The original parent amendment is exact at its default.
                    # For Free dimensional edits translate the original picks
                    # with the retained slot_back parameter; no new edge design.
                    dx=8.85-model.name("slot_back")
                    picks=[[x+dx,y,z] for x,y,z in chamfer["edges"]]
                    query(backend,"solid.chamfer",{"body":"Retained","edges":picks,
                        "distance":float(chamfer["distance"])})
                    (body,)=engine.measure()
                    assert body.closed
                    stages.append({"feature":199,"body":asdict(body)})
                label=f"{family}-{state}"
                path=out/f"{label}.step"
                query(backend,"file.export_step",{"path":str(path.resolve()),"bodies":[body.name]})
                data=path.read_bytes()
                reports[label]={"body":asdict(body),"stages":stages,"source_blob":digest,
                    "tube_d_mm":tube,"clamp_interference_mm":fit,"bore_mm":tube-fit,
                    "step_git_blob":blob_id(data),"step_sha256":hashlib.sha256(data).hexdigest()}
                (out/"report.json").write_text(json.dumps(reports,indent=2)+"\n")
                print(f"CLAMP ORACLE {label}: {json.dumps(reports[label])}",flush=True)
    return reports
