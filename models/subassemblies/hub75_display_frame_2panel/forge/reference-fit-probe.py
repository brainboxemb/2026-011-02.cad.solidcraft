"""Independent fixed-Medium fit diagnostic; Free geometry is NOT Installed.

Use pinned source STEP references, original source occurrence transforms and
active clamp body-copy features. No candidate assembly or physical approval.
"""
import argparse
import base64
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path

from cad_model_build.snapshot_batch import SnapshotBatch, query, reset_document

ROOT = Path("/workspace/models/components")
REF = ROOT.parent / "subassemblies/hub75_display_frame_2panel/reference"
SOURCES = {
    "rail": ("hub75-screen-2panel-couplers-clamp.json",
             "2c2d566ff80d00b798f63758b751fc98117999f1", "female",
             (180,181,182,183,219,220,221,222)),
    "receiver": ("hub75-screen-2panel-couplers-clamp(3).json",
                 "11d33d7c67e54bb993df1cb6c1005bf351d4a7c3", "male",
                 tuple(range(238,246))),
}

spec = importlib.util.spec_from_file_location("edge_numeric_source",
    ROOT/"hub75_frame_coupler/forge/edge/reference-replay.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()


def source_frame(o, datum):
    """Stored SolidCraft occurrence transforms use row-vector convention."""
    matrix = o["transform"]
    rot = [[matrix[j][i] for j in range(3)] for i in range(3)]
    translation = [sum(rot[i][j]*datum[j] for j in range(3))+matrix[3][i]
                   for i in range(3)]
    return [rot[i]+[translation[i]] for i in range(3)]


def clamp_frame(source, feature):
    assert not feature["suppressed"] and feature["copy"] is True
    assert [source.number(v) for v in feature["origin"]] == [0,0,0]
    axis = feature["rotate_axis"]
    x,y,z = [v/math.hypot(*axis) for v in axis]
    angle = math.radians(source.number(feature["angle"]))
    c,s,t = math.cos(angle),math.sin(angle),1-math.cos(angle)
    rot = [[c+x*x*t, x*y*t-z*s, x*z*t+y*s],
           [y*x*t+z*s, c+y*y*t, y*z*t-x*s],
           [z*x*t-y*s, z*y*t+x*s, c+z*z*t]]
    for i in range(3):
        for j in range(3):
            assert abs(rot[i][j]-round(rot[i][j]))<1e-10
            rot[i][j]=round(rot[i][j])
    translation=[source.number(v) for v in feature["translate"]]
    return [rot[i]+[translation[i]] for i in range(3)]


def insert(backend, out, label, owner, contract_path, matrix, *, reference_data=None):
    if reference_data is None:
        contract_path=ROOT/owner/"forge"/contract_path
        contract=json.loads(contract_path.read_text())["reference_step"]
        step=contract_path.with_name(contract["file"])
        data=step.read_bytes()
        assert blob_id(data)==contract["git_blob"], step
    else:
        data=reference_data
        contract={"git_blob":blob_id(data)}
    fixture=out/"fixtures"/(contract["git_blob"]+".step")
    fixture.parent.mkdir(exist_ok=True)
    fixture.write_bytes(data)
    result=query(backend,"file.insert_step",{"path":str(fixture.resolve()),
        "name":label,"link":False,"matrix":matrix})
    assert result["content_sha256"]==hashlib.sha256(data).hexdigest()
    assert len(result["bodies"])==1, result
    return {"label":label,"matrix":matrix,"reference_blob":contract["git_blob"],
            "import":result}


def tube(backend, source, feature, label):
    f=source.features[feature]
    assert not f["suppressed"]
    s=source.features[f["sketch"]]["sketch"]
    p=s["points"][s["curves"][0]["c"]]
    y,z=[source.number(p["exprs"][k]) for k in ("x","y")]
    outer,inner=[source.number(k["param"]) for k in s["constraints"]]
    length=source.number(f["extent"]["distance"])
    origin=[-length/2,y,z]
    query(backend,"solid.cylinder",{"base":origin,"axis":[1,0,0],
        "diameter":outer,"height":length,"operation":"new","body_name":label})
    query(backend,"solid.cylinder",{"base":[origin[0]-1,y,z],"axis":[1,0,0],
        "diameter":inner,"height":length+2,"operation":"cut","targets":[label]})
    return {"label":label,"source_feature":feature,"center":[0,y,z],
            "length":length,"outer":outer,"inner":inner,
            "volume":math.pi*(outer**2-inner**2)/4*length}


def classify(pair):
    def kind(side):
        part=pair.get(side+"_part") or {}
        path=part.get("path") or []
        text=" ".join([str(pair.get(side)),str(part.get("component")),*path]).lower()
        if "clamp-" in text: return "clamp"
        if "tube-" in text: return "tube"
        if "coupler-" in text: return "coupler"
        return "unknown"
    return "+".join(sorted((kind("a"),kind("b"))))


def plain_center_reference(out):
    # Reuse the independent retained source sketch/revolve replay, stopping
    # before the optional rear marking and tapered reference hole features.
    center=ROOT/"hub75_frame_coupler/forge/center"
    data=(center/"reference-source.json").read_bytes()
    assert blob_id(data)=="bd868082a3d1c8e378971e436dfb2db3fe68aa60"
    spec=importlib.util.spec_from_file_location("center_plain_oracle",center/"reference-replay.py")
    source=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    with SnapshotBatch(out) as batch:
        engine,backend=batch.session("reference")
        reset_document(engine,backend)
        source._reference(backend,json.loads(data)["case"])
        (body,)=engine.measure()
        assert body.closed and math.isclose(body.volume_mm3,17837.386443570107,abs_tol=.05,rel_tol=0),body
        path=out/"center-plain-reference.step"
        query(backend,"file.export_step",{"path":str(path.resolve()),"bodies":["Retained"]})
        return path.read_bytes()


def generate(out,*,patterned=True):
    out.mkdir(parents=True,exist_ok=True)
    records={}
    center_data=None if patterned else plain_center_reference(out)
    with SnapshotBatch(out) as batch:
        engine,backend=batch.session("reference")
        for interface,(filename,expected_blob,family,clamp_ids) in SOURCES.items():
            raw=(REF/filename).read_bytes()
            assert blob_id(raw)==expected_blob
            document=json.loads(raw)
            source=module.NumericSource(document,{})
            assert [source.name(n) for n in ("mid_size","mid_wall","mid_base","mid_guide")]==[80,4,3,6]
            half=source.name("panel_w")
            height=source.name("panel_h")
            y=-source.name("mid_datum")
            assert (half,height,y)==(160,320,-14.5)
            reset_document(engine,backend)
            imports=[]
            stem=("tube_receiver" if interface=="receiver" else "tube")+("_patterned" if patterned else "")
            specs={
                63:("Center", "hub75_frame_coupler","center/model.expected.json" if patterned else "center/variants/plain.expected.json",[0,y,height/2]),
                85:("Edge", "hub75_frame_coupler","edge/"+stem+".expected.json",[0,y,height]),
                90:("Left", "hub75_frame_coupler","corner/left_"+stem+".expected.json",[-half,y,height]),
                94:("Right", "hub75_frame_coupler","corner/right_"+stem+".expected.json",[half,y,height]),
            }
            for component,(name,owner,contract,datum) in specs.items():
                occs=[o for o in document["occurrences"] if o["component"]==component]
                assert len(occs)==(1 if component==63 else 2)
                for i,o in enumerate(occs):
                    label=f"Coupler-{name}-"+("Top" if i==0 else "Bottom")
                    matrix=source_frame(o,datum)
                    expected_z=height/2 if component==63 else (height if i==0 else 0)
                    assert math.isclose(matrix[2][3],expected_z,abs_tol=1e-8)
                    assert math.isclose(matrix[1][3],y,abs_tol=1e-8)
                    imports.append(insert(backend,out,label,owner,contract,matrix,
                        reference_data=center_data if component==63 else None))
            assert len(imports)==7
            tubes=[tube(backend,source,f,label) for f,label in
                   ((168,"Tube-Top"),(172,"Tube-Bottom"))]
            assert [t["center"] for t in tubes]==[[0,-6,330],[0,-6,-10]]
            assert all(t["outer"]==10 and t["inner"]==8 and t["length"]==360 for t in tubes)
            clamp_stations=[]
            for fid in clamp_ids:
                f=source.features[fid]
                matrix=clamp_frame(source,f)
                x,cy,z=[row[3] for row in matrix]
                clamp_stations.append((x,cy,z))
                assert cy==source.name("tube_axis_y") and z in (330,-10)
                label=f"Clamp-{('Top' if z>0 else 'Bottom')}-{x:+g}"
                imports.append(insert(backend,out,label,"hub75_tube_clamp",
                                      family+".expected.json",matrix))
            assert sorted(clamp_stations)==sorted((x,-6,z) for x in (-153,-20,20,153) for z in (-10,330))
            bodies=engine.measure()
            assert len(bodies)==17 and all(body.closed for body in bodies), bodies
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            report=query(backend,"inspect.interference",{"budget_s":120})
            summary=[{"a":p["a"],"b":p["b"],"kind":classify(p),
                      "volume_mm3":p["volume_mm3"],"bbox":p["bbox"]}
                     for p in report["interferences"]]
            records[interface]={"source_blob":expected_blob,"patterned":patterned,"imports":imports,
                "tubes":tubes,"bodies":[asdict(body) for body in bodies],
                "mass":mass,"interference":report,"summary":summary,
                "fit_qualified":False}
            (out/"report.json").write_text(json.dumps(records,indent=2)+"\n")
            print("FRAME FIT "+json.dumps({"interface":interface,
                "body_count":len(bodies),"checked":report["checked"],
                "summary":summary,"unchecked":report["unchecked"],
                "budget_exceeded":report["budget_exceeded"]}),flush=True)
            query(backend,"file.export_step",{"path":str((out/f"{interface}-free-diagnostic.step").resolve())})
            result=backend._require_session().call("screenshot",{
                "camera":{"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":520,"fov":0},
                "width":1280,"height":800,"grid":False,"axes":False})
            images=[item["data"] for item in result.get("content",[])
                    if item.get("type")=="image" and item.get("mimeType")=="image/png"]
            assert len(images)==1
            (out/f"{interface}-free-diagnostic.png").write_bytes(base64.b64decode(images[0],validate=True))
    return records


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    generate(parser.parse_args().output.resolve())
