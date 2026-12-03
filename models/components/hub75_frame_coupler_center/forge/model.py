"""HUB75 Center Coupler — locally centered, directly authored native features.

Small/Medium/Large share one symbolic geometry. Native configuration tables
are separate future qualification work.
"""

from forge import (
    Anchor,
    ArcBy,
    ArcTo,
    Axis,
    AxisLine,
    Circle2D,
    Close,
    Cylinder,
    Direction,
    Faces,
    Hole,
    LineTo,
    Loft,
    Path2D,
    Plane,
    Polygon2D,
    Rectangle2D,
    RoundedRectangle2D,
    Sketch,
    Start,
    Vector,
    cadmath,
)

size_mm = 80
wall_mm = 4
base_depth_mm = 3
guide_depth_mm = 6
fit_mm = 0.25
screw_d_mm = 3.4
screw_x_mm = 8
key_height_mm = 4

RIB_X_MM = 12.6265625
RIB_Z_MM = 9.9909375
BAY_RADIUS_MM = 4.990625
OUTER_RADIUS_MM = 6
INNER_RADIUS_MM = 10
GUIDE_RADIUS_MM = 1.5
BUSHING_Z_MM = 11
BUSHING_RADIUS_MM = 7
BUSHING_GAP_MM = 0.45
RELIEF_RADIUS_MM = 0.4
RELIEF_DEPTH_MM = 0.2
TUBE_RADIUS_MM = 4.25
TUBE_GAP_MM = 0.45
TUBE_DEPTH_MM = 0.9
PAD_RADIUS_MM = 4.7
PAD_HEIGHT_MM = 2.4
PIN_RADIUS_MM = 1.05
PIN_HEIGHT_MM = 2
SEAM_WIDTH_MM = 2.8
TAPER_LENGTH_MM = 12.5
TAPER_INSET_MM = 1.25
KEY_END_RADIUS_MM = 1
GUIDE_MARGIN_MM = 0.05
SEAM_OVERLAP_MM = 0.05

_half_mm = size_mm / 2
_cross_x_mm = RIB_X_MM + fit_mm + wall_mm
_cross_z_mm = RIB_Z_MM + fit_mm + wall_mm
_outer_r_mm = cadmath.min(OUTER_RADIUS_MM, cadmath.min(_cross_x_mm, _cross_z_mm) - 0.01)
_inner_r_mm = cadmath.min(
    INNER_RADIUS_MM,
    _half_mm - cadmath.max(_cross_x_mm, _cross_z_mm) - 0.01,
)


S = 0.7071067811865476
Q = 1 - S

with Sketch("Rounded cross base", plane=Plane.XZ) as sketch:
    quadrant = Path2D([
        Start(0, 0),
        LineTo(0, _half_mm),
        LineTo(_cross_x_mm - _outer_r_mm, _half_mm),
        ArcBy(through=(S * _outer_r_mm, -Q * _outer_r_mm), end=(_outer_r_mm, -_outer_r_mm)),
        LineTo(_cross_x_mm, _cross_z_mm + _inner_r_mm),
        ArcBy(through=(Q * _inner_r_mm, -S * _inner_r_mm), end=(_inner_r_mm, -_inner_r_mm)),
        LineTo(_half_mm - _outer_r_mm, _cross_z_mm),
        ArcBy(through=(S * _outer_r_mm, -Q * _outer_r_mm), end=(_outer_r_mm, -_outer_r_mm)),
        LineTo(_half_mm, 0),
        Close(),
    ])
    left = sketch.mirror(quadrant, Axis.Y)
    sketch.mirror(quadrant, Axis.X)
    sketch.mirror(left, Axis.X)

body = sketch.extrude(base_depth_mm, name="Center")

# The original tangent guide contour, authored once and mirrored.
_ix_mm = RIB_X_MM + fit_mm
_iz_mm = RIB_Z_MM + fit_mm
_jx_mm = RIB_X_MM + BAY_RADIUS_MM
_jz_mm = RIB_Z_MM + BAY_RADIUS_MM
_bay_mm = BAY_RADIUS_MM - fit_mm
_g_mm = cadmath.min(GUIDE_RADIUS_MM, wall_mm / 2 - GUIDE_MARGIN_MM)
_edge_mm = _half_mm - _outer_r_mm
_ox_mm = _cross_x_mm - _outer_r_mm
_oz_mm = _cross_z_mm - _outer_r_mm
_gx_mm = _ix_mm + _g_mm
_gz_mm = _iz_mm + _g_mm

# Source mid_tip and the two tangent transitions at the arm ends.
_tip_run_mm = _outer_r_mm - _g_mm
_c = (_outer_r_mm - wall_mm + _g_mm) / _tip_run_mm
_s = cadmath.sqrt(1 - _c * _c)
_end_mm = _edge_mm + _tip_run_mm * _s
_tx_mm = _edge_mm + _outer_r_mm * _s
_tz_mm = _oz_mm + _outer_r_mm * _c
_ux_mm = _ox_mm + _outer_r_mm * _c

# ArcTo needs a point on each exact circle. These half-angle terms only
# translate the retained center/end arcs into Step0080's three-point API.
_hs = cadmath.sqrt((1 - _c) / 2)
_hc = cadmath.sqrt((1 + _c) / 2)

