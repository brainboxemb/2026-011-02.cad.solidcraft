"""Isolated rounded-cross quadrant mirror test on accepted Step0080."""
from forge import ArcBy, Axis, Close, LineTo, Path2D, Plane, Sketch, Start, cadmath

size_mm = 80
wall_mm = 4
base_depth_mm = 3
fit_mm = 0.25

RIB_X_MM = 12.6265625
RIB_Z_MM = 9.9909375
OUTER_RADIUS_MM = 6
INNER_RADIUS_MM = 10

_half_mm = size_mm / 2
_x_mm = RIB_X_MM + fit_mm + wall_mm
_z_mm = RIB_Z_MM + fit_mm + wall_mm
_r_mm = cadmath.min(OUTER_RADIUS_MM, cadmath.min(_x_mm, _z_mm) - 0.01)
_t_mm = cadmath.min(INNER_RADIUS_MM, _half_mm - cadmath.max(_x_mm, _z_mm) - 0.01)
S = 0.7071067811865476
Q = 1 - S

with Sketch("Rounded cross base", plane=Plane.XZ) as sketch:
    quadrant = Path2D([
        Start(0, 0),
        LineTo(0, _half_mm),
        LineTo(_x_mm - _r_mm, _half_mm),
        ArcBy(through=(S * _r_mm, -Q * _r_mm), end=(_r_mm, -_r_mm)),
        LineTo(_x_mm, _z_mm + _t_mm),
        ArcBy(through=(Q * _t_mm, -S * _t_mm), end=(_t_mm, -_t_mm)),
        LineTo(_half_mm - _r_mm, _z_mm),
        ArcBy(through=(S * _r_mm, -Q * _r_mm), end=(_r_mm, -_r_mm)),
        LineTo(_half_mm, 0),
        Close(),
    ])
    left = sketch.mirror(quadrant, Axis.Y)
    sketch.mirror(quadrant, Axis.X)
    sketch.mirror(left, Axis.X)

body = sketch.extrude(base_depth_mm, name="Center")
