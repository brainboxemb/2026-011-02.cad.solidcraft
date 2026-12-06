"""Design envelope and retained independent complex-solid volumes."""
from math import isclose

def test_parameter_sequence(model):
    changes = (("hole_diameter_mm", 19.9),
               ("hole_diameter_mm", 20),
               ("interference_mm", 0.3),
               ("interference_mm", 0.2),
               ("rim_diameter_mm", 22.2),
               ("rim_diameter_mm", 22),
               ("slot_width_mm", 1.6),
               ("slot_width_mm", 1.5),
               ("slot_corner_radius_mm", 0.6),
               ("slot_corner_radius_mm", 0.5),)
    volumes = [11595.257705827513,11711.202666879943,11739.843677213876,11711.202666879943,11721.302887261227,11711.202666879943,11652.170704475353,11711.202666879943,11709.691869950264,11711.202666879943]
    p = {"hole_diameter_mm":20,"interference_mm":0.2,"rim_diameter_mm":22,"slot_width_mm":1.5,"slot_corner_radius_mm":0.5}
    for change, volume, body in zip(changes, volumes, model.edit_sequence(changes), strict=True):
        p.update(change if isinstance(change, dict) else (change,))
        r = p["rim_diameter_mm"]/2
        bounds = [-r,-r,-20,r,r,20]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        assert isclose(body.volume, volume, abs_tol=0.05, rel_tol=0)
