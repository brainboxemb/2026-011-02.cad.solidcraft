"""Optional independent source-geometry oracle; not part of Forge execution.

Run with CadQuery 2.8.0. The dimensions and feature order come from the
original production SCPF source, not the experimental Forge candidate.
The independent production STEP remains a separate native comparison.
"""
import json
from math import hypot

import cadquery as cq


def edge_at(shape, point, kind=None):
    vertex = cq.Vertex.makeVertex(*point)
    candidates = [
        (edge.distance(vertex), edge)
        for edge in shape.Edges()
        if kind is None or edge.geomType() == kind
    ]
    distance, edge = min(candidates, key=lambda item: item[0])
    assert distance < 1e-6, (point, distance)
    return edge


def measure(hole=20, interference=0.2, rim=22, slot=1.5, radius=0.5):
    collar = cq.Solid.makeCylinder(rim / 2, 1.5)
    collar = collar.chamfer(
        1, 1, [edge_at(collar, (rim / 2, 0, 0), "CIRCLE")]
    )
    head = cq.Solid.makeCylinder(hole / 2, 18.5, cq.Vector(0, 0, 1.5))
    taper = cq.Solid.makeCone(
        (hole + interference) / 2, hole / 2, 20, cq.Vector(0, 0, -20)
    )
    dog = collar.fuse(head).fuse(taper).clean()
    dog = dog.chamfer(
        1, 1, [edge_at(dog, ((hole + interference) / 2, 0, -20), "CIRCLE")]
    )
    span = hole + interference + 2
    for width, depth in ((span, slot), (slot, span)):
        cut = cq.Solid.makeBox(
            width, depth, 16, cq.Vector(-width / 2, -depth / 2, -20)
        )
        dog = dog.cut(cut).clean()
    half = slot / 2
    corners = ((half, half), (-half, half), (-half, -half), (half, -half))
    dog = dog.fillet(radius, [edge_at(dog, (x, y, -12)) for x, y in corners])
    dog = dog.chamfer(0.6, 0.6, [edge_at(dog, (hole / 2, 0, 20), "CIRCLE")])
    segments = (
        ((0, 4), (3.5, 2)), ((3.5, 2), (3.5, -2)),
        ((3.5, -2), (0, -4)), ((0, -4), (-3.5, -2)),
        ((-3.5, -2), (-3.5, 2)), ((-3.5, 2), (0, 4)),
        ((0, 0), (0, 4)), ((0, 0), (3.5, -2)), ((0, 0), (-3.5, -2)),
    )
    for (x0, y0), (x1, y1) in segments:
        dx, dy = x1 - x0, y1 - y0
        length = hypot(dx, dy)
        ux, uy = dx / length, dy / length
        px, py = -uy * 0.3, ux * 0.3
        ex, ey = ux * 0.3, uy * 0.3
        points = (
            (x0 - ex + px, y0 - ey + py), (x1 + ex + px, y1 + ey + py),
            (x1 + ex - px, y1 + ey - py), (x0 - ex - px, y0 - ey - py),
        )
        cut = cq.Workplane("XY", origin=(0, 0, 20)).polyline(points).close().extrude(-0.6)
        dog = dog.cut(cut.val()).clean()
    assert dog.isValid() and len(dog.Solids()) == 1
    bounds = dog.BoundingBox()
    return {
        "closed": True,
        "minimum": [bounds.xmin, bounds.ymin, bounds.zmin],
        "maximum": [bounds.xmax, bounds.ymax, bounds.zmax],
        "volume_mm3": dog.Volume(),
    }


def main():
    names = ("hole_diameter_mm", "interference_mm", "rim_diameter_mm",
             "slot_width_mm", "slot_corner_radius_mm")
    defaults = [20, 0.2, 22, 1.5, 0.5]
    print("default", json.dumps(measure(*defaults)))
    for index, value in enumerate((19.9, 0.3, 22.2, 1.6, 0.6)):
        params = defaults.copy()
        params[index] = value
        print(names[index], value, json.dumps(measure(*params)))


if __name__ == "__main__":
    main()
