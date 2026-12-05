"""Retest the two exact historical single-cut candidates on the accepted pin."""
import json
from forge import ForgeError
from .snapshot_batch import SnapshotBatch, reset_document
from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference


def verify(root,out,source,contract,reference):
    for label,issue,expected in (
        ("detached",440,"Expected exactly one new body."),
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
                if str(exc)!=expected:
                    raise
                report={"status":"blocked","issue":issue,"error":str(exc),"code":exc.code}
                if label=="detached":
                    requests=[row["request"] for row in trace if "request" in row]
                    request=next(r for r in reversed(requests)
                                 if r.get("params",{}).get("arguments",{}).get("command")=="solid.extrude")
                    response=next(row["response"] for row in trace if row.get("response",{}).get("id")==request["id"])
                    payload=json.loads(next(item["text"] for item in response["result"]["content"] if item["type"]=="text"))
                    assert request["params"]["arguments"]["params"]["operation"]=="new"
                    assert len(payload["created_bodies"])==4 and not payload["removed_bodies"] and not payload["changed_bodies"]
                    report.update(request=request,response=payload)
                (out/f"single-cut-{label}.json").write_text(json.dumps(report,indent=2)+"\n")
                print("PANEL SINGLE CUT BLOCKED "+json.dumps({"label":label,"issue":issue,"error":str(exc)}),flush=True)
                continue
            assert not result.simulated
            engine.save(saved)
        with SnapshotBatch(root) as batch:
            verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,
                contract=reference,evidence=out/f"single-cut-{label}-comparison.json")
            verify_saved_parameters(saved=saved,batch=batch,contract=contract,
                evidence=out/f"single-cut-{label}-edits.json")
        print("PANEL SINGLE CUT QUALIFIED "+label,flush=True)
