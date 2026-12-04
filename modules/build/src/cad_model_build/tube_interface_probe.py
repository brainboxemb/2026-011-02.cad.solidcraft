"""Temporary independent source replay of two HUB75 clamp interfaces."""
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
import struct
from pathlib import Path

from .runtime import run
from .snapshot_batch import SnapshotBatch, query, reset_document

ROOT = Path("/workspace/models/components")
REF = ROOT.parent / "subassemblies/hub75_display_frame_2panel/reference"
SOURCES = {
    "receiver": ("hub75-screen-2panel-couplers-clamp(3).json",
                 "11d33d7c67e54bb993df1cb6c1005bf351d4a7c3"),
    "rail": ("hub75-screen-2panel-couplers-clamp.json",
             "2c2d566ff80d00b798f63758b751fc98117999f1"),
}
FAMILIES = {"edge": (85, 148, 156, 8),
            "corner-left": (90, 150, 159, 4),
            "corner-right": (94, 152, 162, 4)}
EXPECTED_BASE = {
    ("edge", False): 11788.368618, ("edge", True): 11659.32703259724,
    ("corner-left", False): 12743.414494, ("corner-left", True): 12668.653364026233,
    ("corner-right", False): 12743.414494, ("corner-right", True): 12668.65336402624,
}
VALUES = dict(mid_size=80, mid_wall=4, mid_base=3, mid_guide=6)


