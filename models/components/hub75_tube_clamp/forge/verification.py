"""Both Free clamp interfaces share the same bore and envelope."""
from math import isclose, sqrt

def verify_clamp(model, volumes):
    changes = ({"clamp_interference_mm": 0.3}, {"clamp_interference_mm": 0.5},
               {"tube_d_mm": 11, "clamp_interference_mm": 0.4}, {"tube_d_mm": 10})
    p = {"tube_d_mm": 10, "clamp_interference_mm": 0.4}
    for change, volume, body in zip(changes, volumes, model.edit_sequence(changes), strict=True):
        p.update(change)
        r = (p["tube_d_mm"] - p["clamp_interference_mm"])/2
        bounds = [-r-4.05,-8,-6,(r+1)/sqrt(2)+1,8,6]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        assert isclose(body.volume, volume, abs_tol=0.05, rel_tol=0)
        body.require_cylindrical_walls([{"axis": "z", "center_mm": [0,0], "radius_mm": r,
                                        "axial_interval_mm": [-6,6], "sweep_deg": 270,
                                        "through": True}])
