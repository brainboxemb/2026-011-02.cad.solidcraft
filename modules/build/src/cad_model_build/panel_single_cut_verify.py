"""Retest the two exact historical single-cut candidates on the accepted pin."""
import json
from forge import ForgeError
from .snapshot_batch import SnapshotBatch, reset_document, query
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference


def verify(root,out,source,contract,reference):
    for label,issue,expected in (
        ("detached",440,None),
        ("attached",349,"Composite references are deferred."),
    ):
        saved=out/f"single-cut-{label}.sc"
        with SnapshotBatch(root) as batch:
            engine,backend=batch.session("build")
            reset_document(engine,backend)
            try:
                model=engine.load_file_model(source.with_name(f"single_cut_{label}_probe.py"))
                result=engine.execute(model)
            except ForgeError as exc:
                trace=list(backend.trace)
                (out/f"single-cut-{label}-trace.json").write_text(json.dumps(trace,indent=2,default=str)+"\n")
                if expected is None or str(exc)!=expected:
                    raise
                report={"status":"blocked","issue":issue,"error":str(exc),"code":exc.code}
                (out/f"single-cut-{label}.json").write_text(json.dumps(report,indent=2)+"\n")
                print("PANEL SINGLE CUT BLOCKED "+json.dumps({"label":label,"issue":issue,"error":str(exc)}),flush=True)
                continue
            assert not result.simulated
            trace=list(backend.trace)
            (out/f"single-cut-{label}-trace.json").write_text(json.dumps(trace,indent=2,default=str)+"\n")
            if label=="detached":
                requests=[row["request"] for row in trace if "request" in row]
                # All finite extrusions on this original detached candidate:
                # one four-bay cut and two side trims. No detached tool bodies.
                cuts=[r for r in requests if r.get("params",{}).get("arguments",{}).get("command")=="solid.extrude"]
                assert len(cuts)==3,cuts
                bay=cuts[0]
                params=bay["params"]["arguments"]["params"]
                assert params["operation"]=="cut" and len(params["targets"])==1,params
                response=next(row["response"] for row in trace if row.get("response",{}).get("id")==bay["id"])
                payload=json.loads(next(item["text"] for item in response["result"]["content"] if item["type"]=="text"))
                assert not payload["created_bodies"] and not payload["removed_bodies"],payload
                assert payload["changed_bodies"]==params["targets"],payload
                bodies=engine.measure()
                assert len(bodies)==1 and bodies[0].closed,bodies
                (out/"single-cut-detached-native.json").write_text(json.dumps({"request":bay,"response":payload},indent=2)+"\n")
            engine.save(saved)
        with SnapshotBatch(root) as batch:
            verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,
                contract=reference,evidence=out/f"single-cut-{label}-comparison.json")
            verify_saved_parameters(saved=saved,batch=batch,contract=contract,
                evidence=out/f"single-cut-{label}-edits.json")
        print("PANEL SINGLE CUT QUALIFIED "+label,flush=True)
