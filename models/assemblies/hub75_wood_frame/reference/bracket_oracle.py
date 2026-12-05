"""Optional independent CadQuery reconstruction of the original SCPF bracket.

Source: models/components/corner_bracket/scpf/model.py. No Forge imports.
Use CadQuery 2.8.0. This source-derived check is not a CI dependency.
"""
from math import isclose, sqrt

import cadquery as cq


def edge_at(shape, point, kind=None):
    vertex = cq.Vertex.makeVertex(*point)
    distance, edge = min(
        ((e.distance(vertex), e) for e in shape.Edges()
         if kind is None or e.geomType() == kind),
        key=lambda item: item[0],
    )
    assert distance < 1e-5, (point, distance)
    return edge


def bracket(width=24, radius=4, material_thickness=12):
    wall, h, v, end, outer, relief = 12, 60, 60, 3, 6, 0.6
    points = [
        (0, 0), (h - relief, 0), (h, relief), (h, wall - end),
        (h - end, wall), (-wall + outer, wall), (-wall, wall - outer),
        (-wall, -v + end), (-wall + end, -v), (-relief, -v), (0, -v + relief),
    ]
    body = cq.Workplane("XZ", origin=(0, width / 2, 0)).polyline(
        points
    ).close().extrude(width).val()
    body = body.fillet(radius, [edge_at(body, (0, 0, 0))])

    # The seven named outer segments of the production SCPF profile.
    edges = []
    for i in range(2, 9):
        x, z = [(a + b) / 2 for a, b in zip(points[i], points[i + 1])]
        for y in (-width / 2, width / 2):
            edges.append(edge_at(body, (x, y, z)))
    body = body.chamfer(2, 2, edges)

    edges = []
    s = radius * (1 - 1 / sqrt(2))
    for y in (-width / 2, width / 2):
        edges.extend([
            edge_at(body, (30, y, 0)), edge_at(body, (0, y, -30)),
            edge_at(body, (s, y, -s), "CIRCLE"),
        ])
    body = body.chamfer(relief, relief, edges)

    # Original four triangular arm-tip relief prisms.
    q = sqrt(2) / 2
    distance = 2 * sqrt(2) + 2
    profile = [(-relief - 1, -1), (1, -1), (1, relief + 1)]
    wedges = (
        ((h - 2 - q, width / 2 + q, 0), (90, 0, 45), distance),
        ((h - 2 - q, -(width / 2 + q), 0), (90, 0, -45), -distance),
        ((0, width / 2 - 2 - q, -v - q), (0, 45, 90), distance),
        ((0, -(width / 2 - 2 - q), -v - q), (180, 45, -90), -distance),
    )
    for origin, rotation, length in wedges:
        cut = cq.Workplane("XY").polyline(profile).close().extrude(length).val()
        for axis, angle in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), rotation):
            if angle:
                cut = cut.rotate((0, 0, 0), axis, angle)
        body = body.cut(cut.translate(origin)).clean()

    # Four preserved recessed fixing seats, including the shallow edge reliefs.
    first = material_thickness + 12
    second = first + 18
    seats = tuple(
        seat for p in (first, second) for seat in (
            ((p, 0, wall), (0, 0, -1)), ((-wall, 0, -p), (1, 0, 0)),
        )
    )
    for point, direction in seats:
        origin, axis = cq.Vector(*point), cq.Vector(*direction)
        head = cq.Solid.makeCylinder(5.2, 1, origin, axis)
        cone = cq.Solid.makeCone(5.2, 2.7, 2.5, origin + axis, axis)
        bore = cq.Solid.makeCylinder(2.7, 11, origin + axis, axis)
        outer = cq.Solid.makeCylinder(5.4, 0.2, origin, axis)
        inner = cq.Solid.makeCylinder(2.9, 0.2, origin + axis * 11.8, axis)
        body = body.cut(head, cone, bore, outer, inner).clean()
    assert body.isValid() and len(body.Solids()) == 1
    return body


def main():
    for width, radius, thickness, expected in (
        (24, 4, 12, 35136.38448349045),
        (24, 4, 13, 35136.38448349045),
        (24, 5, 12, 35182.89299351899),
        (26, 4, 12, 38256.53174226175),
    ):
        solid = bracket(width, radius, thickness)
        for p in (thickness + 12, thickness + 30):
            assert not solid.isInside((p, 0, 4), 1e-7)
            assert not solid.isInside((-4, 0, -p), 1e-7)
        assert isclose(solid.Volume(), expected, rel_tol=0, abs_tol=1e-6)
        for position in ((-434, 12, 386), (-435, 12, 388)):
            assert isclose(solid.translate(position).Volume(), expected,
                           rel_tol=0, abs_tol=1e-6)
        print(width, radius, thickness, solid.Volume())


if __name__ == "__main__":
    main()
