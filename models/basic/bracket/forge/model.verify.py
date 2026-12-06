"""L bracket: analytic profile area, fillet and two through holes."""
from math import isclose, pi

DEFAULTS = {
    "length_mm": 40,
    "height_mm": 30,
    "width_mm": 60,
    "thickness_mm": 6,
    "fillet_mm": 2,
    "hole_diameter_mm": 8,
    "hole_x_mm": 25,
    "hole_offset_mm": 15,
}

CHANGES = (
    ("length_mm", 45),
    ("width_mm", 70),
    ("thickness_mm", 8),
    ("hole_diameter_mm", 10),
    ("hole_offset_mm", 20),
    ("hole_x_mm", 28),
    ("fillet_mm", 3),
)


def test_parameter_sequence(model):
    p = DEFAULTS.copy()
    changes = tuple((row[0], row[1]) for row in CHANGES)
    for row, body in zip(CHANGES, model.edit_sequence(changes), strict=True):
        p[row[0]] = row[1]
        check_design(body, p)


def check_design(body, p):
    length = p["length_mm"]
    height = p["height_mm"]
    width = p["width_mm"]
    thickness = p["thickness_mm"]
    fillet = p["fillet_mm"]
    radius = p["hole_diameter_mm"] / 2
    offset = width / 2 - p["hole_offset_mm"]
    assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
               for actual, expected in ((body.minimum, (0, -width / 2, -height)),
                                        (body.maximum, (length, width / 2, 0)))
               for a, b in zip(actual, expected, strict=True))
    section = thickness * (length + height - thickness) - (1 - pi / 4) * fillet**2
    volume = width * section - 2 * pi * radius**2 * thickness
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.01)
    centers = [[p["hole_x_mm"], y] for y in (offset, -offset)]
    body.require_cylindrical_walls([
        {"axis": "z", "center_mm": center, "radius_mm": radius,
         "axial_interval_mm": [-thickness, 0], "through": True}
        for center in centers
    ], holes={"radius_mm": radius, "centers": centers})
