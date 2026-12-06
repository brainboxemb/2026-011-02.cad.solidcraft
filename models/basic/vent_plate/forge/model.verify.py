"""Independent rectangular-slot grid checks, including cumulative edits."""
from math import isclose, pi

CHANGES = (
    ("columns_count", 5),
    ("pitch_x_mm", 18),
    ("rows_count", 2),
    ("thickness_mm", 6),
    ("vent_length_mm", 8),
    ("vent_width_mm", 12),
    ("offset_x_mm", 23),
    ("offset_y_mm", 21),
    ("pitch_y_mm", 24),
)


def check_grid(body, *, length_mm=120, width_mm=80, thickness_mm=4, fillet_mm=8,
               vent_length_mm=6, vent_width_mm=14, offset_x_mm=21, offset_y_mm=19,
               columns_count=6, rows_count=3, pitch_x_mm=16, pitch_y_mm=22):
    for actual, expected in (
        (body.minimum, (-length_mm / 2, -width_mm / 2, 0)),
        (body.maximum, (length_mm / 2, width_mm / 2, thickness_mm)),
    ):
        assert all(isclose(a, b, rel_tol=0, abs_tol=0.0001)
                   for a, b in zip(actual, expected, strict=True))
    area = (length_mm * width_mm - (4 - pi) * fillet_mm**2
            - columns_count * rows_count * vent_length_mm * vent_width_mm)
    assert isclose(body.volume, area * thickness_mm, rel_tol=0, abs_tol=0.01)
    x_faces = [offset_x_mm - length_mm / 2 + col * pitch_x_mm + side
               for col in range(columns_count)
               for side in (-vent_length_mm / 2, vent_length_mm / 2)
               for _ in range(rows_count)]
    y_faces = [offset_y_mm - width_mm / 2 + row * pitch_y_mm + side
               for row in range(rows_count)
               for side in (-vent_width_mm / 2, vent_width_mm / 2)
               for _ in range(columns_count)]
    body.require_planar_faces([
        {"axis": "x", "interval_mm": [-length_mm / 2 + 1, length_mm / 2 - 1],
         "coordinates_mm": x_faces},
        {"axis": "y", "interval_mm": [-width_mm / 2 + 1, width_mm / 2 - 1],
         "coordinates_mm": y_faces},
    ])


def test_parameter_sequence(model):
    changed = {}
    for (name, value), body in zip(CHANGES, model.edit_sequence(CHANGES), strict=True):
        changed[name] = value
        check_grid(body, **changed)


def test_row_count(model):
    check_grid(model.edit("rows_count", 2), rows_count=2)


def test_pitch(model):
    check_grid(model.edit("pitch_x_mm", 18), pitch_x_mm=18)


def test_thickness(model):
    check_grid(model.edit("thickness_mm", 6), thickness_mm=6)
