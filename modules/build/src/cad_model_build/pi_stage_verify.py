"""Isolate Pi enclosure source/candidate deviations after each native operation.

The pinned source replay is independent of the Forge candidate, and both
are compared to the same retained production STEP before claiming parity.
Generated prefix probes are private build evidence, not catalog variants.
"""
from dataclasses import asdict
import hashlib
import json
import math
from .snapshot_batch import SnapshotBatch, query, reset_document

SOURCE_BLOB = "3e40bc2825ac499647a3d8f7c9ecd5664da498ec"
STAGES = {
    4: "box", 5: "rounded", 7: "shell", 8: "rim", 12: "bosses",
    18: "front", 22: "end", 30: "vents", 34: "engraving",
}
# The markers are immediately after the associated operation; every prefix
# retains exactly the public modeling statements of the full candidate.
MARKERS = {
    "box": "        enclosure = enclosure.fillet(self.corner_radius_mm",
    "rounded": "        enclosure = enclosure.shell(self.wall_mm",
    "shell": "        enclosure = enclosure.fillet(1, edges=",
    "rim": "        # Native bosses",
    "bosses": "        # Preserve the measured production replay centers",
    "front": '        with Sketch("USB and Ethernet"',
    "end": "        # The exterior underside",
    "vents": "        # Engraving last",
    "engraving": "        if self.material is not None:",
}

def measured(engine):
    bodies=engine.measure()
    assert len(bodies)==1 and bodies[0].closed,bodies
    return asdict(bodies[0])


def verify(root,out,source,reference_volume):
    raw=source.with_name("production-replay.json").read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==SOURCE_BLOB
    replay=json.loads(raw)
    commands=replay["commands"]
    assert len(commands)==37
    reference={}
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("reference")
        reset_document(engine,backend)
        top=None
        for index,row in enumerate(commands):
            command=row["command"]
            params=dict(row["params"])
            if index==7:
                assert params["faces"]==["$topology_face_name_1"] and top
                params["faces"]=[top]
            result=query(backend,command,params)
            if index==6:
                faces=[face for face in result["faces"]
                    if face.get("plane_normal")==[0,0,1] and face.get("point")
                    and math.isclose(face["point"][2],24,abs_tol=1e-8)
                    and face.get("exact") and face.get("name")]
                assert len(faces)==1,faces
                top=faces[0]["name"]
            if index in STAGES:
                label=STAGES[index]
                reference[label]=measured(engine)
                print("PI SOURCE STAGE "+json.dumps({"stage":label,**reference[label]}),flush=True)
        assert math.isclose(reference["engraving"]["volume_mm3"],reference_volume,abs_tol=.05,rel_tol=0),reference
        (out/"source-stages.json").write_text(json.dumps(reference,indent=2)+"\n")
        engine.save(out/"source-replayed.sc")
        query(backend,"file.export_step",{"path":str((out/"source-replayed.step").resolve())})
    candidate={}
    source_text=source.read_text()
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        for label,marker in MARKERS.items():
            assert source_text.count(marker)==1,marker
            prefix=source_text.replace(marker,"        return enclosure\n\n"+marker,1)
            path=out/f"stage-{label}.py"
            path.write_text(prefix)
            reset_document(engine,backend)
            result=engine.execute(engine.load_file_model(path))
            assert not result.simulated
            candidate[label]=measured(engine)
            print("PI CANDIDATE STAGE "+json.dumps({"stage":label,**candidate[label]}),flush=True)
        (out/"candidate-stages.json").write_text(json.dumps(candidate,indent=2)+"\n")
    comparison=[]
    previous=0
    for label in MARKERS:
        r,c=reference[label],candidate[label]
        delta=c["volume_mm3"]-r["volume_mm3"]
        comparison.append({"stage":label,"source_volume_mm3":r["volume_mm3"],
            "candidate_volume_mm3":c["volume_mm3"],"delta_mm3":delta,
            "incremental_delta_mm3":delta-previous,
            "source_bounds":[r["minimum"],r["maximum"]],
            "candidate_bounds":[c["minimum"],c["maximum"]]})
        previous=delta
    (out/"stage-comparison.json").write_text(json.dumps(comparison,indent=2)+"\n")
    print("PI STAGE COMPARISON "+json.dumps(comparison),flush=True)
    assert all(abs(row["delta_mm3"])<=.05 and row["source_bounds"]==row["candidate_bounds"] for row in comparison), comparison
