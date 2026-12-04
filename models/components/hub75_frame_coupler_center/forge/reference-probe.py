"""One-off independent reference replay from retained source features 65–81, 145–146 and 153–155.
Numeric original source coordinates; no import of the candidate or its pattern logic.
"""
import base64
import hashlib
import json
from pathlib import Path
from cad_model_build.snapshot_batch import query, reset_document

def _reference(backend, case):
    def sketch(feature):
        spec = case["sketches"][str(feature)]
        if spec["plane"] == "XZ":
            origin = [0, spec["offset"], 0]
            y_dir = [0, 0, 1]
        else:
            origin = [0, 0, spec["offset"]]
            y_dir = [0, 1, 0]
        identity = query(
            backend,
            "sketch.create",
            {
                "name": f"Retained {feature}",
                "plane": {
                    "origin": origin,
                    "x_dir": [1, 0, 0],
                    "y_dir": y_dir,
                },
                "frame": "component",
            },
        )["sketch"]
        for curve in spec["curves"]:
            if curve["type"] == "arc":
                query(
                    backend,
                    "sketch.arc.three_point",
                    {
                        "start": curve["start"],
                        "through": curve["through"],
                        "end": curve["end"],
                        "connect": True,
                    },
                )
            elif curve["type"] == "line":
                query(
                    backend,
                    "sketch.line",
                    {"points": [curve["start"], curve["end"]]},
                )
            else:
                query(
                    backend,
                    "sketch.circle.center",
                    {"center": curve["center"], "radius": curve["radius"]},
                )
        expected_profiles = {67: 4, 69: 2}.get(feature, 1)
        assert query(backend, "sketch.finish", {})["profiles"] == expected_profiles
        return identity

    for feature, distance, direction, operation in (
        (65, case["base"], "positive", "new"),
        (67, case["guide"] + 0.05, "negative", "join"),
        (69, case["guide"] + 0.05, "positive", "cut"),
    ):
        params = {
            "sketch": sketch(feature),
            "distance": distance,
            "direction": direction,
            "operation": operation,
        }
        if operation == "new":
            params["body_name"] = "Retained"
        else:
            params["targets"] = ["Retained"]
        query(backend, "solid.extrude", params)

    for feature, operation in ((71, "cut"), (73, "cut"), (75, "join"), (77, "join")):
        spec = case["sketches"][str(feature)]
        x = spec["curves"][0]["start"][0]
        query(
            backend,
            "solid.revolve",
            {
                "sketch": sketch(feature),
                "axis": {"origin": [x, 0, spec["offset"]], "dir": [0, 1, 0]},
                "angle": 360,
                "operation": operation,
                "targets": ["Retained"],
            },
        )
    query(
        backend,
        "solid.loft",
        {
            "sections": [{"sketch": sketch(79)}, {"sketch": sketch(80)}],
            "operation": "join",
            "targets": ["Retained"],
        },
    )



def verify(saved, batch):
    data = json.loads(Path(__file__).with_name("reference-source.json").read_text())
    engine, backend = batch.session("reference")
    reset_document(engine, backend)
    case = data["case"]
    _reference(backend, case)
    y = -case["base"]
    name = query(backend, "sketch.create", {"name": "Source feature 145", "plane": {"origin": [0,y,0], "x_dir": [1,0,0], "y_dir": [0,0,1]}, "frame": "component"})["sketch"]
    for loop in data["marks"]:
        for start,end in zip(loop,loop[1:]+loop[:1]):
            query(backend,"sketch.line",{"points":[start,end]})
    assert query(backend,"sketch.finish",{})["profiles"] == len(data["marks"])
    query(backend,"solid.extrude",{"sketch":name,"distance":data["mark_depth"],"direction":"negative","operation":"cut","targets":["Retained"]})
    # The source has individual circular profiles; replay each exact cylindrical
    # and conical segment as a radial cut, without candidate feature patterns.
    for i,(x,z) in enumerate(data["holes"]):
        name = query(backend,"sketch.create",{"name":f"Source hole {i}","plane":{"origin":[0,0,z],"x_dir":[1,0,0],"y_dir":[0,1,0]},"frame":"component"})["sketch"]
        loop = [[x,y],[x+data["radius"],y],[x+data["radius"],y+data["straight"]],[x+data["tip_radius"],y+data["depth"]],[x,y+data["depth"]]]
        for start,end in zip(loop,loop[1:]+loop[:1]):
            query(backend,"sketch.line",{"points":[start,end]})
        assert query(backend,"sketch.finish",{})["profiles"] == 1
        query(backend,"solid.revolve",{"sketch":name,"axis":{"origin":[x,0,z],"dir":[0,1,0]},"angle":360,"operation":"cut","targets":["Retained"]})
    (body,) = engine.measure()
    assert body.closed
    path = saved.with_name("independent-reference.step")
    query(backend,"file.export_step",{"path":str(path.resolve()),"bodies":["Retained"]})
    engine, backend = batch.session("verify")
    reset_document(engine,backend)
    query(backend,"doc.open",{"path":str(saved.resolve())})
    query(backend,"file.insert_step",{"path":str(path.resolve()),"name":"Reference","link":False})
    bodies = engine.measure()
    (ref,) = [b for b in bodies if b.name != "Center"]
    comparison=query(backend,"inspect.compare",{"a":"Center","b":ref.name,"tolerance":0.05,"spacing":0.25,"measure_regions":False})
    print("INDEPENDENT_REFERENCE_COMPARE "+json.dumps(comparison),flush=True)
    assert comparison["identical"] and comparison["deviation"]["max_mm"] <= 0.05 and abs(comparison["difference"]["volume_mm3"]) <= 0.05
    raw=path.read_bytes()
    print("INDEPENDENT_REFERENCE_BLOB "+hashlib.sha1(f"blob {len(raw)}\\0".encode()+raw).hexdigest(),flush=True)
    encoded=base64.b64encode(raw).decode()
    for i in range(0,len(encoded),8000):
        print("INDEPENDENT_REFERENCE_DATA "+encoded[i:i+8000],flush=True)
