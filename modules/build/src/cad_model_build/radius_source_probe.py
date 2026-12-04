"""Temporary independent radius-design oracle. Never merge this probe."""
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
MARGIN = 0.25
ROWS = {"small": (60, 2, 2, 4), "large": (100, 6, 4, 10)}
VALUES = {
    ("center-plain", "small"): 6803.942698422333,
    ("center", "small"): 6720.503010737904,
    ("edge", "small"): 4262.864504388136,
    ("corner-left", "small"): 5672.531923970387,
    ("corner-right", "small"): 5672.531923970386,
    ("corner-left", "large"): 27483.103410844236,
    ("corner-right", "large"): 27483.103410844233,
}
KEYS = ("mid_size", "mid_wall", "mid_base", "mid_guide")


def load(name, owner):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / owner / "forge/reference-replay.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def center_reference_pattern(model, backend):
    """Use original retained points, excluding profiles moved out of the part.

    The original tapered hole is an independent radial revolve cut; the
    candidate uses a composed cylinder/cone feature pattern instead.
    """
    n = model.name
    half = n("mid_size") / 2
    y = -n("mid_base")

    def point(spec, index):
        p = spec["points"][index]
        x, z = [model.number(p.get("exprs", {}).get(k, p["pos"][i]))
                for i, k in enumerate(("x", "y"))]
        return [x, -z - n("mid_row")]

    def sketch(name, origin, y_dir):
        return query(backend, "sketch.create", {
            "name": name, "plane": {"origin": origin, "x_dir": [1, 0, 0],
                                    "y_dir": y_dir}, "frame": "component",
        })["sketch"]

    marks = model.features[145]["sketch"]
    edges = [(point(marks, c["a"]), point(marks, c["b"]))
             for c in marks["curves"] if not c.get("construction")]
    active = [(a, b) for a, b in edges
              if max(map(abs, a + b)) < half]
    assert active
    identity = sketch("Retained active marks", [0, y, 0], [0, 0, 1])
    for a, b in active:
        query(backend, "sketch.line", {"points": [a, b]})
    profiles = query(backend, "sketch.finish", {})["profiles"]
    assert profiles > 0
    query(backend, "solid.extrude", {
        "sketch": identity, "distance": min(n("ref_mark_depth"), n("mid_base") - .2),
        "direction": "negative", "operation": "cut", "targets": ["Retained"],
    })

    holes = model.features[153]["sketch"]
    centers = [point(holes, c["c"]) for c in holes["curves"]
               if c["type"] == "circle" and not c.get("construction")]
    r, tip = n("ref_d") / 2, n("ref_tip_d") / 2
    straight, depth = n("ref_straight_h"), n("ref_cut_depth")
    centers = [(x, z) for x, z in centers if max(abs(x), abs(z)) + r < half]
    assert len(centers) == 8
    for i, (x, z) in enumerate(centers):
        identity = sketch(f"Retained reference hole {i}", [0, 0, z], [0, 1, 0])
        loop = [[x, y], [x+r, y], [x+r, y+straight],
                [x+tip, y+depth], [x, y+depth]]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            query(backend, "sketch.line", {"points": [a, b]})
        assert query(backend, "sketch.finish", {})["profiles"] == 1
        query(backend, "solid.revolve", {
            "sketch": identity, "axis": {"origin": [x, 0, z], "dir": [0, 1, 0]},
            "angle": 360, "operation": "cut", "targets": ["Retained"],
        })


