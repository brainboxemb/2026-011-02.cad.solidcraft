"""Independent design checks for the rounded plate and four through bores."""
from math import isclose, pi


def check_plate(body, *, length=100, width=60, thickness=10, fillet=2,
                diameter=8, spacing_x=70, spacing_y=30):
    for actual, expected in ((body.minimum, (-length / 2, -width / 2, 0)),
                             (body.maximum, (length / 2, width / 2, thickness))):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    area = length * width - (4 - pi) * fillet**2 - pi * diameter**2
    assert isclose(body.volume, area * thickness, rel_tol=0, abs_tol=0.01)
    body.require_cylindrical_walls([
        {"center_mm": [x, y], "radius_mm": diameter / 2,
         "z_interval_mm": [0, thickness], "through": True}
        for x in (-spacing_x / 2, spacing_x / 2)
        for y in (-spacing_y / 2, spacing_y / 2)
    ])


def test_length(model):
    check_plate(model.edit("length_mm", 110), length=110)


def test_width(model):
    check_plate(model.edit("width_mm", 70), width=70)


def test_thickness(model):
    check_plate(model.edit("thickness_mm", 12), thickness=12)


def test_fillet(model):
    check_plate(model.edit("fillet_mm", 3), fillet=3)


def test_hole_diameter(model):
    check_plate(model.edit("hole_diameter_mm", 10), diameter=10)


def test_hole_spacing_x(model):
    check_plate(model.edit("hole_spacing_x_mm", 60), spacing_x=60)


def test_hole_spacing_y(model):
    check_plate(model.edit("hole_spacing_y_mm", 40), spacing_y=40)
