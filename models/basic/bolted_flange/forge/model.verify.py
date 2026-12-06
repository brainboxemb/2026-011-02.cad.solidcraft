"""Independent annular volume, hub geometry and through-bolt-circle checks."""
from math import cos, isclose, pi, sin

CHANGES = (
    ("flange_thickness_mm", 12),
    ("hub_height_mm", 20),
    ("bolt_circle_mm", 76),
    ("bolt_count", 8),
    ("bolt_diameter_mm", 10),
    ("bore_diameter_mm", 26),
    ("hub_diameter_mm", 48),
    ("flange_diameter_mm", 110),
)


def check_flange(body, *, flange_diameter_mm=100, flange_thickness_mm=10,
                 hub_diameter_mm=44, hub_height_mm=16, bore_diameter_mm=24,
                 bolt_diameter_mm=9, bolt_circle_mm=70, bolt_count=6):
    flange_r, hub_r, bore_r, bolt_r = (
        flange_diameter_mm / 2, hub_diameter_mm / 2,
        bore_diameter_mm / 2, bolt_diameter_mm / 2
    )
    top = flange_thickness_mm + hub_height_mm
    for actual, expected in ((body.minimum, (-flange_r, -flange_r, 0)),
                             (body.maximum, (flange_r, flange_r, top))):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    volume = pi * ((flange_r**2 - bore_r**2 - bolt_count * bolt_r**2)
                   * flange_thickness_mm + (hub_r**2 - bore_r**2) * hub_height_mm)
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.01)
    walls = [
        {"center_mm": [0, 0], "radius_mm": bore_r,
         "z_interval_mm": [0, top], "through": True},
        {"center_mm": [0, 0], "radius_mm": hub_r,
         "z_interval_mm": [flange_thickness_mm, top]},
        {"center_mm": [0, 0], "radius_mm": flange_r,
         "z_interval_mm": [0, flange_thickness_mm]},
    ]
    centers = []
    for i in range(bolt_count):
        angle = 2 * pi * i / bolt_count
        center = [bolt_circle_mm / 2 * cos(angle), bolt_circle_mm / 2 * sin(angle)]
        centers.append(center)
        walls.append({"center_mm": center, "radius_mm": bolt_r,
                      "z_interval_mm": [0, flange_thickness_mm], "through": True})
    body.require_cylindrical_walls(walls, holes={"radius_mm": bolt_r, "centers": centers})


def test_parameter_sequence(model):
    changed = {}
    for (name, value), body in zip(CHANGES, model.edit_sequence(CHANGES), strict=True):
        changed[name] = value
        check_flange(body, **changed)


def test_flange_diameter(model):
    check_flange(model.edit("flange_diameter_mm", 110), flange_diameter_mm=110)


def test_hub_diameter(model):
    check_flange(model.edit("hub_diameter_mm", 48), hub_diameter_mm=48)


def test_hub_height(model):
    check_flange(model.edit("hub_height_mm", 20), hub_height_mm=20)


def test_bolt_circle(model):
    check_flange(model.edit("bolt_circle_mm", 76), bolt_circle_mm=76)


def test_bolt_count(model):
    check_flange(model.edit("bolt_count", 8), bolt_count=8)


def test_bolt_diameter(model):
    check_flange(model.edit("bolt_diameter_mm", 10), bolt_diameter_mm=10)


def test_bore_diameter(model):
    check_flange(model.edit("bore_diameter_mm", 26), bore_diameter_mm=26)
