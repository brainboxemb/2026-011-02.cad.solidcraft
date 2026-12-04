"""Temporary STL tessellation audit: same saved CAD, multiple export options."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
from time import perf_counter

from .runtime import run
from .snapshot_batch import SnapshotBatch, query, reset_document

ROWS = {
    "small": (60, 2, 2, 4), "medium": (80, 4, 3, 6), "large": (100, 6, 4, 10),
}
KEYS = ("size_mm", "wall_mm", "base_depth_mm", "guide_depth_mm")
OPTIONS = {
    "default": {},
    "chord-003": {"chord": .03},
    "chord-004": {"chord": .04},
}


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


def audit(plan_path):
    plan = json.loads(plan_path.read_text())
    root = plan_path.parent
    out = root / "stl-quality-audit"
    out.mkdir(exist_ok=True)
    records = []
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("verify")
        for model in plan["models"]:
            if not model["id"].startswith("hub75-frame-coupler-"):
                continue
            for size, values in ROWS.items():
                reset_document(engine, backend)
                query(backend, "doc.open", {"path": str((root/model["native"]["sc"]).resolve())})
                if size != "medium":
                    changed = query(backend, "parameters.change", {"changes": dict(zip(KEYS,values,strict=True))})
                    assert not changed["errors"], changed
                (cad,) = engine.measure()
                assert cad.closed
                saved = out / f"{model['id']}-{size}.sc"
                engine.save(saved)
                for label, options in OPTIONS.items():
                    if size != "medium" and label in ("standard", "fine"):
                        continue
                    reset_document(engine, backend)
                    query(backend, "doc.open", {"path": str(saved.resolve())})
                    path = out / f"{model['id']}-{size}-{label}.stl"
                    start = perf_counter()
                    response = query(backend, "file.export", {"path": str(path.resolve()),"format":"stl",**options})
                    elapsed = perf_counter()-start
                    stats = mesh_stats(path)
                    row = {"model": model["id"], "size": size, "setting": label,
                           "options": options, "mesh": stats, "export_seconds": elapsed,
                           "native_export": response, "cad_volume_mm3": cad.volume_mm3,
                           "volume_error_percent": 100*(stats["signed_volume_mm3"]-cad.volume_mm3)/cad.volume_mm3,
                           "bbox_max_error_mm": max(abs(a-b) for a,b in zip(stats["minimum"]+stats["maximum"],list(cad.minimum)+list(cad.maximum)))}
                    try:
                        imported = query(backend, "file.insert_mesh", {"path":str(path.resolve()),"name":"AuditMesh","units":"mm","origin":False})
                        (name,) = imported["bodies"]
                        comparison = query(backend, "inspect.compare", {"a":cad.name,"b":name,
                            "tolerance":.05,"spacing":.25,"max_points":2000000,"measure_regions":False})
                        row["surface_comparison"] = comparison
                    except Exception as exc:
                        row["surface_comparison_error"] = str(exc)
                    records.append(row)
                    (out/"report.json").write_text(json.dumps(records,indent=2)+"\n")
                    print("STL AUDIT "+json.dumps({k:v for k,v in row.items() if k not in ("native_export","surface_comparison","mesh")} | {
                        "bytes":stats["bytes"], "triangles":stats["triangles"],
                        "boundary":stats["boundary_edges"],"nonmanifold":stats["nonmanifold_edges"],
                        "degenerate":stats["degenerate_triangles"],"winding":stats["inconsistent_winding_edges"],
                        "components":stats["vertex_connected_components"],
                        "warnings":len(response.get("warnings",[])),
                        "skipped":response.get("skipped",[]),
                        "max_surface_mm":row.get("surface_comparison",{}).get("deviation",{}).get("max_mm"),
                    }),flush=True)
                saved.unlink()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    import subprocess
    help_text = subprocess.run(["solidcraft-cli", "run", "--help"], check=True, capture_output=True, text=True).stdout
    print("STL CLI OPTIONS: " + json.dumps([line.strip() for line in help_text.splitlines() if "chord" in line or "quality" in line]), flush=True)
    run(args.plan)
    audit(args.plan)

if __name__ == "__main__":
    main()
