"""Temporary native assembly verification against independent source oracle."""
import json
import math
from pathlib import Path
from dataclasses import asdict

from .snapshot_batch import SnapshotBatch, query, reset_document


def close(a,b,tol=1e-7):
    return math.isclose(a,b,abs_tol=tol,rel_tol=0)


def expected_placements(oracle):
    result={}
    for item in oracle["imports"]:
        mat=item["matrix"]
        label=item["label"]
        occurrence=next(o for o in oracle["mass"]["occurrences"]
                        if o["name"].split(":")[0]==label)
        result[label]={"origin":[row[3] for row in mat],
                       **{axis:[row[i] for row in mat] for i,axis in enumerate(("x","y","z"))},
                       "volume":occurrence["bodies"][0]["volume_mm3"]}
    for tube in oracle["tubes"]:
        result[tube["label"]]={"origin":tube["center"],"x":[1,0,0],"y":[0,1,0],"z":[0,0,1],
                               "volume":tube["volume"]}
    return result


def native_classify(pair):
    def kind(side):
        part=pair.get(side+"_part") or {}
        text=(str(pair.get(side))+" "+str(part)).lower()
        if "hub75tubeclamp" in text: return "clamp"
        if "hub75frametube" in text: return "tube"
        if "coupler" in text or "edgetube" in text or "cornertube" in text: return "coupler"
        return "unknown"
    return "+".join(sorted((kind("a"),kind("b"))))


def verify(root, records, sources, classifier):
    out=root/"frame-fit-oracle"
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        for family,oracle in records.items():
            source=sources/f"{family}_free_probe.py"
            reset_document(engine,backend)
            model=engine.load_file_model(source)
            (out/f"{family}-native-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
            try:
                result=engine.execute(model)
            except Exception:
                trace=list(backend.trace)
                (out/f"{family}-native-failure-trace.json").write_text(json.dumps(trace,indent=2)+"\n")
                print("FRAME FAILED LAST RPC "+json.dumps(trace[-8:]),flush=True)
                raise
            assert not result.simulated
            bodies=engine.measure()
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            (out/f"{family}-native-mass.json").write_text(json.dumps(mass,indent=2)+"\n")
            expected={k:v for k,v in expected_placements(oracle).items()
                      if not k.startswith("Coupler-Right-")}
            labels={c.occurrence:c.occurrence_name for c in result.created_components if c.bodies}
            labels.update({c.occurrence:c.name for c in result.created_occurrences})
            assert len(labels)==15 and all(labels.values()),labels
            observed={labels[o["occurrence"]]:o for o in mass["occurrences"] if o["bodies"]}
            (out/f"{family}-partial-result.json").write_text(json.dumps(asdict(result),indent=2)+"\n")
            print("FRAME PARTIAL INVENTORY "+json.dumps({"family":family,"labels":list(observed),
                "components":{k:v["component"] for k,v in observed.items()},
                "body_count":len(bodies)}),flush=True)
            assert len(observed)==15 and set(observed)==set(expected),(list(observed),list(expected))
            for label,wanted in expected.items():
                actual=observed[label]
                assert len(actual["bodies"])==1 and actual["bodies"][0]["closed"],actual
                assert close(actual["bodies"][0]["volume_mm3"],wanted["volume"],.05),(label,actual,wanted)
                for key in ("origin","x","y","z"):
                    assert all(close(a,b) for a,b in zip(actual["frame"][key],wanted[key],strict=True)),(label,key,actual["frame"],wanted)
            for prefixes,count in ((["Clamp-"],8),(["Tube-"],2),(["Coupler-Edge-"],2),
                                   (["Coupler-Left-"],2)):
                items=[o for k,o in observed.items() if any(k.startswith(p) for p in prefixes)]
                assert len(items)==count and len({o["component"] for o in items})==1,(prefixes,items)
            assert len({o["component"] for o in observed.values()})==5
            report=query(backend,"inspect.interference",{"budget_s":120})
            summary=[{"a":p["a"],"b":p["b"],"kind":native_classify(p),"volume_mm3":p["volume_mm3"]}
                     for p in report["interferences"]]
            (out/f"{family}-native-interference.json").write_text(json.dumps(report,indent=2)+"\n")
            print("FRAME PARTIAL FIT "+json.dumps({"family":family,"placements":len(observed),
                "definitions":len({o["component"] for o in observed.values()}),
                "checked":report["checked"],"summary":summary,"unchecked":report["unchecked"]}),flush=True)
            assert not report["unchecked"] and not report["budget_exceeded"]
            assert len(summary)==8 and all(p["kind"]=="clamp+tube" and close(p["volume_mm3"],57.22517029727,.05) for p in summary),summary
            engine.save(out/f"{family}-partial-free.sc")
            query(backend,"file.export_step",{"path":str((out/f"{family}-native-free.step").resolve())})
            batch.snapshot(out/f"{family}-native-free.png",
                {"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":520,"fov":0})
