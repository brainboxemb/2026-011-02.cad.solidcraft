"""The annular cross section stays constant for all tube lengths."""
from math import isclose, pi

def test_tube_length(model):
    lengths = (300, 500, 360)
    changes = tuple(("length_mm", length) for length in lengths)
    for length, body in zip(lengths, model.edit_sequence(changes), strict=True):
        bounds = [-length/2,-5,-5,length/2,5,5]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        assert isclose(body.volume, pi*(25-16)*length, abs_tol=0.01, rel_tol=0)
        walls = [{"axis": "x", "center_mm": [0,0], "radius_mm": r,
                  "axial_interval_mm": [-length/2,length/2], "sweep_deg": 360}
                 for r in (5,4)]
        walls[1]["through"] = True
        body.require_cylindrical_walls(walls)
        body.require_presentation({"material": "Aluminium", "density_g_cm3": 2.7,
                                   "color": "#C4C8CB"})