with Sketch("Guides", plane=body.face(Faces.BACK)) as sketch:
    guide = Path2D([
        Start(-_end_mm, -_iz_mm),
        ArcTo(
            through=(-_end_mm - _g_mm * _hc, -_gz_mm + _g_mm * _hs),
            end=(-_tx_mm, -_tz_mm),
        ),
        ArcTo(
            through=(-_edge_mm - _outer_r_mm * _hs, -_oz_mm - _outer_r_mm * _hc),
            end=(-_edge_mm, -_cross_z_mm),
        ),
        LineTo(-_cross_x_mm - _inner_r_mm, -_cross_z_mm),
        ArcTo(
            through=(-_cross_x_mm - _inner_r_mm * Q, -_cross_z_mm - _inner_r_mm * Q),
            end=(-_cross_x_mm, -_cross_z_mm - _inner_r_mm),
        ),
        LineTo(-_cross_x_mm, -_edge_mm),
        ArcTo(
            through=(-_ox_mm - _outer_r_mm * _hc, -_edge_mm - _outer_r_mm * _hs),
            end=(-_ux_mm, -_tx_mm),
        ),
        ArcTo(
            through=(-_gx_mm + _g_mm * _hs, -_end_mm - _g_mm * _hc),
            end=(-_ix_mm, -_end_mm),
        ),
        LineTo(-_ix_mm, -_jz_mm),
        ArcTo(
            through=(-_jx_mm + _bay_mm * S, -_jz_mm + _bay_mm * S),
            end=(-_jx_mm, -_iz_mm),
        ),
        Close(),
    ])
    reflected = sketch.mirror(guide, Axis.Y)
    sketch.mirror(guide, Axis.X)
    sketch.mirror(reflected, Axis.X)

body = body + sketch.extrude(guide_depth_mm)

# Guide clearance, repeated around the local Y axis.
with Sketch("Bushing clearance", plane=Plane.XZ) as sketch:
    Circle2D(r=BUSHING_RADIUS_MM + BUSHING_GAP_MM).move(
        x=-screw_x_mm, y=BUSHING_Z_MM
    )
clearance = sketch.extrude(guide_depth_mm, dir=Direction.NEGATIVE)
body = (body - clearance).circular_pattern(clearance, count=2, axis=Axis.Y)

# Three coaxial native holes form one reusable mounting seat.
mount = (
    Hole(r=TUBE_RADIUS_MM + TUBE_GAP_MM, depth=TUBE_DEPTH_MM,
         direction=Vector(0, -1, 0)).at(0, 0, 0)
    + Hole(d=screw_d_mm + 2 * RELIEF_RADIUS_MM, depth=RELIEF_DEPTH_MM,
           direction=Vector(0, 1, 0)).at(0, -base_depth_mm, 0)
    + Hole(d=screw_d_mm, depth=base_depth_mm - TUBE_DEPTH_MM,
           direction=Vector(0, -1, 0)).at(0, -TUBE_DEPTH_MM, 0)
)
body = body + mount.copy().at(-screw_x_mm, 0, 0)
body = body + mount.copy().at(screw_x_mm, 0, 0)

# One stepped locator made from two cylinders, reused at the diagonal pair.
pad = Cylinder(
    r=PAD_RADIUS_MM, h=PAD_HEIGHT_MM, axis=Axis.Y, anchor=Anchor.FRONT
)
pin = Cylinder(
    r=PIN_RADIUS_MM, h=PIN_HEIGHT_MM, axis=Axis.Y, anchor=Anchor.FRONT
).at(y=PAD_HEIGHT_MM)
locator = pad + pin
body = body + locator.copy().at(x=-screw_x_mm, z=BUSHING_Z_MM)
body = body + locator.at(x=screw_x_mm, z=-BUSHING_Z_MM)

# Exact two-section rounded seam guide.
_key_width_mm = SEAM_WIDTH_MM - 2 * fit_mm
_taper_ratio = cadmath.min(key_height_mm, TAPER_LENGTH_MM) / TAPER_LENGTH_MM
_tip_width_mm = _key_width_mm - 2 * TAPER_INSET_MM * _taper_ratio
with Sketch("Seam foot", plane=Plane.XZ, offset=SEAM_OVERLAP_MM) as foot:
    RoundedRectangle2D(
        _key_width_mm,
        size_mm,
        radius=cadmath.min(KEY_END_RADIUS_MM, _key_width_mm / 2 - 0.01),
    )
with Sketch("Seam tip", plane=Plane.XZ, offset=-key_height_mm - SEAM_OVERLAP_MM) as tip:
    RoundedRectangle2D(
        _tip_width_mm,
        size_mm,
        radius=cadmath.min(KEY_END_RADIUS_MM, _tip_width_mm / 2 - 0.01),
    )
body = body + Loft([foot, tip])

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
_lane_x_mm = cadmath.round(_cross_z_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM
_lane_z_mm = cadmath.round(_cross_x_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM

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

        # A tapered blind hole is one genuine radial section.
        with Sketch(f"Reference hole {_axis.name} {_sign:+d}", offset=_z) as sketch:
            Polygon2D([
                (0, -base_depth_mm),
                (REF_D_MM / 2, -base_depth_mm),
                (REF_D_MM / 2, -base_depth_mm + _straight_depth_mm),
                (REF_TIP_D_MM / 2, -base_depth_mm + _cut_depth_mm),
                (0, -base_depth_mm + _cut_depth_mm),
            ]).move(x=_x)
        bore = sketch.revolve(axis=AxisLine(Axis.Y, origin=(_x, 0, _z)))
        body = body - bore
        body = body.rectangular_pattern(
            bore, count=_count, spacing=_spacing, plane=Plane.XZ,
            reversed=_reversed,
        )