def load(name, owner, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / owner / "forge" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def root_sketch(model, backend, f, component):
    """Select only the source loops belonging to this physical component.

    Late assembly sketches are on the root, unlike the base component sketches.
    XY profiles at separate clamp stations are partitioned by original x
    coordinate, never by a guessed local cutter. XZ late Edge profiles keep
    all their curves, except source #230's two named original mark loops.
    """
    s = model.features[f["sketch"]]["sketch"]
    plane = model.features[f["sketch"]]["plane"]
    kind = plane["base"]["name"]
    offset = model.number(plane["distance"])
    datum, row = model.name("mid_datum"), model.name("panel_h")
    shift = model.shift_x() if hasattr(model, "shift_x") else 0
    origin = [0, offset+datum, 0] if kind == "XZ" else [0, 0, offset-row]
    y_dir = [0, 0, 1] if kind == "XZ" else [0, 1, 0]
    identity = query(backend, "sketch.create", {
        "name": f"Late source {f['id']}", "plane": {
            "origin": origin, "x_dir": [1, 0, 0], "y_dir": y_dir,
        }, "frame": "component",
    })["sketch"]

    def raw(index):
        p = s["points"][index]
        return [model.number(p.get("exprs", {}).get(k, p["pos"][i]))
                for i, k in enumerate(("x", "y"))]

    def transform(p):
        return [p[0]+shift, -p[1]-row if kind == "XZ" else p[1]+datum]

    def owned(x):
        return abs(x) < 70 if component == 85 else (x < -100 if component == 90 else x > 100)

    selected = {name for loop in f["profiles"].get("loops", []) for name in loop}
    for c in s["curves"]:
        if c.get("construction") or selected and c["id"] not in selected:
            continue
        a, b = raw(c["a"]), raw(c["b"])
        if kind == "XY" and not owned((a[0]+b[0])/2):
            continue
        if c["type"] == "line":
            query(backend, "sketch.line", {"points": [transform(a), transform(b)]})
        elif c["type"] == "arc":
            center = raw(c["c"])
            t = math.atan2(a[1]-center[1], a[0]-center[0])
            u = math.atan2(b[1]-center[1], b[0]-center[0])
            radius = math.dist(a, center)
            assert math.isclose(radius, math.dist(b, center), abs_tol=1e-7)
            sweep = (u-t) % (2*math.pi)
            assert 0 < sweep < math.pi, (f["id"], c["id"], sweep)
            mid = [center[0]+radius*math.cos(t+sweep/2),
                   center[1]+radius*math.sin(t+sweep/2)]
            if c.get("reversed"):
                a, b = b, a
            query(backend, "sketch.arc.three_point", {
                "start": transform(a), "through": transform(mid),
                "end": transform(b), "connect": True,
            })
        else:
            raise ValueError(c["type"])
    profiles = query(backend, "sketch.finish", {})["profiles"]
    expected = {189:2, 191:2, 195:2, 213:1, 216:1, 227:1, 229:3, 230:2,
                235:2 if component == 85 else 1,
                237:2 if component == 85 else 1}
    assert profiles == expected[f["id"]], (f["id"], profiles)
    return identity, kind


def late_operation(model, backend, feature_id, component):
    f = model.features[feature_id]
    assert not f["suppressed"], feature_id
    if f["type"] == "extrude":
        identity, kind = root_sketch(model, backend, f, component)
        direction = f["extent"]["direction"]
        if kind == "XZ":
            direction = {"positive": "negative", "negative": "positive"}[direction]
        query(backend, "solid.extrude", {
            "sketch": identity, "distance": model.number(f["extent"]["distance"]),
            "direction": direction, "operation": f["operation"], "targets": ["Retained"],
        })
    elif f["type"] == "cylinder":
        query(backend, "solid.cylinder", {
            "base": model.world(f["base"]), "axis": f["axis"],
            "diameter": 2*model.number(f["radius"]), "height": model.number(f["height"]),
            "operation": "cut", "targets": ["Retained"],
        })
    elif f["type"] == "chamfer":
        query(backend, "solid.chamfer", {
            "body": "Retained", "edges": [model.world(p) for p in f["edges"]],
            "distance": model.number(f["distance"]), "distance2": model.number(f["distance2"]),
        })
    else:
        raise ValueError(f["type"])


def generate(out, *, fit_override=None):
    out.mkdir(parents=True, exist_ok=True)
    edge = load("edge_source", "hub75_frame_coupler_edge_plain", "reference-replay.py")
    corner = load("corner_source", "hub75_frame_coupler_corner_plain", "reference-replay.py")
    pattern = load("pattern_source", "hub75_frame_coupler_edge_plain", "reference-pattern-replay.py")
    edge.PROFILES[147] = 33
    corner.PROFILES.update({149:29, 151:29})
    reports = {}
    with SnapshotBatch(out) as batch:
        engine, backend = batch.session("reference")
        for interface, (filename, expected_blob) in SOURCES.items():
            if fit_override is not None and interface != "receiver":
                continue
            values = dict(VALUES)
            if fit_override is not None:
                values["dove_fit"] = fit_override
            raw = (REF / filename).read_bytes()
            blob = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
            assert blob == expected_blob
            source = json.loads(raw)
            for family, (component, mark_cut, hole_feature, hole_count) in FAMILIES.items():
                for patterned in (False, True):
                    label = f"{family}-{interface}-{'patterned' if patterned else 'plain'}"
                    reset_document(engine, backend)
                    if component == 85:
                        model = edge.NumericSource(source, values)
                        operations = edge.PLAIN_OPERATIONS
                        late = [189,191,195,198,227,229] if interface == "rail" else [189,195,227,229]
                        if patterned:
                            late.append(230)
                    else:
                        model = corner.NumericSource(source, values, component)
                        operations = corner.OPERATIONS[component]
                        late = [213,214,216,217 if component == 90 else 218] if interface == "rail" else [213,214]
                    if interface == "receiver":
                        late.extend([235,237])
                    for operation in operations:
                        model.execute(backend, operation)
                    if patterned:
                        model.execute(backend, mark_cut)
                        pattern.cut_holes(model, backend, hole_feature, hole_count)
                    (body,) = engine.measure()
                    assert body.closed and math.isclose(
                        body.volume_mm3, EXPECTED_BASE[(family, patterned)], abs_tol=.05, rel_tol=0
                    ), (label, body)
                    stages = [{"feature": "base", "body": asdict(body)}]
                    for operation in late:
                        print(f"Tube oracle {label} feature {operation}", flush=True)
                        late_operation(model, backend, operation, component)
                        (body,) = engine.measure()
                        assert body.closed, (label, operation)
                        stages.append({"feature": operation, "body": asdict(body)})
                    step = out / f"{label}.step"
                    query(backend, "file.export_step", {"path": str(step.resolve()), "bodies": [body.name]})
                    data = step.read_bytes()
                    record = {"source_blob": blob, "features": late, "body": asdict(body),
                              "stages": stages, "step_sha256": hashlib.sha256(data).hexdigest(),
                              "step_git_blob": hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()}
                    reports[label] = record
                    (out/"report.json").write_text(json.dumps(reports, indent=2)+"\n")
                    print(f"Tube oracle complete {label}: {json.dumps(record)}", flush=True)


def compare_candidates(root, plan):
    from .reference_verification import verify_saved_reference
    oracle = root / "tube-interface-oracle"
    reports = json.loads((oracle/"report.json").read_text())
    models = {row["id"]: row for row in plan["models"]}
    for label, record in reports.items():
        family, interface, pattern = label.rsplit("-", 2)
        model_id = (f"hub75-frame-coupler-{family}-tube"
                    + ("-receiver" if interface == "receiver" else "")
                    + ("-patterned" if pattern == "patterned" else ""))
        model_id += "-native-probe"
        if model_id not in models:
            continue
        row = models[model_id]
        reference = oracle / f"{label}.step"
        evidence = oracle / f"{label}-candidate-comparison.json"
        with SnapshotBatch(root) as batch:
            verify_saved_reference(
                saved=root / row["native"]["sc"],
                source=reference.with_name("unused.py"), batch=batch,
                contract={"file": reference.name, "git_blob": record["step_git_blob"],
                          "tolerance_mm": .05, "volume_tolerance_mm3": .05,
                          "spacing_mm": .25}, evidence=evidence,
            )
        data = json.loads(evidence.read_text())
        print(f"Tube candidate {label}: {data['comparison']['deviation']['max_mm']} mm", flush=True)


def verify_receiver_fit_edits(root, plan):
    """Check edits on reopened native documents against independent source rebuilds."""
    from .parameter_verification import verify_saved_parameters
    oracle = root / "tube-interface-oracle"
    refs = {fit: json.loads((oracle / f"fit-{fit}" / "report.json").read_text())
            for fit in (0.1, 0.3)}
    refs[0.2] = json.loads((oracle / "report.json").read_text())
    for row in plan["models"]:
        model_id = row["id"]
        if "-tube-receiver" not in model_id or not model_id.endswith("-native-probe"):
            continue
        family = model_id.removeprefix("hub75-frame-coupler-").split("-tube-receiver")[0]
        pattern = "patterned" if "-patterned-" in model_id else "plain"
        label = f"{family}-receiver-{pattern}"
        source = Path("/workspace") / row["source"]
        contract = json.loads(source.with_suffix(".expected.json").read_text())
        contract["edits"] = [
            {"name": "dovetail_fit_mm", "value": fit,
             "bodies": [{k: v for k, v in refs[fit][label]["body"].items() if k != "name"}]}
            for fit in (0.1, 0.3, 0.2)
        ]
        with SnapshotBatch(root) as batch:
            verify_saved_parameters(
                saved=root / row["native"]["sc"], batch=batch, contract=contract,
                evidence=oracle / f"{label}-fit-edit.json")
        print(f"Receiver fit edits passed: {label} (0.1 -> 0.3 -> 0.2 mm)", flush=True)


def mesh_stats(path):
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError(f"Truncated binary STL: {path}")
    count = struct.unpack_from("<I", data, 80)[0]
    if not count or len(data) != 84 + 50*count:
        raise ValueError(f"Invalid binary STL length/count: {path}")
    vertices = {}
    parent = []
    edge_count = Counter()
    edge_sign = Counter()
    facets = Counter()
    exact_vertices = set()
    degenerate = 0
    area = 0.
    volume = 0.
    lo = [math.inf]*3
    hi = [-math.inf]*3

    def vertex_id(p):
        key = tuple(round(v, 5) for v in p)
        if key not in vertices:
            vertices[key] = len(parent)
            parent.append(len(parent))
        return vertices[key]

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for rec in struct.iter_unpack("<12fH", memoryview(data)[84:]):
        if not all(math.isfinite(v) for v in rec[:12]):
            raise ValueError("Nonfinite STL coordinate or normal")
        a, b, c = rec[3:6], rec[6:9], rec[9:12]
        for p in (a, b, c):
            exact_vertices.add(p)
            for i, v in enumerate(p):
                lo[i] = min(lo[i], v)
                hi[i] = max(hi[i], v)
        u = tuple(y-x for x,y in zip(a,b))
        v = tuple(y-x for x,y in zip(a,c))
        cross = (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        da = math.sqrt(sum(x*x for x in cross))/2
        area += da
        volume += sum(x*y for x,y in zip(a,cross))/6
        ids = tuple(vertex_id(p) for p in (a,b,c))
        if da <= 1e-12 or len(set(ids)) != 3:
            degenerate += 1
            continue
        facets[tuple(sorted(ids))] += 1
        for i,j in zip(ids, ids[1:]+ids[:1]):
            edge = (min(i,j),max(i,j))
            edge_count[edge] += 1
            edge_sign[edge] += 1 if i < j else -1
            parent[root(j)] = root(i)
    return {
        "bytes": len(data), "triangles": count, "sha256": hashlib.sha256(data).hexdigest(),
        "exact_vertices": len(exact_vertices), "welded_vertices_rounded_5dp": len(vertices),
        "degenerate_triangles": degenerate, "duplicate_triangles": sum(n-1 for n in facets.values()),
        "boundary_edges": sum(n==1 for n in edge_count.values()),
        "nonmanifold_edges": sum(n>2 for n in edge_count.values()),
        "inconsistent_winding_edges": sum(edge_count[e]==2 and s!=0 for e,s in edge_sign.items()),
        "vertex_connected_components": len({root(i) for i in range(len(parent))}),
        "minimum": lo, "maximum": hi, "area_mm2": area, "signed_volume_mm3": volume,
    }



def audit_tube_meshes(root, plan):
    """Audit the actual configured STL, not a separately tuned approximation."""
    out = root / "tube-interface-oracle"
    records = []
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("verify")
        for row in plan["models"]:
            if not row["id"].endswith("-native-probe"):
                continue
            assert row["artifact_options"]["stl"]["chord_mm"] == .04
            path = root / row["native"]["stl"]
            stats = mesh_stats(path)
            reset_document(engine, backend)
            query(backend, "doc.open", {"path": str((root / row["native"]["sc"]).resolve())})
            (cad,) = engine.measure()
            assert cad.closed
            # Re-export at identical settings to retain native tessellation warnings;
            # inspect the original generated artifact for all quality metrics.
            check_path = out / "mesh-warning-probe.stl"
            response = query(backend, "file.export", {
                "path": str(check_path.resolve()), "format": "stl", "chord": .04,
            })
            check_path.unlink()
            imported = query(backend, "file.insert_mesh", {
                "path": str(path.resolve()), "name": "TubeAuditMesh",
                "units": "mm", "origin": False,
            })
            (name,) = imported["bodies"]
            comparison = query(backend, "inspect.compare", {
                "a": cad.name, "b": name, "tolerance": .05, "spacing": .25,
                "max_points": 2000000, "measure_regions": False,
            })
            volume_error = 100*(stats["signed_volume_mm3"]-cad.volume_mm3)/cad.volume_mm3
            bbox_error = max(abs(a-b) for a,b in zip(
                stats["minimum"]+stats["maximum"], list(cad.minimum)+list(cad.maximum),
                strict=True,
            ))
            defects = sum(stats[key] for key in (
                "degenerate_triangles", "duplicate_triangles", "boundary_edges",
                "nonmanifold_edges", "inconsistent_winding_edges",
            ))
            # Volume and bound thresholds are diagnostic mesh acceptance,
            # not a change to the independent CAD/STEP tolerance.
            passed = (not defects and stats["vertex_connected_components"] == 1
                      and stats["signed_volume_mm3"] > 0
                      and abs(volume_error) <= .1 and bbox_error <= .05
                      and not response.get("skipped", [])
                      and comparison["deviation"]["max_mm"] <= .05)
            record = {"model": row["id"], "passed": passed, "mesh": stats,
                      "cad": asdict(cad), "volume_error_percent": volume_error,
                      "bbox_max_error_mm": bbox_error, "native_export": response,
                      "surface_comparison": comparison}
            records.append(record)
            (out / "tube-mesh-audit.json").write_text(json.dumps(records, indent=2)+"\n")
            print("TUBE MESH " + json.dumps({
                "model": row["id"], "passed": passed, "bytes": stats["bytes"],
                "triangles": stats["triangles"], "defects": defects,
                "components": stats["vertex_connected_components"],
                "max_surface_mm": comparison["deviation"]["max_mm"],
                "volume_error_percent": volume_error, "bbox_max_error_mm": bbox_error,
                "warnings": len(response.get("warnings", [])),
            }), flush=True)
    assert len(records) == 12, len(records)
    return all(row["passed"] for row in records)


def diagnose_size_edits(root, plan):
    """Reopen Medium independently for each size; do not approve changed fit.

    Existing #411 stock-radius domain and fixed Medium tube datums are
    separately unresolved. Successful recomputation is not physical fit.
    """
    out = root / "tube-interface-oracle"
    records = []
    presets = {"small": (60, 2, 2, 4), "large": (100, 6, 4, 10)}
    keys = ("size_mm", "wall_mm", "base_depth_mm", "guide_depth_mm")
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("verify")
        for row in plan["models"]:
            if not row["id"].endswith("-native-probe"):
                continue
            for size, values in presets.items():
                record = {"model": row["id"], "size": size,
                          "changes": dict(zip(keys, values, strict=True)),
                          "fit_qualified": False}
                try:
                    reset_document(engine, backend)
                    query(backend, "doc.open", {"path": str((root / row["native"]["sc"]).resolve())})
                    changed = query(backend, "parameters.change", {"changes": record["changes"]})
                    record["native_change"] = changed
                    table = query(backend, "parameters.list", {"filter": "user"})
                    observed = {p["name"]: p for p in table["parameters"]}
                    record["parameters_match"] = all(
                        not observed[k].get("error") and math.isclose(observed[k]["value"], v,
                                                                      abs_tol=1e-8, rel_tol=0)
                        for k, v in record["changes"].items()
                    )
                    bodies = engine.measure()
                    record["bodies"] = [asdict(b) for b in bodies]
                    record["recomputed_closed_body"] = (
                        not changed["errors"] and
                        (changed["recomputed"] > 0 or changed.get("restored", 0) > 0)
                        and record["parameters_match"] and len(bodies) == 1 and bodies[0].closed
                        and bodies[0].volume_mm3 > 0
                    )
                    if bodies and "-edge-" in row["id"]:
                        record["edge_x_overhang_mm"] = max(
                            0., -values[0]/2-bodies[0].minimum[0],
                            bodies[0].maximum[0]-values[0]/2,
                        )
                except Exception as exc:
                    record["recomputed_closed_body"] = False
                    record["error"] = str(exc)
                records.append(record)
                (out / "tube-size-diagnostic.json").write_text(json.dumps(records, indent=2)+"\n")
                print("TUBE SIZE " + json.dumps(record), flush=True)
    assert len(records) == 24, len(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    generate(args.plan.parent / "tube-interface-oracle")
    run(args.plan)
    plan = json.loads(args.plan.read_text())
    compare_candidates(args.plan.parent, plan)
    for fit in (0.1, 0.3):
        generate(args.plan.parent / "tube-interface-oracle" / f"fit-{fit}", fit_override=fit)
    verify_receiver_fit_edits(args.plan.parent, plan)
    mesh_ok = audit_tube_meshes(args.plan.parent, plan)
    diagnose_size_edits(args.plan.parent, plan)
    assert mesh_ok, "Tube STL mesh acceptance failed; see report"

if __name__ == "__main__":
    main()