def generate(root):
    root.mkdir(parents=True, exist_ok=True)
    raw = SOURCE.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    assert blob == BLOB
    source = json.loads(raw)
    edge = load("edge_source", "hub75_frame_coupler_edge_plain")
    corner = load("corner_source", "hub75_frame_coupler_corner_plain")
    corner.PROFILES.update({65:1, 67:4, 69:2, 71:1, 73:1, 75:1, 77:1, 79:1, 80:1})

    class CenterSource(corner.NumericSource):
        def __init__(self, source, values):
            super().__init__(source, values, 63)
            # Center source feature expressions use mid_row, not panel_h.
            # The inherited replay uses panel_h only for z normalization here.
            assert not any("panel_h" in json.dumps(f) for f in self.features.values()
                           if f.get("component") == 63)
            self.values["panel_h"] = self.name("mid_row")

        def shift_x(self):
            return 0

    reports = {}
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("reference")
        for (family, size_label), legacy_volume in VALUES.items():
            label = f"{family}-{size_label}"
            record = {}
            for corrected in (False, True):
                reset_document(engine, backend)
                values = dict(zip(KEYS, ROWS[size_label], strict=True))
                if family.startswith("center"):
                    model = CenterSource(source, values)
                    operations = (66, 68, 70, 72, 74, 76, 78, 81)
                    radius = "mid_inner_r"
                    # Apply only the mathematically corrected retained expression.
                    expr = "min(mid_ri,mid_size/2-max(mid_x,mid_z)-mid_outer_r-0.25 mm)"
                elif family == "edge":
                    model = edge.NumericSource(source, values)
                    operations = edge.PLAIN_OPERATIONS
                    radius = "edge_cr"
                    expr = ("min(mid_ri,min(mid_size/2-mid_x,"
                            "mid_size/2-max(abs(edge_outer_z),abs(edge_inner_z)))"
                            "-edge_or-0.25 mm)")
                else:
                    component = 90 if family == "corner-left" else 94
                    model = corner.NumericSource(source, values, component)
                    operations = corner.OPERATIONS[component]
                    radius = "corner_cr"
                    expr = ("min(mid_ri,min(min(mid_size/2-mid_x,corner_out+corner_outer_x),"
                            "min(corner_out+edge_outer_z,mid_size/2-edge_inner_z))"
                            "-corner_or-0.25 mm)")
                if corrected:
                    model.expressions[radius] = expr
                for feature_id in operations:
                    model.execute(backend, feature_id)
                if family == "center":
                    center_reference_pattern(model, backend)
                (body,) = engine.measure()
                assert body.closed
                if not corrected:
                    assert isclose(body.volume_mm3, legacy_volume, abs_tol=.05, rel_tol=0), (
                        label, body.volume_mm3, legacy_volume)
                state = "corrected" if corrected else "legacy"
                path = root / f"{label}-{state}.step"
                query(backend, "file.export_step", {"path": str(path.resolve()), "bodies": [body.name]})
                assert path.stat().st_size
                record[state] = {"body": asdict(body), "radius_mm": model.name(radius),
                                 "file": path.name}
                print(f"Radius source {label} {state}: {json.dumps(record[state])}", flush=True)
                if corrected:
                    other = root / record["legacy"]["file"]
                    query(backend, "file.insert_step", {
                        "path": str(other.resolve()), "name": "LegacyReference", "link": False,
                    })
                    (legacy,) = [b for b in engine.measure() if b.name != body.name]
                    comparison = query(backend, "inspect.compare", {
                        "a": body.name, "b": legacy.name, "tolerance": .05,
                        "spacing": .25, "measure_regions": False,
                    })
                    record["comparison"] = comparison
                    print(f"Radius source delta {label}: " + json.dumps({
                        "volume_mm3": body.volume_mm3 - legacy.volume_mm3,
                        "deviation_mm": comparison["deviation"]["max_mm"],
                        "identical": comparison["identical"],
                        "area_beyond_mm2": comparison["deviation"]["a_to_b"]["area_beyond_mm2"],
                    }), flush=True)
            reports[label] = record
            (root / "reference-evidence.json").write_text(json.dumps(reports, indent=2)+"\n")
    return reports


def compare_candidates(root, plan):
    """Compare every changed saved row directly to the independent corrected STEP."""
    from .reference_verification import verify_saved_reference

    oracle = root / "radius-source-oracle"
    ids = {
        "center": "hub75-frame-coupler-center",
        "center-plain": "hub75-frame-coupler-center-plain",
        "edge": "hub75-frame-coupler-edge-plain",
        "corner-left": "hub75-frame-coupler-corner-left-plain",
        "corner-right": "hub75-frame-coupler-corner-right-plain",
    }
    models = {row["id"]: row for row in plan["models"]}
    with SnapshotBatch(root) as batch:
        for family, size_label in VALUES:
            label = f"{family}-{size_label}"
            row = models[ids[family]]
            engine, backend = batch.session("verify")
            reset_document(engine, backend)
            query(backend, "doc.open", {"path": str((root / row["native"]["sc"]).resolve())})
            changes = dict(zip(("size_mm", "wall_mm", "base_depth_mm", "guide_depth_mm"),
                               ROWS[size_label], strict=True))
            result = query(backend, "parameters.change", {"changes": changes})
            assert not result["errors"], result
            edited = oracle / f"{label}-candidate.sc"
            engine.save(edited)
            reference = oracle / f"{label}-corrected.step"
            data = reference.read_bytes()
            blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
            evidence = oracle / f"{label}-candidate-comparison.json"
            verify_saved_reference(
                saved=edited, source=reference.with_name("unused.py"), batch=batch,
                contract={"file": reference.name, "git_blob": blob,
                          "tolerance_mm": .05, "volume_tolerance_mm3": .05,
                          "spacing_mm": .25},
                evidence=evidence,
            )
            report = json.loads(evidence.read_text())
            print(f"Corrected candidate {label}: " + json.dumps({
                "volume_mm3": report["candidate"]["volume_mm3"],
                "reference_volume_mm3": report["reference"]["volume_mm3"],
                "max_mm": report["comparison"]["deviation"]["max_mm"],
                "identical": report["comparison"]["identical"],
                "reference_git_blob": blob,
            }), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    actual = _solidcraft_version()
    assert actual == plan["solidcraft"]["version"] == os.environ["EXPECTED_SOLIDCRAFT_VERSION"]
    generate(args.plan.parent / "radius-source-oracle")
    run(args.plan)
    compare_candidates(args.plan.parent, plan)


if __name__ == "__main__":
    main()
