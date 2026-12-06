"""Wall hook: screw bores and retained profile/fillet volume oracles."""
from math import isclose

DEFAULTS = {
    "overall_height_mm": 57,
    "thickness_mm": 15,
    "rib_mm": 6,
    "opening_width_mm": 20,
    "opening_depth_mm": 25,
    "short_tip_rise_mm": 10,
    "short_outer_height_mm": 16,
    "hole_diameter_mm": 4.2,
    "upper_hole_from_top_mm": 10,
    "lower_hole_from_bottom_mm": 17,
    "front_hole_chamfer_mm": 1,
    "rear_hole_relief_mm": 0.3,
    "tool_access_diameter_mm": 8,
    "face_chamfer_mm": 1.5,
    "profile_fillet_mm": 2,
    "window_fillet_mm": 2,
}

CHANGES = (
    ("hole_diameter_mm", 4.4, 10125.367003349547),
    ("hole_diameter_mm", 4.2, 10142.262488640554),
    ("front_hole_chamfer_mm", 0.8, 10148.034641542748),
    ("front_hole_chamfer_mm", 1, 10142.262488640554),
    ("rear_hole_relief_mm", 0.4, 10141.26136778161),
    ("rear_hole_relief_mm", 0.3, 10142.262488640554),
    ("upper_hole_from_top_mm", 11, 10142.262488640554),
    ("upper_hole_from_top_mm", 10, 10142.262488640554),
)


def test_parameter_sequence(model):
    p = DEFAULTS.copy()
    changes = tuple((row[0], row[1]) for row in CHANGES)
    for row, body in zip(CHANGES, model.edit_sequence(changes), strict=True):
        p[row[0]] = row[1]
        check_design(body, p, row[2])


def check_design(body, p, volume):
    thickness = p["thickness_mm"]
    height = p["overall_height_mm"]
    rib = p["rib_mm"]
    assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
               for actual, expected in (
                   (body.minimum, (0, -thickness / 2, 0)),
                   (body.maximum, (2 * rib + p["opening_width_mm"], thickness / 2, height)),
               )
               for a, b in zip(actual, expected, strict=True))
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.05)
    body.require_cylindrical_walls([
        {"axis": "x", "center_mm": [0, z],
         "radius_mm": p["hole_diameter_mm"] / 2,
         "axial_interval_mm": [p["rear_hole_relief_mm"], rib - p["front_hole_chamfer_mm"]],
         "sweep_deg": 360, "through": True, "axial_centroid_tolerance_mm": 0.01}
        for z in (height - p["upper_hole_from_top_mm"], p["lower_hole_from_bottom_mm"])
    ])
    body.require_appearance({"color": "#FFD21A"})
