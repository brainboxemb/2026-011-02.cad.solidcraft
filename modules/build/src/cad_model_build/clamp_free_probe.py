"""Temporary source/candidate Free clamp verification. Never merge."""
import argparse
import base64
import hashlib
import math
import struct
from collections import Counter
from dataclasses import asdict
import importlib.util
import json
from pathlib import Path

from .parameter_verification import verify_saved_parameters
from .reference_verification import verify_saved_reference
from .runtime import run
from .snapshot_batch import SnapshotBatch, query, reset_document
from .reference_verification import verify_comparison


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



def audit_clamp_meshes(root, plan):
    """Audit the actual configured STL, not a separately tuned approximation."""
    out = root / "clamp-free-oracle"
    records = []
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("verify")
        for row in plan["models"]:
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
                "path": str(path.resolve()), "name": "ClampAuditMesh",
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
            (out / "clamp-mesh-audit.json").write_text(json.dumps(records, indent=2)+"\n")
            print("CLAMP MESH " + json.dumps({
                "model": row["id"], "passed": passed, "bytes": stats["bytes"],
                "triangles": stats["triangles"], "defects": defects,
                "components": stats["vertex_connected_components"],
                "max_surface_mm": comparison["deviation"]["max_mm"],
                "volume_error_percent": volume_error, "bbox_max_error_mm": bbox_error,
                "warnings": len(response.get("warnings", [])),
            }), flush=True)
    assert len(records) == 2, len(records)
    return all(row["passed"] for row in records)



def verify_edit_geometry(root, plan, reports, out):
    """Compare actual native saved-document edits to independent source STEP."""
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("verify")
        for row in plan["models"]:
            family = "male" if row["id"].endswith("-male") else "female"
            saved = root / row["native"]["sc"]
            for state, changes in (
                ("fit-03", {"clamp_interference_mm": .3}),
                ("fit-05", {"clamp_interference_mm": .5}),
                ("tube-11", {"tube_d_mm": 11}),
                ("restored", {"tube_d_mm": 10, "clamp_interference_mm": .4}),
            ):
                reset_document(engine, backend)
                query(backend, "doc.open", {"path": str(saved.resolve())})
                if state == "restored":
                    query(backend, "parameters.change", {"changes": {"tube_d_mm": 11, "clamp_interference_mm": .5}})
                if state == "restored":
                    changed = query(backend, "parameters.change", {"changes": changes})
                else:
                    changed = query(backend, "parameters.change", {"changes": changes})
                assert not changed["errors"], changed
                (candidate,) = engine.measure()
                label = f"{family}-{state}"
                rec = reports[label]
                path = out / f"{label}.step"
                imported = query(backend, "file.insert_step", {
                    "path": str(path.resolve()), "name": "Reference", "link": False,
                })
                assert imported["content_sha256"] == rec["step_sha256"]
                (reference,) = [b for b in engine.measure() if b.name != candidate.name]
                assert candidate.closed and reference.closed
                comp = query(backend, "inspect.compare", {
                    "a": candidate.name, "b": reference.name,
                    "tolerance": .05, "spacing": .25, "measure_regions": False,
                })
                (out/f"{label}-edit-comparison.json").write_text(json.dumps(comp, indent=2)+"\n")
                verify_comparison(comp, {"tolerance_mm": .05, "volume_tolerance_mm3": .05})
                print("CLAMP EDIT STEP " + json.dumps({"label": label,
                    "max_mm": comp["deviation"]["max_mm"],
                    "volume_delta_mm3": comp["difference"]["volume_mm3"]}), flush=True)


def transfer_defaults(out, reports):
    for family in ("female", "male"):
        label = f"{family}-default"
        data = (out/f"{label}.step").read_bytes()
        blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        assert blob == reports[label]["step_git_blob"]
        for offset in range(0,len(data),2048):
            print(f"CLAMP STEP {label} {offset:08d}: {base64.b64encode(data[offset:offset+2048]).decode()}", flush=True)
        print(f"CLAMP STEP VERIFIED {label} {len(data)} {blob}", flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    root=args.plan.parent
    out=root/"clamp-free-oracle"
    source=Path("/workspace/models/components/hub75_tube_clamp/forge/reference-replay.py")
    spec=importlib.util.spec_from_file_location("clamp_source",source)
    oracle=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    reports=oracle.generate(out)
    run(args.plan)
    plan=json.loads(args.plan.read_text())
    for row in plan["models"]:
        family="male" if row["id"].endswith("-male") else "female"
        record=reports[f"{family}-default"]
        saved=root/row["native"]["sc"]
        def bodies(item):
            return [{k:v for k,v in item["body"].items() if k!="name"}]
        contract={"tolerance_mm":0.0001,"tolerance_mm3":0.05,
            "bodies":bodies(record),"parameters":{
                "tube_d_mm":{"unit":"mm","value":10},
                "clamp_interference_mm":{"unit":"mm","value":0.4}},
            "edits":[]}
        for state,changes in (
            ("fit-03",{"clamp_interference_mm":0.3}),
            ("fit-05",{"clamp_interference_mm":0.5}),
            ("tube-11",{"tube_d_mm":11,"clamp_interference_mm":0.4}),
            ("restored",{"tube_d_mm":10}),
        ):
            contract["edits"].append({"changes":changes,"bodies":bodies(reports[f"{family}-{state}"])})
        (out/f"{family}.expected.json").write_text(json.dumps(contract,indent=2)+"\n")
        with SnapshotBatch(root) as batch:
            verify_saved_reference(saved=saved,source=out/"unused.py",batch=batch,
                contract={"file":f"{family}-default.step","git_blob":record["step_git_blob"],
                          "tolerance_mm":0.05,"volume_tolerance_mm3":0.05,"spacing_mm":0.25},
                evidence=out/f"{family}-comparison.json")
            verify_saved_parameters(saved=saved,batch=batch,contract=contract,
                evidence=out/f"{family}-edits.json")
        print(f"CLAMP FREE QUALIFIED {family}",flush=True)

    verify_edit_geometry(root, plan, reports, out)
    assert audit_clamp_meshes(root, plan), "Clamp STL mesh acceptance failed"
    transfer_defaults(out, reports)


if __name__=="__main__":
    main()
