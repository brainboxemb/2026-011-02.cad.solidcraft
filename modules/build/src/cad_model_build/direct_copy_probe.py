"""Direct SolidCraft occurrence-copy ownership controls; temporary #431 only.

No Forge model lowering. Repeat the recorded native commands with observed IDs.
"""
import argparse
import json
from pathlib import Path
from .snapshot_batch import SnapshotBatch, query, reset_document
from .runtime import run


def case(engine, backend, out, *, mirror, remove, collision, active='parent', explicit_parent=False, legacy_order=False, flat=False, by_component=False, first_before=False, second_before=False):
    reset_document(engine, backend)
    calls = []

    def rpc(command, **params):
        result = query(backend, command, params)
        calls.append({"command": command, "params": params, "result": result})
        return result

    def component(name, parent, **params):
        return rpc("component.create", name=name, parent=parent,
                   activate=True, **params)

    def extrusion(sketch_name, corner, height, body_name):
        sketch = rpc("sketch.create", name=sketch_name, plane="XY")["sketch"]
        rpc("sketch.rectangle.center", center=[0, 0], corner=corner)
        rpc("sketch.finish")
        result = rpc("solid.extrude", sketch=sketch, direction="positive",
                     operation="new", distance=height, body_name=body_name)
        (body,) = result["created_bodies"]
        return body

    def move(occurrence, x):
        rpc("occurrence.move", occurrence=occurrence, capture=True,
            move_grounded=True, to_matrix=[[1,0,0,x],[0,1,0,0],[0,0,1,0],[0,0,0,1]])

    root = component("Display", 0, grounded=False)
    parent = component("Mechanical", root["component"], grounded=False) if not flat else root
    first = component("First", parent["component"])
    first_body = extrusion("Profile", [5,4], 3, "Corner")
    rpc("component.activate", component=parent["component"])
    if first_before:
        move(first["occurrence"], -40)
    second = component("Second", parent["component"])
    seed = extrusion("Profile (2)", [6,3], 4,
                     "Corner" if collision else "SecondSeed")
    names = {seed}
    if mirror:
        if collision:
            renamed = "__forge_mirror_1_Corner"
            rpc("body.rename", body=seed, name=renamed)
            seed = renamed
        result = rpc("solid.mirror", bodies=[seed], plane="YZ", combine=False,
                     body_name="Corner" if collision else "SecondMirror")
        (mirrored,) = result["created_bodies"]
        names = {seed, mirrored}
        if remove:
            rpc("solid.remove", bodies=[seed])
            names = {mirrored}
    rpc("component.activate", component=parent["component"])
    if second_before:
        move(second["occurrence"], 40)

    def membership():
        tree = rpc("component.list")
        return {str(c["id"]): c["bodies"] for c in tree["components"]}

    def owners_ok(owners):
        return (set(owners[str(first["component"])]) == {first_body}
                and set(owners[str(second["component"])]) == names
                and not owners[str(parent["component"])])

    if active == "child":
        rpc("component.activate", component=second["component"])
    elif active == "root":
        rpc("component.activate", component=0)
    before = membership()
    assert owners_ok(before), before
    copy_params = ({"component": second["component"]} if by_component
                   else {"occurrence": second["occurrence"]})
    if explicit_parent:
        copy_params["parent"] = parent["component"]
    linked = rpc("occurrence.copy", **copy_params)
    immediate = membership()
    rpc("component.activate", component=parent["component"])
    if not first_before:
        move(first["occurrence"], -40)
    if not second_before:
        move(second["occurrence"], 40)
    move(linked["occurrence"], 80)
    rpc("component.activate", component=root["component"])
    rpc("component.activate", component=0)

    def check():
        owners = membership()
        mass = rpc("assembly.mass_properties", every_placement=True)
        rows = [o for o in mass["occurrences"] if o["bodies"]]
        expected = {first["occurrence"]: (-40, 1, 240),
                    second["occurrence"]: (40, len(names), 288),
                    linked["occurrence"]: (80, len(names), 288)}
        ok = owners_ok(owners) and len(rows) == 3
        for row in rows:
            want = expected.get(row["occurrence"])
            if want is None:
                ok = False
                continue
            x, count, volume = want
            ok = (ok and abs(row["frame"]["origin"][0]-x)<1e-6
                  and len(row["bodies"])==count
                  and all(b["closed"] and abs(b["volume_mm3"]-volume)<1e-5
                          for b in row["bodies"]))
        ok = ok and {o["occurrence"] for o in rows} == set(expected)
        return {"ok": ok, "owners": owners, "mass": mass}

    final = check()
    engine.save(out.with_suffix(".sc"))
    reset_document(engine, backend)
    rpc("doc.open", path=str(out.with_suffix(".sc").resolve()))
    reopened = check()
    report = {"mirror": mirror, "remove": remove, "collision": collision,
              "active_context": active, "explicit_parent": explicit_parent,
              "first_before": first_before, "second_before": second_before, "flat": flat, "by_component": by_component,
              "parent": parent["component"], "child": second["component"],
              "expected_child_bodies": sorted(names), "copy": linked,
              "before": before, "immediate": immediate,
              "immediate_ok": owners_ok(immediate), "final": final,
              "reopened": reopened, "calls": calls}
    report["ok"] = (linked["component"] == second["component"]
                    and report["immediate_ok"] and final["ok"] and reopened["ok"])
    out.with_suffix(".json").write_text(json.dumps(report, indent=2)+"\n")
    print("DIRECT COPY CONTROL "+json.dumps({
        "mirror": mirror, "remove": remove, "collision": collision,
        "active_context": active, "explicit_parent": explicit_parent,
              "first_before": first_before, "second_before": second_before, "flat": flat, "by_component": by_component,
        "child": second["component"], "parent": parent["component"],
        "before": before, "after_copy": immediate,
        "immediate_ok": report["immediate_ok"],
        "final_ok": final["ok"], "reopened_ok": reopened["ok"],
        "ok": report["ok"]}), flush=True)
    return report["ok"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    run(args.plan)
    out = args.plan.parent / "frame-fit-oracle"
    out.mkdir(exist_ok=True)
    results = {}
    with SnapshotBatch(args.plan.parent) as batch:
        engine, backend = batch.session("build")
        for label, first_before, second_before in (
            ("neither-placed", False, False),
            ("unrelated-placed", True, False),
            ("source-placed", False, True),
            ("both-placed", True, True),
        ):
            try:
                results[label] = case(engine, backend, out/label,
                    mirror=True, remove=True, collision=False,
                    active="root", first_before=first_before,
                    second_before=second_before)
            except Exception as exc:
                results[label] = False
                print("DIRECT COPY ERROR "+json.dumps(
                    {"case": label, "error": str(exc), "type": type(exc).__name__}),
                    flush=True)
    print("DIRECT COPY MATRIX "+json.dumps(results), flush=True)
    assert all(results.values()), "Native occurrence-copy ownership gate failed"


if __name__ == "__main__":
    main()
