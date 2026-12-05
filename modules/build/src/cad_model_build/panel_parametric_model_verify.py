"""Standalone full-panel parameter parity against independent source replay."""
from dataclasses import asdict
import importlib.util
import json
from .snapshot_batch import SnapshotBatch, query, reset_document
from .parameter_verification import _parameter_table, verify_table
from .panel_pair_verify import expected_world, near


def load_source(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(root, source, default_details):
    out = root / "panel-detail-oracle" / "parametric-model"
    out.mkdir(parents=True, exist_ok=True)
    housing_source = load_source(source.with_name("reference-replay.py"), "panel_housing_oracle")
    details_source = load_source(source, "panel_station_oracle")
    housings = housing_source.generate(out / "housing")
    identity = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
    records = {}
    for state, overrides in housing_source.STATES.items():
        details = default_details if state == "default" else details_source.generate(out / state, overrides)
        records[state] = expected_world({
            **details, "housing": {"station": [0,0,0], "body": housings[state]["body"]},
        }, [identity])
        assert len(records[state]) == 8

    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("build")
        reset_document(engine, backend)
        try:
            result = engine.execute(engine.load_file_model(source.with_name("model.py")))
        except Exception:
            (out / "failure-trace.json").write_text(json.dumps(backend.trace, indent=2, default=str))
            print("FULL PANEL ROOT FAILURE " + json.dumps(backend.trace[-5:], default=str), flush=True)
            raise
        assert not result.simulated

        def check(state, stage):
            values = housings[state]["parameters"]
            verify_table(_parameter_table(backend),
                         {k+"_mm": {"value":v, "unit":"mm"} for k,v in values.items()}, [])
            bodies = [asdict(body) for body in engine.measure()]
            mass = query(backend, "assembly.mass_properties", {"every_placement": True})
            tree = query(backend, "component.list", {})
            rows = [o for o in mass["occurrences"] if o["bodies"]]
            assert len(bodies) == len(rows) == 8
            counts = {}
            for row in rows:
                assert len(row["bodies"]) == 1 and row["bodies"][0]["closed"]
                counts[row["component"]] = counts.get(row["component"],0)+1
            assert sorted(counts.values()) == [1,1,2,2,2], counts
            remaining = bodies.copy()
            for e in records[state]:
                matches = [b for b in remaining if b["closed"]
                           and near(b["volume_mm3"], e["volume_mm3"], .05)
                           and all(near(x,y,.0001) for key in ("minimum","maximum")
                                   for x,y in zip(b[key],e[key],strict=True))]
                assert len(matches) == 1, (e, matches, remaining)
                remaining.remove(matches[0])
            assert not remaining
            interference = query(backend, "inspect.interference", {"budget_s":120})
            assert not interference["unchecked"] and not interference["budget_exceeded"]
            assert not interference["interferences"], interference
            (out / f"{stage}.json").write_text(json.dumps({
                "state": state, "expected": records[state], "bodies": bodies,
                "mass": mass, "components": tree, "interference": interference,
            },indent=2)+"\n")
            print("FULL PANEL ROOT QUALIFIED " + json.dumps({
                "state":state, "stage":stage, "inputs":len(values),
                "placements":len(rows), "definitions":len(counts)}),flush=True)
            return sorted((o["component"],o["occurrence"],json.dumps(o.get("path"))) for o in rows)

        before = check("default","before")
        saved = out / "panel.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        assert check("default","reopened") == before
        previous = housings["default"]["parameters"]
        counter_failures = []
        # The preceding atomic matrix is preserved at cfb9612d. Independently
        # verify each edit and its restoration without batching two inputs.
        for step, state in enumerate(("depth","restored","rail","restored","bore","restored"), 1):
            stage = f"{step}-{state}"
            values = housings[state]["parameters"]
            changes = {k+"_mm":v for k,v in values.items() if v != previous[k]}
            assert len(changes) == 1, changes
            name, value = next(iter(changes.items()))
            response = query(backend,"parameters.change",{"name":name,"expression":value})
            (out / f"{stage}-change.json").write_text(json.dumps(response, indent=2)+"\n")
            print("FULL PANEL ROOT CHANGE " + json.dumps({"state":state, "response":response}), flush=True)
            assert not response["errors"], response
            # Observe the actual saved geometry and placement even when the native
            # recomputation counter is unexpectedly zero. The counter remains a
            # separate strict gate; don't hide a stale native document.
            try:
                assert check(state,stage) == before
            except Exception:
                (out / f"{stage}-failure.json").write_text(json.dumps({
                    "parameters": _parameter_table(backend),
                    "bodies": [asdict(body) for body in engine.measure()],
                    "mass": query(backend,"assembly.mass_properties",{"every_placement":True}),
                    "expected": records[state],
                },indent=2)+"\n")
                engine.save(out / f"{stage}-failed.sc")
                raise
            if not (response["recomputed"]>0 or response.get("restored",0)>0):
                counter_failures.append({"state": stage, "response": response})
            edited = out / f"{stage}.sc"
            engine.save(edited)
            reset_document(engine,backend)
            query(backend,"doc.open",{"path":str(edited.resolve())})
            assert check(state,f"{stage}-reopened") == before
            previous = values
        engine.save(out / "restored.sc")
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str((out/"restored.sc").resolve())})
        assert check("restored","restored-reopened") == before
        (out / "counter-failures.json").write_text(json.dumps(counter_failures, indent=2)+"\n")
        print("FULL PANEL ROOT COUNTER FAILURES " + json.dumps(counter_failures), flush=True)
        assert not counter_failures, counter_failures
