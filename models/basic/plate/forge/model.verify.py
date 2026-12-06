"""Independent design checks for the rounded plate and four through bores."""
from math import isclose, pi

CHANGES = (
    ("thickness_mm", 12),
    ("hole_spacing_x_mm", 60),
    ("hole_spacing_y_mm", 40),
)


def check_plate(body, *, length_mm=100, width_mm=60, thickness_mm=10, fillet_mm=2,
                hole_diameter_mm=8, hole_spacing_x_mm=70, hole_spacing_y_mm=30):
    for actual, expected in (
        (body.minimum, (-length_mm / 2, -width_mm / 2, 0)),
        (body.maximum, (length_mm / 2, width_mm / 2, thickness_mm)),
    ):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    area = length_mm * width_mm - (4 - pi) * fillet_mm**2 - pi * hole_diameter_mm**2
    assert isclose(body.volume, area * thickness_mm, rel_tol=0, abs_tol=0.01)
    centers = [[x, y] for x in (-hole_spacing_x_mm / 2, hole_spacing_x_mm / 2)
               for y in (-hole_spacing_y_mm / 2, hole_spacing_y_mm / 2)]
    radius = hole_diameter_mm / 2
    body.require_cylindrical_walls([
        {"center_mm": center, "radius_mm": radius,
         "z_interval_mm": [0, thickness_mm], "through": True}
        for center in centers
    ], holes={"radius_mm": radius, "centers": centers})


def test_parameter_sequence(model):
    changed = {}
    for (name, value), body in zip(CHANGES, model.edit_sequence(CHANGES), strict=True):
        changed[name] = value
        check_plate(body, **changed)


def test_length(model):
    check_plate(model.edit("length_mm", 110), length_mm=110)


def test_width(model):
    check_plate(model.edit("width_mm", 70), width_mm=70)


def test_fillet(model):
    check_plate(model.edit("fillet_mm", 3), fillet_mm=3)


def test_hole_diameter(model):
    check_plate(model.edit("hole_diameter_mm", 10), hole_diameter_mm=10)


def test_hole_spacing_x(model):
    check_plate(model.edit("hole_spacing_x_mm", 60), hole_spacing_x_mm=60)


def test_hole_spacing_y(model):
    check_plate(model.edit("hole_spacing_y_mm", 40), hole_spacing_y_mm=40)
