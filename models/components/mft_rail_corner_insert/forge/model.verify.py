"""MFT rail insert: diagonal notch, symmetric centered lugs and lips."""
from math import isclose, sqrt

DEFAULTS = {
    "outer_radius_mm": 18,
    "body_height_mm": 26.6,
    "notch_entry_mm": 3.2,
    "notch_length_mm": 10,
    "notch_radius_mm": 1.2,
    "lip_height_mm": 17.5,
    "lug_height_mm": 12,
    "lip_root_fillet_mm": 0.8,
}

CHANGES = (
    ("notch_length_mm", 9.5, 6575.950830062914),
    ("notch_radius_mm", 1.1, 6636.100961990245),
    ("body_height_mm", 26.4, 6591.815293713174),
    ("lip_height_mm", 18, 6609.052638888599),
    ("lug_height_mm", 12.5, 6615.002638888599),
    ("lip_root_fillet_mm", 0.7, 6613.843788970945),
    ("outer_radius_mm", 18.1, 6688.695375535377),
    ("notch_entry_mm", 3.3, 6671.535375535377),
)


def test_parameter_sequence(model):
    p = DEFAULTS.copy()
    changes = tuple((row[0], row[1]) for row in CHANGES)
    for row, body in zip(CHANGES, model.edit_sequence(changes), strict=True):
        p[row[0]] = row[1]
        check_design(body, p, row[2])


def check_design(body, p, volume):
    height = p["body_height_mm"]
    fillet = p["lip_root_fillet_mm"]
    notch = -(p["notch_entry_mm"] + p["notch_length_mm"]) / sqrt(2)
    diagonal = -1 / sqrt(2)
    lip = (height - p["lip_height_mm"]) / 2
    lug = (height - p["lug_height_mm"]) / 2
    assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
               for actual, expected in ((body.minimum, (-18.25, -18.25, 0)),
                                        (body.maximum, (5.5, 5.5, height)))
               for a, b in zip(actual, expected, strict=True))
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.01)
    walls = [
        ([0, 0], p["outer_radius_mm"], [0, height], 90),
        ([notch, notch], p["notch_radius_mm"], [0, height], 180),
        ([fillet, -13.3 + fillet], fillet, [lip, height - lip], 90),
        ([-13.3 + fillet, fillet], fillet, [lip, height - lip], 90),
    ]
    body.require_cylindrical_walls([
        {"axis": "z", "center_mm": center, "radius_mm": radius,
         "axial_interval_mm": interval, "sweep_deg": sweep,
         "radial_direction": [diagonal, diagonal]}
        for center, radius, interval, sweep in walls
    ])
    body.require_planar_faces([
        {"axis": "z", "interval_mm": [0, height],
         "coordinates_mm": [lip, lip, lug, lug, height - lug, height - lug,
                            height - lip, height - lip]},
    ])
    body.require_presentation({"material": "PETG prototype", "density_g_cm3": 1.27, "color": "#30343B"})
