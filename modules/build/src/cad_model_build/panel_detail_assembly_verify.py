"""Temporary native linked occurrence check against seven retained source stations."""
import json
import math
from dataclasses import asdict
from .snapshot_batch import SnapshotBatch, query, reset_document


def verify(root,records,source):
    out=root/"panel-detail-oracle"
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("assembly")
        reset_document(engine,backend)
        try:
            result=engine.execute(engine.load_file_model(source))
        except Exception:
            (out/"assembly-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
            print("PANEL DETAIL ASSEMBLY FAILURE "+json.dumps(backend.trace[-4:],default=str),flush=True)
            raise
        assert not result.simulated
        labels={c.occurrence:c.occurrence_name for c in result.created_components if c.bodies}
        labels.update({c.occurrence:c.name for c in result.created_occurrences})
        assert len(labels)==7 and set(labels.values())==set(records),labels
        def check():
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            observed={labels[o["occurrence"]]:o for o in mass["occurrences"] if o["bodies"]}
            assert set(observed)==set(records)
            for name,o in observed.items():
                expected=records[name]
                (body,)=o["bodies"]
                assert body["closed"]
                assert math.isclose(body["volume_mm3"],expected["body"]["volume_mm3"],abs_tol=.05)
                for key,vector in (("origin",expected["station"]),("x",[1,0,0]),("y",[0,1,0]),("z",[0,0,1])):
                    assert all(math.isclose(a,b,abs_tol=1e-7,rel_tol=0) for a,b in
                               zip(o["frame"][key],vector,strict=True)),(name,key,o["frame"],vector)
            for a,b in (("data","data_upper"),("arrow_down","arrow_down_lower"),("arrow_right","arrow_right_lower")):
                assert observed[a]["component"]==observed[b]["component"],(a,b)
            assert len({o["component"] for o in observed.values()})==4
            return mass
        before=check()
        saved=out/"details-assembly.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        after=check()
        (out/"details-assembly-report.json").write_text(json.dumps({"result":asdict(result),
            "before":before,"after":after},indent=2)+"\n")
        print("PANEL DETAIL ASSEMBLY QUALIFIED 7 placements / 4 definitions, reopened",flush=True)
        query(backend,"file.export_step",{"path":str((out/"details-assembly.step").resolve())})
        batch.snapshot(out/"details-assembly.png",{"target":[0,0,4],"yaw":-.4,"pitch":.65,"distance":460,"fov":0})
