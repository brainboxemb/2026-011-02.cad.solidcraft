"""Shared extrusion-length design contract for both rail profiles."""
from math import isclose

def verify_length(model, *, width, height, area):
    lengths = (400, 1000, 600)
    changes = tuple(("length_mm", length) for length in lengths)
    for length, body in zip(lengths, model.edit_sequence(changes), strict=True):
        bounds = [0,-length/2,0,width,length/2,height]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        assert isclose(body.volume, area*length, abs_tol=0.05, rel_tol=0)
        body.require_presentation({"material": "Aluminium", "density_g_cm3": 2.7,
                                   "color": "#C4C8CB"})
