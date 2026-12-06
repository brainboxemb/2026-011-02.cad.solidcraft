"""MFT rail bracket: independent interfaces and retained bevel/union volumes."""
from math import isclose, pi, sqrt

DEFAULTS = {
    "arm_length_mm": 75,
    "wall_thickness_mm": 5,
    "top_gusset_leg_mm": 55,
    "top_gusset_thickness_mm": 5,
    "bottom_gusset_leg_mm": 55,
    "bottom_gusset_thickness_mm": 5,
    "foot_thickness_mm": 6,
    "rail_bolt_diameter_mm": 8.5,
    "rail_hole_first_mm": 12.5,
    "rail_hole_second_mm": 62.5,
    "mft_screw_diameter_mm": 5.5,
    "mft_screw_head_diameter_mm": 10.5,
    "mft_screw_x_mm": 20,
    "mft_screw_y_mm": 20,
    "screwdriver_clearance_diameter_mm": 14,
}

CHANGES = (
    ("arm_length_mm", 80, 52413.07342572093),
    ("foot_thickness_mm", 7, 56322.54243066171),
    ("wall_thickness_mm", 6, 60281.56236143986),
    ("rail_bolt_diameter_mm", 9, 60116.62874712639),
    ("rail_hole_second_mm", 65, 60116.62874712639),
    ("top_gusset_thickness_mm", 6, 61017.37045268362),
    ("screwdriver_clearance_diameter_mm", 15, 60903.487718991),
    ("mft_screw_x_mm", 19, 60903.487718991),
    ("mft_screw_y_mm", 19, 60903.487718991),
    ("bottom_gusset_thickness_mm", 6, 61651.27313222657),
)


def test_parameter_sequence(model):
    p = DEFAULTS.copy()
    changes = tuple((row[0], row[1]) for row in CHANGES)
    for row, body in zip(CHANGES, model.edit_sequence(changes), strict=True):
        p[row[0]] = row[1]
        check_design(body, p, row[2])


def check_design(body, p, volume):
    foot = p["foot_thickness_mm"]
    wall = p["wall_thickness_mm"]
    arm = p["arm_length_mm"]
    top = 27 + foot
    assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
               for actual, expected in ((body.minimum, (-18, -18, 0)),
                                        (body.maximum, (arm, arm, top)))
               for a, b in zip(actual, expected, strict=True))
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.01)
    bore = p["mft_screw_diameter_mm"] / 2
    head = p["mft_screw_head_diameter_mm"] / 2
    underside = top - p["top_gusset_thickness_mm"]
    screw = [p["mft_screw_x_mm"], p["mft_screw_y_mm"]]
    diagonal = -1 / sqrt(2)
    walls = [
        {"axis": axis, "center_mm": [position, foot + 13.5],
         "radius_mm": p["rail_bolt_diameter_mm"] / 2,
         "axial_interval_mm": [0, wall], "through": True}
        for axis in ("x", "y")
        for position in (p["rail_hole_first_mm"], p["rail_hole_second_mm"])
    ]
    walls.extend([
        {"axis": "z", "center_mm": [0, 0], "radius_mm": 18,
         "axial_interval_mm": [0, foot], "sweep_deg": 90,
         "radial_direction": [diagonal, diagonal]},
        {"axis": "z", "center_mm": screw, "radius_mm": bore,
         "axial_interval_mm": [underside + head - bore, top],
         "axial_centroid_tolerance_mm": 0.01, "through": True},
        {"axis": "z", "center_mm": screw,
         "radius_mm": p["screwdriver_clearance_diameter_mm"] / 2,
         "axial_interval_mm": [foot, foot + p["bottom_gusset_thickness_mm"]],
         "axial_centroid_tolerance_mm": 0.01},
    ])
    cones = [{"apex_mm": [*screw, underside + head], "axis": [0, 0, -1],
              "half_angle_deg": 45, "area_mm2": pi * (head + bore) * (head - bore) * sqrt(2)}]
    body.require_cylindrical_walls(walls, cones=cones)
    body.require_presentation({"material": "PETG prototype", "density_g_cm3": 1.27, "color": "#30343B"})
