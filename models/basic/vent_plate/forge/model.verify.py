"""Design checks for rectangular through slots; independent geometry formulas."""
from math import isclose, pi


def check_grid(body, *, columns=6, rows=3, pitch_x=16, thickness=4):
    assert body.size == (120, 80, thickness)
    area = 120 * 80 - (4 - pi) * 8**2 - columns * rows * 6 * 14
    assert isclose(body.volume, area * thickness, rel_tol=0, abs_tol=0.01)
    x_faces = [(-39 + col * pitch_x + side) for col in range(columns)
               for side in (-3, 3) for _ in range(rows)]
    y_faces = [(-21 + row * 22 + side) for row in range(rows)
               for side in (-7, 7) for _ in range(columns)]
    body.require_planar_faces([
        {"axis": "x", "interval_mm": [-59, 59], "coordinates_mm": x_faces},
        {"axis": "y", "interval_mm": [-39, 39], "coordinates_mm": y_faces},
    ])


def test_column_count(model):
    check_grid(model.edit("columns_count", 5), columns=5)


def test_row_count(model):
    check_grid(model.edit("rows_count", 2), rows=2)


def test_pitch(model):
    check_grid(model.edit("pitch_x_mm", 18), pitch_x=18)


def test_thickness(model):
    check_grid(model.edit("thickness_mm", 6), thickness=6)
