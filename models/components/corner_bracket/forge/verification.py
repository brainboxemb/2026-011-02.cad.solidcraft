"""Independent design checks shared by all three corner bracket variants.

No Forge model imports: these are retained independent geometry expectations.
The complex intersecting bevel volumes remain the previously qualified
numeric oracles rather than approximating their geometry.
"""
from math import isclose, pi, sqrt

DEFAULTS = {
    "arm_width_mm": 24,
    "arm_height_mm": 12,
    "horizontal_arm_length_mm": 60,
    "vertical_arm_length_mm": 60,
    "outer_corner_chamfer_mm": 6,
    "arm_end_chamfer_mm": 3,
    "side_edge_chamfer_mm": 2,
    "elephant_foot_relief_mm": 0.6,
    "inner_corner_size_mm": 4,
    "material_thickness_mm": 12,
    "bolt_offset_mm": 12,
    "bolt_spacing_mm": 18,
    "bolt_y_offset_mm": 0,
    "bolt_diameter_mm": 5,
    "bolt_clearance_mm": 0.4,
    "head_diameter_mm": 10,
    "head_clearance_mm": 0.4,
    "head_recess_mm": 1,
    "bolt_hole_edge_relief_mm": 0.2,
}

CHANGES = (
    ("bolt_spacing_mm", 19),
    ("bolt_y_offset_mm", 1),
    ("bolt_offset_mm", 13),
    ("material_thickness_mm", 13),
    ("bolt_clearance_mm", 0.5),
    ("head_clearance_mm", 0.5),
    ("head_recess_mm", 1.2),
    ("bolt_hole_edge_relief_mm", 0.25),
    ("inner_corner_size_mm", 5),
    ("horizontal_arm_length_mm", 62),
    ("vertical_arm_length_mm", 63),
    ("arm_width_mm", 26),
)

VOLUMES = {
    "fillet": {
        "bolt_spacing_mm": 35136.38448349045,
        "bolt_y_offset_mm": 35136.38448349045,
        "bolt_offset_mm": 35136.38448349045,
        "material_thickness_mm": 35136.38448349045,
        "bolt_clearance_mm": 35107.141491873284,
        "head_clearance_mm": 35088.123337146004,
        "head_recess_mm": 35037.85785468857,
        "bolt_hole_edge_relief_mm": 35033.14232411553,
        "inner_corner_size_mm": 35079.65083414404,
        "horizontal_arm_length_mm": 35646.93083414404,
        "vertical_arm_length_mm": 36497.85083414404,
        "arm_width_mm": 39741.860925974164,
    },
    "chamfer": {
        "bolt_spacing_mm": 35246.196661245405,
        "bolt_y_offset_mm": 35246.196661245405,
        "bolt_offset_mm": 35246.196661245405,
        "material_thickness_mm": 35246.196661245405,
        "bolt_clearance_mm": 35216.95366962824,
        "head_clearance_mm": 35197.93551490096,
        "head_recess_mm": 35147.67003244352,
        "bolt_hole_edge_relief_mm": 35142.95450187048,
        "inner_corner_size_mm": 35251.16538498804,
        "horizontal_arm_length_mm": 35818.44538498804,
        "vertical_arm_length_mm": 36669.365384988036,
        "arm_width_mm": 39927.64538498803,
    },
    "sharp": {
        "bolt_spacing_mm": 35053.328422281185,
        "bolt_y_offset_mm": 35053.328422281185,
        "bolt_offset_mm": 35053.328422281185,
        "material_thickness_mm": 35053.328422281185,
        "bolt_clearance_mm": 35024.08543066402,
        "head_clearance_mm": 35005.06727593674,
        "head_recess_mm": 34954.8017934793,
        "bolt_hole_edge_relief_mm": 34950.08626290626,
        "horizontal_arm_length_mm": 35517.36626290627,
        "vertical_arm_length_mm": 36368.286262906266,
        "arm_width_mm": 39601.566262906264,
    },
}


def check_sequence(model, variant):
    values = DEFAULTS.copy()
    volumes = VOLUMES[variant]
    changes = tuple((name, value) for name, value in CHANGES if name in volumes)
    for (name, value), body in zip(changes, model.edit_sequence(changes), strict=True):
        values[name] = value
        check_bracket(body, values, volumes[name])


def check_bracket(body, p, volume):
    wall = p["arm_height_mm"]
    half_width = p["arm_width_mm"] / 2
    for actual, expected in (
        (body.minimum, (-wall, -half_width, -p["vertical_arm_length_mm"])),
        (body.maximum, (p["horizontal_arm_length_mm"], half_width, wall)),
    ):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.01)
    walls, cones = screw_seats(p)
    body.require_cylindrical_walls(walls, cones=cones)


def screw_seats(p):
    wall = p["arm_height_mm"]
    bore = (p["bolt_diameter_mm"] + p["bolt_clearance_mm"]) / 2
    head = (p["head_diameter_mm"] + p["head_clearance_mm"]) / 2
    edge = p["bolt_hole_edge_relief_mm"]
    top = wall - p["head_recess_mm"]
    lower = top - (head - bore)
    apex = top - head
    area = pi * (head + bore) * (head - bore) * sqrt(2)
    first = p["material_thickness_mm"] + p["bolt_offset_mm"]
    y = p["bolt_y_offset_mm"]
    sections = (
        (bore, edge, lower, True),
        (bore + edge, 0, edge, False),
        (head, top, wall - edge, False),
        (head + edge, wall - edge, wall, False),
    )
    walls, cones = [], []
    for position in (first, first + p["bolt_spacing_mm"]):
        for axis in ("z", "x"):
            center = [position, y] if axis == "z" else [y, -position]
            for radius, low, high, through in sections:
                interval = [low, high] if axis == "z" else [-high, -low]
                row = {"axis": axis, "center_mm": center, "radius_mm": radius,
                       "axial_interval_mm": interval,
                       "axial_centroid_tolerance_mm": 0.02}
                if through:
                    row["through"] = True
                walls.append(row)
            cones.append({
                "apex_mm": [position, y, apex] if axis == "z" else [-apex, y, -position],
                "axis": [0, 0, 1] if axis == "z" else [-1, 0, 0],
                "half_angle_deg": 45, "area_mm2": area,
            })
    return walls, cones
