"""S96 qualification of component-local sketch names without backend changes."""
from dataclasses import asdict
import json
from forge import ForgeError
from .snapshot_batch import SnapshotBatch, query, reset_document
from .frame_native_verify import close
from .mirror_owner_trace import observe_mirror_owners


def verify(root,sources):
    out=root/"frame-fit-oracle"
    for duplicate in (False,True):
        label="duplicate" if duplicate else "control"
        with SnapshotBatch(root) as batch:
            engine,backend=batch.session("build")
            reset_document(engine,backend)
            model=engine.load_file_model(sources/f"name_scope_{label}.py")
            (out/f"name-scope-{label}-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
            try:
                result=engine.execute(model)
            except ForgeError as exc:
                trace=list(backend.trace)
                (out/f"name-scope-{label}-trace.json").write_text(json.dumps(trace,indent=2,default=str))
                raise
            assert not result.simulated
            def check():
                bodies=sorted(engine.measure(),key=lambda b:b.minimum)
                assert len(bodies)==3 and all(b.closed for b in bodies)
                for b,x,w,h,d in zip(bodies,(-40,0,40),(10,10,12),(8,8,6),(3,3,4),strict=True):
                    assert close(b.volume_mm3,w*h*d,.0001)
                    assert all(close(v,e) for v,e in zip(b.minimum,(x-w/2,-h/2,0),strict=True))
                    assert all(close(v,e) for v,e in zip(b.maximum,(x+w/2,h/2,d),strict=True))
                mass=query(backend,"assembly.mass_properties",{"every_placement":True})
                rows=[o for o in mass["occurrences"] if o["bodies"]]
                counts={}
                for o in rows:
                    counts[o["component"]]=counts.get(o["component"],0)+1
                assert sorted(counts.values())==[1,2],counts
                return {"bodies":[asdict(b) for b in bodies],"mass":mass}
            before=check()
            saved=out/f"name-scope-{label}.sc"
            engine.save(saved)
            reset_document(engine,backend)
            query(backend,"doc.open",{"path":str(saved.resolve())})
            after=check()
            (out/f"name-scope-{label}.json").write_text(json.dumps({
                "status":"measured","before":before,"after":after},indent=2)+"\n")
            def identities(state):
                return sorted((o["occurrence"],o["component"],o["name"],json.dumps(o.get("path")))
                              for o in state["mass"]["occurrences"] if o["bodies"])
            assert identities(before)==identities(after),(identities(before),identities(after))
            # Both checks independently pin geometry and linked definition counts;
            # compare only stable pose fields, not sampled aggregate mass JSON.
            for state in (before,after):
                rows=sorted((o for o in state["mass"]["occurrences"] if o["bodies"]),key=lambda o:o["frame"]["origin"][0])
                for o,x in zip(rows,(-40,0,40),strict=True):
                    for key,wanted in (("origin",[x,0,0]),("x",[1,0,0]),("y",[0,1,0]),("z",[0,0,1])):
                        assert all(close(v,w) for v,w in zip(o["frame"][key],wanted,strict=True)),o
            (out/f"name-scope-{label}.json").write_text(json.dumps({
                "status":"passed","before":before,"after":after},indent=2)+"\n")
            print("LOCAL SKETCH NAME QUALIFIED "+label,flush=True)


def verify_explicit_body_scope(root,sources):
    """Separate #473 diagnostic; never mistake an expected rejection for qualification."""
    out=root/"frame-fit-oracle"
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        model=engine.load_file_model(sources/"name_scope_body_duplicate.py")
        (out/"body-name-scope-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
        try:
            result=engine.execute(model)
        except ForgeError as exc:
            trace=list(backend.trace)
            (out/"body-name-scope-trace.json").write_text(json.dumps(trace,indent=2,default=str)+"\n")
            if "Native body did not preserve requested name" not in str(exc):
                raise
            requests=[row["request"] for row in trace if "request" in row]
            req=next(r for r in reversed(requests) if r.get("params",{}).get("arguments",{}).get("command")=="solid.extrude")
            assert req["params"]["arguments"]["params"]["body_name"]=="LocalBody"
            response=next(row["response"] for row in trace if row.get("response",{}).get("id")==req["id"])
            payload=json.loads(next(item["text"] for item in response["result"]["content"] if item["type"]=="text"))
            assert len(payload["created_bodies"])==1 and payload["created_bodies"]!=["LocalBody"],payload
            assert "LocalBody" in payload["bodies"],payload
            print("LOCAL BODY NAME BLOCKED #473 "+json.dumps({"request":req,"response":payload}),flush=True)
            return False
        assert not result.simulated
        def check():
            bodies=sorted(engine.measure(),key=lambda b:b.minimum)
            assert len(bodies)==3 and all(b.closed for b in bodies)
            for b,x,w,h,d in zip(bodies,(-40,0,40),(10,10,12),(8,8,6),(3,3,4),strict=True):
                assert close(b.volume_mm3,w*h*d,.0001)
                assert all(close(v,e) for v,e in zip(b.minimum,(x-w/2,-h/2,0),strict=True))
                assert all(close(v,e) for v,e in zip(b.maximum,(x+w/2,h/2,d),strict=True))
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            rows=[o for o in mass["occurrences"] if o["bodies"]]
            counts={}
            for o in rows:
                counts[o["component"]]=counts.get(o["component"],0)+1
            assert sorted(counts.values())==[1,2],counts
            return sorted(json.dumps({k:o.get(k) for k in ("occurrence","component","name","path","frame")},sort_keys=True) for o in rows)
        before=check()
        saved=out/"body-name-scope.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        assert check()==before
        print("LOCAL BODY NAME QUALIFIED #473",flush=True)
        return True


def verify_nested_mirror_owner(root, sources):
    """Check actual membership separately from Forge's declared result."""
    out=root/"frame-fit-oracle"
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        reset_document(engine,backend)
        model=engine.load_file_model(sources/"nested_mirror_owner_probe.py")
        (out/"nested-mirror-ir.json").write_text(json.dumps(model.to_dict(),indent=2)+"\n")
        start=len(backend.trace)
        try:
            with observe_mirror_owners(backend, out/"nested-mirror-ownership-stages.json"):
                result=engine.execute(model)
            assert not result.simulated
        finally:
            (out/"nested-mirror-trace.json").write_text(json.dumps(list(backend.trace[start:]),indent=2,default=str)+"\n")
        first=next(c for c in result.created_components if c.name=="First")
        second=next(c for c in result.created_components if c.name=="Second")
        group=next(c for c in result.created_components if c.name=="Mechanical")
        linked=next(c for c in result.created_occurrences if c.component==second.component)
        def check():
            tree=query(backend,"component.list",{})
            mass=query(backend,"assembly.mass_properties",{"every_placement":True})
            by_id={x["id"]:x for x in tree["components"]}
            rows=[o for o in mass["occurrences"] if o["bodies"]]
            bodies=sorted(engine.measure(),key=lambda b:b.minimum)
            expected=((-40,240),(40,288),(80,288))
            ok=(set(by_id[first.component]["bodies"])==set(first.bodies)
                and set(by_id[second.component]["bodies"])==set(second.bodies)
                and not by_id[group.component]["bodies"]
                and len(rows)==len(bodies)==3
                and {o["occurrence"] for o in rows}=={first.occurrence,second.occurrence,linked.occurrence}
                and all(b.closed and close(b.volume_mm3,v,.0001)
                        and close((b.minimum[0]+b.maximum[0])/2,x)
                        for b,(x,v) in zip(bodies,expected)))
            evidence={"ok":ok,"components":tree,"mass":mass,"bodies":[asdict(b) for b in bodies]}
            print("NESTED MIRROR OWNER "+json.dumps({"ok":ok,"group":by_id[group.component]["bodies"],
                "second":by_id[second.component]["bodies"],"expected":second.bodies,
                "body_count":len(bodies)}),flush=True)
            return evidence
        before=check()
        saved=out/"nested-mirror-owner.sc"
        engine.save(saved)
        reset_document(engine,backend)
        query(backend,"doc.open",{"path":str(saved.resolve())})
        after=check()
        (out/"nested-mirror-owner.json").write_text(json.dumps({"before":before,"after":after},indent=2)+"\n")
        return before["ok"] and after["ok"]
