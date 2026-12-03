"""Isolate the rear reference pattern on the qualified cross, Step0080."""
from forge import (ArcBy, Axis, Close, Cone, Direction, Faces, Hole, LineTo,
                   Path2D, Plane, Polygon2D, Rectangle2D, Sketch, Start,
                   Vector, cadmath)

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


# Rear reference marks: original source feature 145.
REF_PITCH_MM = 10
REF_MARGIN_MM = 4
REF_WIDTH_MM = 0.8
REF_MINOR_MM = 2.2
REF_MAJOR_MM = 4
REF_CROSS_MM = 6
REF_MARK_DEPTH_MM = 0.4
REF_D_MM = 3
REF_TIP_D_MM = 2
REF_DEPTH_MM = 2
REF_TIP_HEIGHT_MM = 0.5
REF_FLOOR_MM = 0.7
REF_LANE_GRID_MM = 2.5

_half_pitch_mm = REF_PITCH_MM / 2
_tick_limit = cadmath.floor(
    (_half_mm - REF_MARGIN_MM - REF_WIDTH_MM / 2) / _half_pitch_mm
)
_a = REF_CROSS_MM / 2
_b = REF_WIDTH_MM / 2

with Sketch("Rear reference marks", plane=body.face(Faces.FRONT)) as marks:
    Polygon2D([
        (-_a, -_b), (-_b, -_b), (-_b, -_a), (_b, -_a),
        (_b, -_b), (_a, -_b), (_a, _b), (_b, _b),
        (_b, _a), (-_b, _a), (-_b, _b), (-_a, _b),
    ])
    # The X axis starts at 15 mm, leaving both screw seats clear.
    for _sign in (-1, 1):
        for _first, _length in ((3, REF_MINOR_MM), (4, REF_MAJOR_MM)):
            tick = Rectangle2D(REF_WIDTH_MM, _length).move(
                x=_sign * _first * _half_pitch_mm
            )
            marks.linear_pattern(
                tick,
                count=cadmath.floor((_tick_limit - _first) / 2) + 1,
                spacing=REF_PITCH_MM,
                direction=Axis.X,
                reversed=_sign < 0,
            )
        # The Z axis starts at 5 mm.
        for _first, _length in ((1, REF_MINOR_MM), (2, REF_MAJOR_MM)):
            tick = Rectangle2D(_length, REF_WIDTH_MM).move(
                y=_sign * _first * _half_pitch_mm
            )
            marks.linear_pattern(
                tick,
                count=cadmath.floor((_tick_limit - _first) / 2) + 1,
                spacing=REF_PITCH_MM,
                direction=Axis.Y,
                reversed=_sign < 0,
            )

body = body - marks.extrude(REF_MARK_DEPTH_MM, dir=Direction.NEGATIVE)

# Blind reference holes with genuinely tapered bottoms, source 153–155.
_cut_depth_mm = cadmath.min(REF_DEPTH_MM, base_depth_mm - REF_FLOOR_MM)
_tip_height_mm = cadmath.min(REF_TIP_HEIGHT_MM, _cut_depth_mm)
_straight_depth_mm = _cut_depth_mm - _tip_height_mm
_station_count = cadmath.floor(
    (_half_mm - REF_MARGIN_MM - REF_D_MM / 2) / REF_PITCH_MM
) - 1
_lane_x_mm = cadmath.round(_z_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM
_lane_z_mm = cadmath.round(_x_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM

for _sign in (-1, 1):
    for _axis, _lane_mm in ((Axis.X, _lane_x_mm), (Axis.Z, _lane_z_mm)):
        if _axis is Axis.X:
            _x = _sign * 2 * REF_PITCH_MM
            _z = -_lane_mm
            _count = (_station_count, 2)
            _spacing = (REF_PITCH_MM, 2 * _lane_mm)
            _reversed = (_sign < 0, False)
        else:
            _x = -_lane_mm
            _z = _sign * 2 * REF_PITCH_MM
            _count = (2, _station_count)
            _spacing = (2 * _lane_mm, REF_PITCH_MM)
            _reversed = (False, _sign < 0)

        bore = Hole(
            d=REF_D_MM,
            depth=_straight_depth_mm,
            direction=Vector(0, 1, 0),
        ).at(_x, -base_depth_mm, _z)
        body = body + bore
        body = body.rectangular_pattern(
            bore, count=_count, spacing=_spacing, plane=Plane.XZ,
            reversed=_reversed,
        )

        tip = Cone(
            d=REF_D_MM, top_d=REF_TIP_D_MM, h=_tip_height_mm, axis=Axis.Y
        ).at(
            x=_x,
            y=-base_depth_mm + _straight_depth_mm + _tip_height_mm / 2,
            z=_z,
        )
        body = body - tip
        body = body.rectangular_pattern(
            tip, count=_count, spacing=_spacing, plane=Plane.XZ,
            reversed=_reversed,
        )
