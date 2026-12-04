"""Temporary full default panel occurrence and material inventory check."""
from dataclasses import asdict
import importlib.util
import json
import math
from .snapshot_batch import SnapshotBatch, query, reset_document


def verify(root,housing,source):
    out=root/"panel-housing-oracle"
    spec=importlib.util.spec_from_file_location("panel_detail_source",source.with_name("detail-reference-replay.py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    details=module.generate(out/"details")
    expected={**details,"housing":{**housing,"station":[0,0,0]}}
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("assembly")
        reset_document(engine,backend)
        try:
            result=engine.execute(engine.load_file_model(source.with_name("detailed_probe.py")))
        except Exception:
            (out/"full-panel-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
            print("FULL PANEL FAILURE "+json.dumps(backend.trace[-4:],default=str),flush=True)
            raise
        assert not result.simulated
        labels={c.occurrence:c.occurrence_name for c in result.created_components if c.bodies}
        labels.update({c.occurrence:c.name for c in result.created_occurrences})
        assert len(labels)==8 and set(labels.values())==set(expected),labels
        def check():
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            observed={labels[o["occurrence"]]:o for o in mass["occurrences"] if o["bodies"]}
            assert set(observed)==set(expected)
            for name,o in observed.items():
                reference=expected[name]
                (body,)=o["bodies"]
                assert body["closed"]
                assert math.isclose(body["volume_mm3"],reference["body"]["volume_mm3"],abs_tol=.05)
                for key,vector in (("origin",reference["station"]),("x",[1,0,0]),("y",[0,1,0]),("z",[0,0,1])):
                    assert all(math.isclose(a,b,abs_tol=1e-7,rel_tol=0) for a,b in
                               zip(o["frame"][key],vector,strict=True)),(name,key,o["frame"],vector)
            for a,b in (("data","data_upper"),("arrow_down","arrow_down_lower"),("arrow_right","arrow_right_lower")):
                assert observed[a]["component"]==observed[b]["component"],(a,b)
            assert len({o["component"] for o in observed.values()})==5
            return mass
        before=check()
        saved=out/"full-panel.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        after=check()
        report=query(backend,"inspect.interference",{"budget_s":120})
        (out/"full-panel-report.json").write_text(json.dumps({"result":asdict(result),
            "before":before,"after":after,"interference":report},indent=2)+"\n")
        print("FULL PANEL INVENTORY "+json.dumps({"placements":8,"definitions":5,
            "checked":report["checked"],"interferences":report["interferences"],
            "unchecked":report["unchecked"]},default=str),flush=True)
        assert not report["unchecked"] and not report["budget_exceeded"]
        # Report any connector/housing contact from the retained envelopes;
        # do not change the original purchased-part geometry to force fit.
        query(backend,"file.export_step",{"path":str((out/"full-panel.step").resolve())})
        batch.snapshot(out/"full-panel.png",{"target":[0,0,7.25],"yaw":-.4,"pitch":.65,"distance":460,"fov":0})
        print("FULL PANEL DEFAULT PLACEMENT QUALIFIED",flush=True)
