"""Native integrated fit diagnostic, partial control and complete attempt."""
from dataclasses import asdict
from collections import Counter
from time import perf_counter
import importlib.util
import json
from pathlib import Path
from forge import ForgeError
from .snapshot_batch import SnapshotBatch, query, reset_document
from .frame_native_verify import close, expected_placements, native_classify, verify_presentation
from .panel_pair_verify import HOUSING, expected_world, source_poses


def verify(root,records,sources,*,full=False,patterned=True):
    base_mode="full" if full else "partial"
    mode=base_mode if patterned else f"{base_mode}-plain"
    tag=("DISPLAY FULL" if patterned else "DISPLAY FULL PLAIN") if full else (
        "DISPLAY PARTIAL" if patterned else "DISPLAY PLAIN")
    mechanical_count=17 if full else 15
    total_count=mechanical_count+16
    definition_count=11 if full else 10
    out=root/"frame-fit-oracle"
    source=Path("/workspace/models/components/hub75_panel/detailed/forge/detail-reference-replay.py")
    spec=importlib.util.spec_from_file_location("integrated_detail_oracle",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    detail_records=module.generate(out/"panel-details")
    panel_expected=expected_world({**detail_records,"housing":HOUSING},source_poses(source))
    assert len(panel_expected)==16
    for family,oracle in records.items():
        with SnapshotBatch(root) as batch:
            engine,backend=batch.session("build")
            entry=sources/f"{family}_display_{base_mode}_probe.py"
            if not patterned:
                # Apply the same subassembly option to both diagnostic scopes.
                # Generated source is evidence only, not a catalog variant.
                text=entry.read_text()
                declaration=("class Hub75DisplayFull(DisplayPartialGeometry):" if full
                             else "class Hub75DisplayPartial(DisplayPartialGeometry):")
                assert text.count(declaration)==1
                entry=out/f"{family}-{mode}-probe.py"
                entry.write_text(text.replace(declaration,
                    declaration+"\n    _reference_pattern=False"))
            reset_document(engine,backend)
            model=engine.load_file_model(entry)
            (out/f"{family}-display-{mode}-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
            trace_start=len(backend.trace)
            started=perf_counter()
            try:
                result=engine.execute(model)
            except ForgeError as exc:
                trace=list(backend.trace)
                (out/f"{family}-display-{mode}-failure-trace.json").write_text(json.dumps(trace,indent=2,default=str))
                print(tag+" FAILURE "+json.dumps(trace[-5:],default=str),flush=True)
                # Record only the precise pre-existing #436 rejection as an
                # unresolved negative diagnostic. All other failures are fatal.
                if not full or exc.code!="BACKEND_INVALID_RESPONSE" or "Operation did not consume only its tool and update its target" not in str(exc):
                    raise
                requests=[row["request"] for row in trace if "request" in row]
                request=next(r for r in reversed(requests)
                             if r.get("params",{}).get("arguments",{}).get("command")=="solid.remove")
                response=next(row["response"] for row in trace
                              if row.get("response",{}).get("id")==request["id"])
                payload=json.loads(next(item["text"] for item in response["result"]["content"] if item["type"]=="text"))
                target=request["params"]["arguments"]["params"]["bodies"]
                assert len(target)==1 and payload["removed_bodies"]==target
                assert len(payload["changed_bodies"])==1 and not payload["created_bodies"]
                survivor=payload["changed_bodies"][0]
                assert survivor not in target and survivor in payload["bodies"]
                assert "Corner Right" in target[0] and "Corner Right" in survivor
                # A failed Forge session is intentionally poisoned. Retain the
                # observed native response only; close it before the next case.
                (out/f"{family}-display-{mode}-blocked.json").write_text(json.dumps({
                    "status":"blocked","issue":436,"error":str(exc),"remove_request":request,
                    "remove_response":payload},indent=2)+"\n")
                print(tag+" BLOCKED "+json.dumps({"family":family,"issue":436,"patterned":patterned,
                    "removed":target,"changed":payload["changed_bodies"]}),flush=True)
                continue
            elapsed=perf_counter()-started
            assert not result.simulated
            commands=Counter(row["request"]["params"]["arguments"]["command"]
                for row in backend.trace[trace_start:] if "request" in row
                and "command" in row["request"].get("params",{}).get("arguments",{}))
            performance={"family":family,"patterned":patterned,"execute_seconds":elapsed,
                         "commands":dict(sorted(commands.items())),"total":sum(commands.values())}
            (out/f"{family}-display-{mode}-performance.json").write_text(json.dumps(performance,indent=2)+"\n")
            print("DISPLAY EXECUTE PERFORMANCE "+json.dumps(performance),flush=True)
            mechanical={k:v for k,v in expected_placements(oracle).items()
                        if full or not k.startswith("Coupler-Right-")}
            labels={c.occurrence:c.occurrence_name for c in result.created_components
                    if c.bodies and c.occurrence_name in mechanical}
            labels.update({c.occurrence:c.name for c in result.created_occurrences if c.name in mechanical})
            assert len(labels)==mechanical_count and set(labels.values())==set(mechanical),labels

            def check(stage):
                bodies=[asdict(b) for b in engine.measure()]
                mass=query(backend,"assembly.mass_properties",{"every_placement":True})
                components=query(backend,"component.list",{"compact":True})
                (out/f"{family}-display-{mode}-{stage}.json").write_text(json.dumps({
                    "result":asdict(result),"mass":mass,"components":components,
                    "bodies":bodies,"mechanical_expected":mechanical,"panel_expected":panel_expected
                },indent=2)+"\n")
                rows=[o for o in mass["occurrences"] if o["bodies"]]
                mechanical_rows=[o for o in rows if o["occurrence"] in labels]
                panel_rows=[o for o in rows if o["occurrence"] not in labels]
                observed={labels[o["occurrence"]]:o for o in mechanical_rows}
                print(tag+" INVENTORY "+json.dumps({"family":family,"stage":stage,
                    "bodies":len(bodies),"placements":len(rows),"mechanical":len(mechanical_rows),
                    "panel":len(panel_rows),"definitions":len({o["component"] for o in rows})}),flush=True)
                assert len(bodies)==len(rows)==total_count and all(b["closed"] for b in bodies)
                assert len(mechanical_rows)==len(observed)==mechanical_count and set(observed)==set(mechanical)
                presentation=verify_presentation(backend, observed)
                (out/f"{family}-display-{mode}-{stage}-presentation.json").write_text(json.dumps(presentation,indent=2)+"\n")
                print(tag+" PRESENTATION "+json.dumps({"family":family,"stage":stage,"checked":len(presentation)}),flush=True)
                assert len(panel_rows)==16
                # Independently identify the two housing and eight mark placements
                # by retained source volumes, not by authored material assignments.
                panel_presentation=[]
                for occurrence in panel_rows:
                    (body,)=occurrence["bodies"]
                    volume=body["volume_mm3"]
                    if close(volume,HOUSING["body"]["volume_mm3"],.05):
                        material,density,color="HUB75 housing",1.20,"#B8B8B8"
                    elif any(close(volume,detail_records[key]["body"]["volume_mm3"],.05)
                             for key in ("arrow_down","arrow_right")):
                        material,density,color="Witte opdruk",1.20,"#FFFFFF"
                    else:
                        continue
                    assert body["material"]==material and close(body["density_g_cm3"],density),(material,body)
                    assert close(body["mass_kg"],volume*density/1e6,1e-9),(material,body)
                    look=query(backend,"appearance.list",{"body":body["name"]})
                    assert look["body"]["appearance"]["color"].upper()==color,(material,look)
                    panel_presentation.append({"name":body["name"],"material":material,"color":color,"mass_kg":body["mass_kg"]})
                assert sum(p["material"]=="HUB75 housing" for p in panel_presentation)==2
                assert sum(p["material"]=="Witte opdruk" for p in panel_presentation)==8
                (out/f"{family}-display-{mode}-{stage}-panel-presentation.json").write_text(json.dumps(panel_presentation,indent=2)+"\n")
                print(tag+" PANEL PRESENTATION "+json.dumps({"family":family,"stage":stage,"checked":len(panel_presentation)}),flush=True)
                assert len({o["component"] for o in rows})==definition_count
                for label,o in observed.items():
                    expected=mechanical[label]
                    (body,)=o["bodies"]
                    assert body["closed"] and close(body["volume_mm3"],expected["volume"],.05),(label,body,expected)
                    for key in ("origin","x","y","z"):
                        assert all(close(x,y) for x,y in zip(o["frame"][key],expected[key],strict=True)),(label,key,o["frame"],expected)
                for prefix,count in (("Clamp-",8),("Tube-",2),("Coupler-Edge-",2),("Coupler-Left-",2),*( (("Coupler-Right-",2),) if full else () )):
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
                assert len(remaining)==mechanical_count
                return sorted(json.dumps({k:o.get(k) for k in ("occurrence","component","name","path","frame")},
                                         sort_keys=True) for o in rows)

            def fit(stage):
                report=query(backend,"inspect.interference",{"budget_s":120})
                (out/f"{family}-display-{mode}-{stage}-interference.json").write_text(json.dumps(report,indent=2)+"\n")
                summary=[{"a":p["a"],"b":p["b"],"kind":native_classify(p),"volume_mm3":p["volume_mm3"]}
                         for p in report["interferences"]]
                print(tag+" FIT "+json.dumps({"family":family,"stage":stage,"checked":report["checked"],
                    "summary":summary,"unchecked":report["unchecked"]}),flush=True)
                assert not report["unchecked"] and not report["budget_exceeded"]
                assert len(summary)==8 and all(p["kind"]=="clamp+tube" and close(p["volume_mm3"],57.22517029727,.05) for p in summary),summary
                pairs={tuple(sorted((p["a"],p["b"]))):p["volume_mm3"] for p in summary}
                assert len(pairs)==8
                return pairs
            identities=check("before")
            before=fit("before")
            saved=out/f"{family}-display-{mode}.sc"
            engine.save(saved)
            reset_document(engine,backend)
            query(backend,"doc.open",{"path":str(saved.resolve())})
            assert check("reopened")==identities
            after=fit("reopened")
            assert set(before)==set(after) and all(close(before[k],after[k],.05) for k in before)
            query(backend,"file.export_step",{"path":str((out/f"{family}-display-{mode}.step").resolve())})
            batch.snapshot(out/f"{family}-display-{mode}.png",
                {"target":[0,-6,160],"yaw":2.88,"pitch":.16,"distance":520,"fov":0})
            print(f"{tag} QUALIFIED {family} {total_count} placements / {definition_count} body definitions",flush=True)
