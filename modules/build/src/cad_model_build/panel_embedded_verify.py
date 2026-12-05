"""Independently replay both embedded frame panel definitions in local coordinates.

Compare the historical fixed numeric frame definitions with the separate retained
v2 panel source, before using that source as a shared frame component.
"""
from dataclasses import asdict
import importlib.util
import json
import math
from pathlib import Path
from .snapshot_batch import SnapshotBatch, query, reset_document

FRAME_SOURCES = {
    "female-slot": ("hub75-screen-2panel-couplers-clamp.json",
                    "2c2d566ff80d00b798f63758b751fc98117999f1"),
    "male-dovetail": ("hub75-screen-2panel-couplers-clamp(3).json",
                      "11d33d7c67e54bb993df1cb6c1005bf351d4a7c3"),
}


def verify(root, source):
    out = root / "panel-housing-oracle"
    spec = importlib.util.spec_from_file_location("panel_reference_source", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    base = source.parents[4] / "subassemblies/hub75_display_frame_2panel/reference"

    class EmbeddedPanel(module.PanelSource):
        def sketch(self, backend, feature_id):
            f = self.features[feature_id]
            assert f["component"] == 1
            p = f["plane"]
            kind = p["type"]
            if kind == "origin":
                origin, x_dir = [0,0,0], [1,0,0]
                y_dir = {"XY":[0,1,0],"XZ":[0,0,-1]}[p["name"]]
            elif kind == "offset":
                assert p["base"]["name"] == "XY"
                origin, x_dir, y_dir = [0,0,self.number(p["distance"])], [1,0,0], [0,1,0]
            elif kind == "face":
                assert feature_id == 8 and p["name"] == "F7:end"
                plane = p["plane"]
                origin,x_dir,y_dir = (plane[k] for k in ("origin","x_dir","y_dir"))
            else:
                raise ValueError(kind)
            identity = query(backend,"sketch.create",{"name":f"Embedded {feature_id}",
                "plane":{"origin":origin,"x_dir":x_dir,"y_dir":y_dir},"frame":"component"})["sketch"]
            s=f["sketch"]
            def point(i):
                q=s["points"][i]
                return [self.number(q.get("exprs",{}).get(k,q["pos"][j]))
                    for j,k in enumerate(("x","y"))]
            for c in s["curves"]:
                if c.get("construction"):
                    continue
                start,end=point(c["a"]),point(c["b"])
                if c["type"]=="line":
                    query(backend,"sketch.line",{"points":[start,end]})
                elif c["type"]=="arc":
                    assert feature_id==8
                    center=point(c["c"])
                    u=[a-b for a,b in zip(start,center,strict=True)]
                    v=[a-b for a,b in zip(end,center,strict=True)]
                    assert math.isclose(math.hypot(*u),math.hypot(*v),abs_tol=1e-8)
                    assert abs(sum(a*b for a,b in zip(u,v,strict=True)))<1e-7
                    mid=[a+(b+c)/math.sqrt(2) for a,b,c in zip(center,u,v,strict=True)]
                    query(backend,"sketch.arc.three_point",{"start":start,"through":mid,"end":end,"connect":True})
                else:
                    raise ValueError(c["type"])
            assert query(backend,"sketch.finish",{})["profiles"]=={3:1,5:1,6:1,8:4,48:1,50:1}[feature_id]
            return identity

        def execute(self,backend,f):
            assert f["component"]==1
            if f["type"]=="hole":
                f={**f,"at":f["position"]}
            super().execute(backend,f)

    records={}
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("embedded")
        for label,(name,blob) in FRAME_SOURCES.items():
            raw=(base/name).read_bytes()
            assert module.blob_id(raw)==blob
            data=json.loads(raw)
            replay=EmbeddedPanel(data,{})
            operations=[f for f in data["features"] if f.get("component")==1 and f["type"]!="sketch"]
            assert [f["id"] for f in operations]==[4,7,9,*range(10,48),49,51]
            reset_document(engine,backend)
            for feature in operations:
                try:
                    replay.execute(backend,feature)
                except Exception as exc:
                    raise RuntimeError(f"Embedded {label}, feature {feature['id']}") from exc
                (body,)=engine.measure()
                assert body.closed and body.volume_mm3>0
            saved=out/f"embedded-{label}.step"
            query(backend,"file.export_step",{"path":str(saved.resolve()),"bodies":[body.name]})
            query(backend,"file.insert_step",{"path":str((out/"default.step").resolve()),"name":"SeparateV2","link":False})
            reference,=[b for b in engine.measure() if b.name!=body.name]
            comparison=query(backend,"inspect.compare",{"a":body.name,"b":reference.name,
                "tolerance":.05,"spacing":.25,"measure_regions":False})
            occurrences=[o for o in data["occurrences"] if o["component"]==1]
            assert len(occurrences)==2
            record={"source_git_blob":blob,"body":asdict(body),"reference":asdict(reference),
                "operations":[f["id"] for f in operations],"occurrences":occurrences,
                "comparison":comparison}
            record["passed"]=(comparison.get("identical") is True
                and 0<=comparison["deviation"]["max_mm"]<=.05
                and abs(comparison["difference"]["volume_mm3"])<=.05)
            records[label]=record
            (out/"embedded-frame-panel-report.json").write_text(json.dumps(records,indent=2)+"\n")
            print("EMBEDDED FRAME PANEL "+json.dumps({"label":label,"passed":record["passed"],
                "comparison":comparison,"occurrences":occurrences}),flush=True)
    assert all(r["passed"] for r in records.values()),"Embedded frame panel differs from standalone v2"
