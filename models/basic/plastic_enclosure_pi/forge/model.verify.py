"""Design envelope and retained independent complex-solid volumes."""
from math import isclose

def test_parameter_sequence(model):
    changes = ({"board_width_mm":87},
               {"board_depth_mm":58},
               {"height_mm":26},
               {"wall_mm":2.2},
               {"corner_radius_mm":6},
               {"board_width_mm":85,"board_depth_mm":56,"height_mm":24,"wall_mm":2,"corner_radius_mm":5},)
    volumes = [24283.313614683684,24846.455207337298,26106.986172252247,28518.17412900899,28407.87668549596,23844.172022030103]
    p = {"board_width_mm":85,"board_depth_mm":56,"height_mm":24,"wall_mm":2,"corner_radius_mm":5}
    for change, volume, body in zip(changes, volumes, model.edit_sequence(changes), strict=True):
        p.update(change if isinstance(change, dict) else (change,))
        w, d = (p["board_width_mm"]+10)/2, (p["board_depth_mm"]+10)/2
        bounds = [-w,-d,0,w,d,p["height_mm"]]
        assert all(isclose(a, b, abs_tol=0.0001, rel_tol=0)
                   for a, b in zip(body.minimum + body.maximum, bounds, strict=True))
        assert isclose(body.volume, volume, abs_tol=0.05, rel_tol=0)
        body.require_presentation({"material":"PETG","density_g_cm3":1.27,"color":"#2A8696"})
