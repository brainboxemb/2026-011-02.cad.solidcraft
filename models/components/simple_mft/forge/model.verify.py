"""Independent MFT design relationships, including the historic edit sequence."""
from math import isclose, pi, sqrt

# Preserve the previous native cumulative edit order.
CHANGES = (
    ("width_mm", 815),
    ("depth_mm", 565),
    ("thickness_mm", 19),
    ("hole_diameter_mm", 19.5),
    ("corner_chamfer_mm", 21),
    ("hole_pitch_mm", 75),
)


def check_board(body, *, width_mm=805, depth_mm=555, thickness_mm=18,
                hole_diameter_mm=20, corner_chamfer_mm=20, hole_pitch_mm=76):
    for actual, expected in (
        (body.minimum, (-width_mm / 2, -depth_mm / 2, 0)),
        (body.maximum, (width_mm / 2, depth_mm / 2, thickness_mm)),
    ):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    # Twelve grid sites lie on the two diagonals: four omitted ring-2
    # profiles and eight ring-1/ring-3 sites completely covered by slots.
    dog_area = 51 * pi * (hole_diameter_mm / 2)**2
    slot_area = 8 * (80 * 24 + pi * 12**2)
    chamfer_area = 2 * corner_chamfer_mm**2
    volume = (width_mm * depth_mm - chamfer_area - dog_area - slot_area) * thickness_mm
    assert isclose(body.volume, volume, rel_tol=0, abs_tol=0.05)
    body.require_cylindrical_walls(walls(hole_pitch_mm, hole_diameter_mm, thickness_mm))
    body.require_presentation({"material": "MDF", "density_g_cm3": 0.70, "color": "#C8A46A"})


def walls(pitch, diameter, thickness):
    common = {"axis": "z", "axial_interval_mm": [0, thickness],
              "axial_centroid_tolerance_mm": 0.02}
    result = [
        {**common, "center_mm": [i * pitch, j * pitch],
         "radius_mm": diameter / 2, "through": True}
        for i in range(-4, 5) for j in range(-3, 4)
        if not (abs(i) == abs(j) and 1 <= abs(i) <= 3)
    ]
    half_diagonal = 80 / sqrt(2)
    ends = ((pitch, -1), (pitch + half_diagonal, 1),
            (3 * pitch - half_diagonal, -1), (3 * pitch, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for distance, sign in ends:
                result.append({**common, "center_mm": [sx * distance, sy * distance],
                               "radius_mm": 12, "sweep_deg": 180,
                               "radial_direction": [sx * sign / sqrt(2), sy * sign / sqrt(2)]})
    return result


def test_parameter_sequence(model):
    changed = {}
    for (name, value), body in zip(CHANGES, model.edit_sequence(CHANGES), strict=True):
        changed[name] = value
        check_board(body, **changed)


def test_independent_pitch(model):
    # The diagonal slot placement previously failed on pitch changes.
    check_board(model.edit("hole_pitch_mm", 75), hole_pitch_mm=75)
