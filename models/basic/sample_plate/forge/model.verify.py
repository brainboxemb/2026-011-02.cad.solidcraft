"""Cumulative plate edits, including the original atomic restore."""
from math import isclose, pi

def test_plate_dimensions(model):
    changes = (("width_mm", 90), ("depth_mm", 60), ("thickness_mm", 10),
               {"width_mm": 80, "depth_mm": 50, "thickness_mm": 8})
    p = {"width_mm": 80, "depth_mm": 50, "thickness_mm": 8}
    for change, body in zip(changes, model.edit_sequence(changes), strict=True):
        p.update(change if isinstance(change, dict) else (change,))
        w, d, t = p["width_mm"], p["depth_mm"], p["thickness_mm"]
        bounds = [-w/2,-d/2,0,w/2,d/2,t+14]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        volume = (w*d - (4-pi)*36 - 2*pi*16 - pi*36)*t + 14*pi*(144-36)
        assert isclose(body.volume, volume, abs_tol=0.05, rel_tol=0)
        walls = [{"center_mm": [x, 0], "radius_mm": 4, "z_interval_mm": [0,t],
                  "through": True} for x in (-(w-24)/2, (w-24)/2)]
        walls += [{"center_mm": [0,0], "radius_mm": 6, "z_interval_mm": [0,t+14],
                   "through": True},
                  {"center_mm": [0,0], "radius_mm": 12, "z_interval_mm": [t,t+14]}]
        body.require_cylindrical_walls(walls)
