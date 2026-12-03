"""HUB75 Center Coupler — locally centered, directly authored native features.

Small/Medium/Large share one symbolic geometry. Native configuration tables
and the optional rear reference pattern are separate qualification work.
"""

from forge import (
    ArcBy,
    ArcTo,
    Axis,
    Cylinder,
    Close,
    Faces,
    Hole,
    LineTo,
    Loft,
    Path2D,
    Plane,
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
_tip_rise_mm = _outer_r_mm - wall_mm + _g_mm
_tip_mm = cadmath.sqrt(
    _tip_run_mm * _tip_run_mm - _tip_rise_mm * _tip_rise_mm
)
_end_mm = _edge_mm + _tip_mm
_tx_mm = _edge_mm + _tip_mm * _outer_r_mm / (_outer_r_mm - _g_mm)
_tz_mm = _oz_mm + (_gz_mm - _oz_mm) * _outer_r_mm / (_outer_r_mm - _g_mm)
_ux_mm = _ox_mm + (_gx_mm - _ox_mm) * _outer_r_mm / (_outer_r_mm - _g_mm)

# ArcTo needs a point on each exact circle. These half-angle terms only
# translate the retained center/end arcs into Step0080's three-point API.
_c = (_outer_r_mm - wall_mm + _g_mm) / (_outer_r_mm - _g_mm)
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
clearance = Cylinder(
    r=BUSHING_RADIUS_MM + BUSHING_GAP_MM,
    h=guide_depth_mm,
    axis=Axis.Y,
).at(x=-screw_x_mm, y=guide_depth_mm / 2, z=BUSHING_Z_MM)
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
pad = Cylinder(r=PAD_RADIUS_MM, h=PAD_HEIGHT_MM, axis=Axis.Y).at(
    y=PAD_HEIGHT_MM / 2
)
pin = Cylinder(r=PIN_RADIUS_MM, h=PIN_HEIGHT_MM, axis=Axis.Y).at(
    y=PAD_HEIGHT_MM + PIN_HEIGHT_MM / 2
)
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
