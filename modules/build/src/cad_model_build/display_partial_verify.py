"""Temporary 31-body integrated native fit check, excluding two right Corners."""
from dataclasses import asdict
import importlib.util
import json
from pathlib import Path
from .snapshot_batch import SnapshotBatch, query, reset_document
from .frame_native_verify import close, expected_placements, native_classify
from .panel_pair_verify import HOUSING, expected_world, source_poses


def verify(root,records,sources):
    out=root/"frame-fit-oracle"
    source=Path("/workspace/models/components/hub75_panel/forge/detail-reference-replay.py")
    spec=importlib.util.spec_from_file_location("integrated_detail_oracle",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    detail_records=module.generate(out/"panel-details")
    panel_expected=expected_world({**detail_records,"housing":HOUSING},source_poses(source))
    assert len(panel_expected)==16
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        for family,oracle in records.items():
            entry=sources/f"{family}_display_partial_probe.py"
            reset_document(engine,backend)
            model=engine.load_file_model(entry)
            (out/f"{family}-display-partial-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
            try:
                result=engine.execute(model)
            except Exception:
                (out/f"{family}-display-partial-failure-trace.json").write_text(json.dumps(backend.trace,indent=2,default=str))
                print("DISPLAY PARTIAL FAILURE "+json.dumps(backend.trace[-5:],default=str),flush=True)
                raise
            assert not result.simulated
            mechanical={k:v for k,v in expected_placements(oracle).items()
                        if not k.startswith("Coupler-Right-")}
            labels={c.occurrence:c.occurrence_name for c in result.created_components
                    if c.bodies and c.occurrence_name in mechanical}
            labels.update({c.occurrence:c.name for c in result.created_occurrences if c.name in mechanical})
            assert len(labels)==15 and set(labels.values())==set(mechanical),labels

            def check(stage):
                bodies=[asdict(b) for b in engine.measure()]
                mass=query(backend,"assembly.mass_properties",{"every_placement":True})
                components=query(backend,"component.list",{"compact":True})
                (out/f"{family}-display-partial-{stage}.json").write_text(json.dumps({
                    "result":asdict(result),"mass":mass,"components":components,
                    "bodies":bodies,"mechanical_expected":mechanical,"panel_expected":panel_expected
                },indent=2)+"\n")
                rows=[o for o in mass["occurrences"] if o["bodies"]]
                mechanical_rows=[o for o in rows if o["occurrence"] in labels]
                panel_rows=[o for o in rows if o["occurrence"] not in labels]
                observed={labels[o["occurrence"]]:o for o in mechanical_rows}
                print("DISPLAY PARTIAL INVENTORY "+json.dumps({"family":family,"stage":stage,
                    "bodies":len(bodies),"placements":len(rows),"mechanical":len(mechanical_rows),
                    "panel":len(panel_rows),"definitions":len({o["component"] for o in rows})}),flush=True)
                assert len(bodies)==len(rows)==31 and all(b["closed"] for b in bodies)
                assert len(mechanical_rows)==len(observed)==15 and set(observed)==set(mechanical)
                assert len(panel_rows)==16
                assert len({o["component"] for o in rows})==10
                for label,o in observed.items():
                    expected=mechanical[label]
                    (body,)=o["bodies"]
                    assert body["closed"] and close(body["volume_mm3"],expected["volume"],.05),(label,body,expected)
                    for key in ("origin","x","y","z"):
                        assert all(close(x,y) for x,y in zip(o["frame"][key],expected[key],strict=True)),(label,key,o["frame"],expected)
                for prefix,count in (("Clamp-",8),("Tube-",2),("Coupler-Edge-",2),("Coupler-Left-",2)):
                    group=[o for label,o in observed.items() if label.startswith(prefix)]
                    assert len(group)==count and len({o["component"] for o in group})==1,(prefix,group)
                counts={}
                for o in panel_rows:
                    assert len(o["bodies"])==1 and o["bodies"][0]["closed"]
                    counts[o["component"]]=counts.get(o["component"],0)+1
                assert sorted(counts.values())==[2,2,4,4,4],counts
                remaining=bodies.copy()
                for expected in panel_expected:
                    matches=[b for b in remaining if close(b["volume_mm3"],expected["volume_mm3"],.05)
                        and all(close(x,y,.0001) for key in ("minimum","maximum")
                            for x,y in zip(b[key],expected[key],strict=True))]
                    assert len(matches)==1,(expected,matches)
                    remaining.remove(matches[0])
                assert len(remaining)==15
                return sorted(json.dumps({k:o.get(k) for k in ("occurrence","component","name","path","frame")},
                                         sort_keys=True) for o in rows)

            def fit(stage):
                report=query(backend,"inspect.interference",{"budget_s":120})
                (out/f"{family}-display-partial-{stage}-interference.json").write_text(json.dumps(report,indent=2)+"\n")
                summary=[{"a":p["a"],"b":p["b"],"kind":native_classify(p),"volume_mm3":p["volume_mm3"]}
                         for p in report["interferences"]]
                print("DISPLAY PARTIAL FIT "+json.dumps({"family":family,"stage":stage,"checked":report["checked"],
                    "summary":summary,"unchecked":report["unchecked"]}),flush=True)
                assert not report["unchecked"] and not report["budget_exceeded"]
                assert len(summary)==8 and all(p["kind"]=="clamp+tube" and close(p["volume_mm3"],57.22517029727,.05) for p in summary),summary
                pairs={tuple(sorted((p["a"],p["b"]))):p["volume_mm3"] for p in summary}
                assert len(pairs)==8
                return pairs
            identities=check("before")
            before=fit("before")
            saved=out/f"{family}-display-partial.sc"
            engine.save(saved)
            reset_document(engine,backend)
            query(backend,"doc.open",{"path":str(saved.resolve())})
            assert check("reopened")==identities
            after=fit("reopened")
            assert set(before)==set(after) and all(close(before[k],after[k],.05) for k in before)
            query(backend,"file.export_step",{"path":str((out/f"{family}-display-partial.step").resolve())})
            batch.snapshot(out/f"{family}-display-partial.png",
                {"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":520,"fov":0})
            print("DISPLAY PARTIAL QUALIFIED "+family+" 31 placements / 10 body definitions; two right Corners absent",flush=True)
