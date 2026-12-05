"""Independent source-derived Benchdog Clamp geometry oracle.

Run with CadQuery 2.8.0. No imports from Forge or the experimental model.
Reconstruct the original SCPF dimensions and visible WIP state, then compare
the expected geometry against the model-local verification contract.
"""

import json
from itertools import combinations
from math import isclose
from pathlib import Path

import cadquery as cq


def box(length, width, height, x, y, z):
    return cq.Solid.makeBox(length, width, height, cq.Vector(x, y, z))


def cylinder(diameter, height, x, y, z, axis=(0, 1, 0)):
    return cq.Solid.makeCylinder(
        diameter / 2, height, cq.Vector(x, y, z), cq.Vector(*axis)
    )


def edge_at(shape, point):
    vertex = cq.Vertex.makeVertex(*point)
    distance, edge = min(
        ((edge.distance(vertex), edge) for edge in shape.Edges()),
        key=lambda item: item[0],
    )
    assert distance < 1e-6, (point, distance)
    return edge


def measure(rail_top=6, pin=3, rail_length=40, dog_y=19.5):
    t = rail_top
    shift = 10.4 - t
    eye_x, eye_z = -1, t + 3.5
    foot_z = t - 8.4 + 0.3
    neck_z = t - 2 - 0.3
    eye_base = t + 3.5 - 3 - 0.3

    slide = box(11.4, 16, neck_z - foot_z, -3.7, -8, foot_z)
    slide = slide.fuse(
        box(6.4, 16, eye_base - neck_z, -1.2, -8, neck_z),
        box(4, 7.5, eye_z - eye_base, -3, -3.75, eye_base),
        cylinder(6, 7.5, eye_x, -3.75, eye_z),
        box(5.75, 7.5, eye_z + 2 - eye_base, 0.75, -3.75, eye_base),
    ).clean()
    slide = slide.cut(cylinder(pin + 0.2, 20, eye_x, -10, eye_z)).clean()
    arm = box(11, 4, 3, -12, -2, eye_z - 1.5).fuse(
        cylinder(6, 4, eye_x, -2, eye_z)
    ).clean().cut(cylinder(pin + 0.2, 20, eye_x, -10, eye_z)).clean()
    pin_body = cylinder(pin, 16.5, eye_x, -8, eye_z).fuse(
        cylinder(5, 1.5, eye_x, -9.5, eye_z)
    ).clean()

    i, o = 12.55 / 2, 8.3 / 2
    points = [
        (-i + 0.2, t), (-o + 2, t), (-o + 2, t - 2),
        (-i + 2, t - 2), (-i + 2, t - 8.4), (2 + i, t - 8.4),
        (2 + i, t - 2), (2 + o, t - 2), (2 + o, t),
        (2 + i + 1.8, t), (2 + i + 1.8, t - 6.8),
        (17.1, t - 6.8), (17.1, t - 7.6), (29, t - 7.6),
        (29, t - 6.8), (39.5, t - 6.8), (39.5, t - 9.4),
        (2 + i + 1.8, t - 9.4), (2 + i + 1.8, t - 10.4),
        (-i + 0.2, t - 10.4),
    ]
    rail = cq.Workplane("XZ", origin=(0, rail_length / 2, 0)).polyline(
        points
    ).close().extrude(rail_length).val()
    rail = rail.fillet(
        1.6, [edge_at(rail, (points[k][0], 0, points[k][1])) for k in (0, 9)]
    )
    rail = rail.fillet(0.9, [edge_at(rail, (points[19][0], 0, points[19][1]))])
    dog = cylinder(20, 27.5, -i - 0.5 - 10 + 0.2, dog_y, t - 10.4, (0, 0, 1))

    shapes = {
        "Slide": slide, "LeftArm": arm.translate((0, -6, 0)),
        "RightArm": arm.translate((0, 6, 0)), "Pin": pin_body,
        "Rail": rail, "Dog": dog,
    }
    shapes = {name: shape.translate((0, 0, shift)) for name, shape in shapes.items()}
    for a, b in combinations(shapes.values(), 2):
        assert abs(a.intersect(b).Volume()) < 1e-7
    result = {}
    for name, shape in shapes.items():
        assert shape.isValid() and len(shape.Solids()) == 1
        bounds = shape.BoundingBox()
        result[name] = {
            "closed": True, "volume_mm3": shape.Volume(),
            "minimum": [bounds.xmin, bounds.ymin, bounds.zmin],
            "maximum": [bounds.xmax, bounds.ymax, bounds.zmax],
        }
    return result


def verify(actual, expected):
    placements = {row["label"]: row for row in expected["assembly"]["placements"]}
    assert actual.keys() == placements.keys()
    for name, body in actual.items():
        target = placements[name]
        assert isclose(body["volume_mm3"], target["volume_mm3"], rel_tol=0, abs_tol=1e-6)
        for key in ("minimum", "maximum"):
            assert all(isclose(a, b, rel_tol=0, abs_tol=1e-7)
                       for a, b in zip(body[key], target[key], strict=True))


def main():
    owner = Path(__file__).resolve().parents[1]
    contract = json.loads((owner / "forge/model.expected.json").read_text())
    verify(measure(), contract)
    mapping = {
        "rail_top_mm": "rail_top", "pin_diameter_mm": "pin",
        "profile_length_mm": "rail_length", "benchdog_along_position_mm": "dog_y",
    }
    values = {}
    for edit in contract["edits"]:
        values[mapping[edit["name"]]] = edit["value"]
        verify(measure(**values), edit)
    print("Independent source-derived baseline and eight edit/restore states passed.")


if __name__ == "__main__":
    main()
