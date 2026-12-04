"""Temporary independent Edge/Corner reference-pattern oracle; never merge."""
import argparse
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from math import isclose

from .runtime import _solidcraft_version, run
from .snapshot_batch import SnapshotBatch, query, reset_document

ROOT = Path("/workspace/models/components")
SOURCE = ROOT / "hub75_frame_coupler/reference/hub75-screen-2panel-couplers.json"
BLOB = "a33efc1531e6e14116bd667f584ff9bb5659c0a7"
ROWS = {"small": (60, 2, 2, 4), "medium": (80, 4, 3, 6), "large": (100, 6, 4, 10)}
KEYS = ("mid_size", "mid_wall", "mid_base", "mid_guide")
FAMILIES = {"edge": (85, 148, 156, 4), "corner-left": (90, 150, 159, 2),
            "corner-right": (94, 152, 162, 2)}

def load(name, owner):
    spec = importlib.util.spec_from_file_location(name, ROOT / owner / "forge/reference-replay.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def cut_holes(model, backend, hole_feature, expected_count):
    n = model.name
    half = n("mid_size") / 2
    y = -n("mid_base")
    shift = model.shift_x() if hasattr(model, "shift_x") else 0
    spec = model.features[hole_feature]["sketch"]
    r, tip = n("ref_d") / 2, n("ref_tip_d") / 2
    straight, depth = n("ref_straight_h"), n("ref_cut_depth")
    centers = []
    for curve in spec["curves"]:
        if curve.get("construction"):
            continue
        assert curve["type"] == "circle"
        p = spec["points"][curve["c"]]
        x, z = [model.number(p.get("exprs", {}).get(k, p["pos"][i]))
                for i, k in enumerate(("x", "y"))]
        x, z = x + shift, -z - n("panel_h")
        if max(abs(x), abs(z)) + r < half:
            centers.append((x, z))
    assert len(centers) == expected_count, (centers, expected_count)
    assert 0 < straight < depth <= n("mid_base") - .7 + 1e-10
    for i, (x, z) in enumerate(centers):
        identity = query(backend, "sketch.create", {
            "name": f"Reference hole {i}", "plane": {
                "origin": [0, 0, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0],
            }, "frame": "component",
        })["sketch"]
        loop = [[x, y], [x+r, y], [x+r, y+straight],
                [x+tip, y+depth], [x, y+depth]]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            query(backend, "sketch.line", {"points": [a, b]})
        assert query(backend, "sketch.finish", {})["profiles"] == 1
        query(backend, "solid.revolve", {
            "sketch": identity, "axis": {"origin": [x, 0, z], "dir": [0, 1, 0]},
            "angle": 360, "operation": "cut", "targets": ["Retained"],
        })
    return centers

def generate(root):
    root.mkdir(parents=True, exist_ok=True)
    raw = SOURCE.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    assert blob == BLOB
    source = json.loads(raw)
    edge = load("edge_source", "hub75_frame_coupler_edge_plain")
    corner = load("corner_source", "hub75_frame_coupler_corner_plain")
    edge.PROFILES[147] = 33
    corner.PROFILES.update({149:29, 151:29})
    reports = {}
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("reference")
        for family, (component, mark_cut, hole_feature, per_station) in FAMILIES.items():
            for size_label, values in ROWS.items():
                changed = size_label == "small" or (family != "edge" and size_label == "large")
                for corrected in ((False, True) if changed else (False,)):
                    label = f"{family}-{size_label}-{'corrected' if corrected else 'legacy'}"
                    reset_document(engine, backend)
                    params = dict(zip(KEYS, values, strict=True))
                    if family == "edge":
                        model = edge.NumericSource(source, params)
                        operations = edge.PLAIN_OPERATIONS
                        if corrected:
                            model.expressions["edge_cr"] = (
                                "min(mid_ri,min(mid_size/2-mid_x,"
                                "mid_size/2-max(abs(edge_outer_z),abs(edge_inner_z)))"
                                "-edge_or-0.25 mm)")
                    else:
                        model = corner.NumericSource(source, params, component)
                        operations = corner.OPERATIONS[component]
                        if corrected:
                            model.expressions["corner_cr"] = (
                                "min(mid_ri,min(min(mid_size/2-mid_x,corner_out+corner_outer_x),"
                                "min(corner_out+edge_outer_z,mid_size/2-edge_inner_z))"
                                "-corner_or-0.25 mm)")
                    for feature in operations:
                        model.execute(backend, feature)
                    (plain,) = engine.measure()
                    assert plain.closed
                    # Keep every original fixed mark profile. The native cut
                    # clips them at the actual body, including partial end ticks.
                    model.execute(backend, mark_cut)
                    (marked,) = engine.measure()
                    assert marked.closed and marked.volume_mm3 < plain.volume_mm3
                    centers = cut_holes(model, backend, hole_feature,
                                        per_station * (values[0] // 20 - 2))
                    (patterned,) = engine.measure()
                    assert patterned.closed and patterned.volume_mm3 < marked.volume_mm3
                    step = root / f"{label}.step"
                    query(backend, "file.export_step", {"path": str(step.resolve()), "bodies": ["Retained"]})
                    data = step.read_bytes()
                    assert data
                    record = {"plain": asdict(plain), "marked": asdict(marked),
                              "patterned": asdict(patterned), "hole_centers": centers,
                              "mark_volume_removed_mm3": plain.volume_mm3 - marked.volume_mm3,
                              "hole_volume_removed_mm3": marked.volume_mm3 - patterned.volume_mm3,
                              "git_blob": hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest(),
                              "step_sha256": hashlib.sha256(data).hexdigest()}
                    reports[label] = record
                    print(f"Reference pattern {label}: {json.dumps(record)}", flush=True)
                    (root / "reference-evidence.json").write_text(json.dumps(reports, indent=2)+"\n")
    for row in ("small-legacy", "small-corrected", "medium-legacy", "large-legacy", "large-corrected"):
        left = reports[f"corner-left-{row}"]["patterned"]["volume_mm3"]
        right = reports[f"corner-right-{row}"]["patterned"]["volume_mm3"]
        assert isclose(left, right, abs_tol=.05, rel_tol=0), (row, left, right)

def compare_candidates(root, plan):
    from .reference_verification import verify_saved_reference
    oracle = root / "reference-pattern-oracle"
    models = {row["id"]: row for row in plan["models"]}
    with SnapshotBatch(root) as batch:
        for family in FAMILIES:
            row = models[f"hub75-frame-coupler-{family}-patterned"]
            for size_label, values in ROWS.items():
                label = f"{family}-{size_label}-legacy"
                engine, backend = batch.session("verify")
                reset_document(engine, backend)
                query(backend, "doc.open", {"path": str((root / row["native"]["sc"]).resolve())})
                changes = dict(zip(("size_mm", "wall_mm", "base_depth_mm", "guide_depth_mm"),
                                   values, strict=True))
                if size_label != "medium":
                    result = query(backend, "parameters.change", {"changes": changes})
                    assert not result["errors"], result
                edited = oracle / f"{label}-candidate.sc"
                engine.save(edited)
                reference = oracle / f"{label}.step"
                data = reference.read_bytes()
                blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
                evidence = oracle / f"{label}-candidate-comparison.json"
                verify_saved_reference(
                    saved=edited, source=reference.with_name("unused.py"), batch=batch,
                    contract={"file": reference.name, "git_blob": blob,
                              "tolerance_mm": .05, "volume_tolerance_mm3": .05,
                              "spacing_mm": .25}, evidence=evidence,
                )
                report = json.loads(evidence.read_text())
                print(f"Patterned candidate {label}: {report['comparison']['deviation']['max_mm']} mm", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    actual = _solidcraft_version()
    assert actual == plan["solidcraft"]["version"] == os.environ["EXPECTED_SOLIDCRAFT_VERSION"]
    generate(args.plan.parent / "reference-pattern-oracle")
    run(args.plan)
    compare_candidates(args.plan.parent, plan)
    # Transfer only the independently built and verified Medium source STEP.
    import base64
    for family in FAMILIES:
        data = (args.plan.parent / "reference-pattern-oracle" / f"{family}-medium-legacy.step").read_bytes()
        encoded = base64.b64encode(data).decode("ascii")
        blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        for start in range(0, len(encoded), 2048):
            print(f"Pattern STEP transfer {family} {start:08d}: {encoded[start:start+2048]}", flush=True)
        print(f"Pattern STEP transfer complete {family}: {len(data)} bytes; Git blob {blob}", flush=True)

if __name__ == "__main__":
    main()
