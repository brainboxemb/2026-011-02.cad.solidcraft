"""HUB75 Center Coupler — retained source features 65–81.

The optional reference ticks and tapered holes are not part of this baseline.
Dimensions are in mm. The three size rows share the same associative model.
"""

from forge import (
    ArcBy,
    ArcTo,
    Axis,
    AxisLine,
    Circle2D,
    Close,
    Direction,
    LineTo,
    Loft,
    Path2D,
    Plane,
    Polygon2D,
    RoundedRectangle2D,
    Sketch,
    Start,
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
OVERLAP_MM = 0.05

_half_mm = size_mm / 2
_cross_x_mm = RIB_X_MM + fit_mm + wall_mm
_cross_z_mm = RIB_Z_MM + fit_mm + wall_mm
_outer_r_mm = cadmath.min(OUTER_RADIUS_MM, cadmath.min(_cross_x_mm, _cross_z_mm) - 0.01)
_inner_r_mm = cadmath.min(
    INNER_RADIUS_MM,
    _half_mm - cadmath.max(_cross_x_mm, _cross_z_mm) - 0.01,
)


def rounded_cross(half_mm, x_mm, z_mm, outer_mm, inner_mm):
    """Trace the twelve retained tangent corners in local XZ.

    Use exact quarter arcs, not a sampled polygon. On the 60 mm source
    row adjacent theoretical fillet setbacks overlap by 0.8765625 mm;
    ordinary polygon corner fillets would change that retained contour.
    """
    s = 0.7071067811865476
    q = 1 - s
    r = outer_mm
    t = inner_mm
    return Path2D(
        [
            Start(-x_mm, half_mm - r),
            ArcBy(through=(q * r, s * r), end=(r, r)),
            LineTo(x_mm - r, half_mm),
            ArcBy(through=(s * r, -q * r), end=(r, -r)),
            LineTo(x_mm, z_mm + t),
            ArcBy(through=(q * t, -s * t), end=(t, -t)),
            LineTo(half_mm - r, z_mm),
            ArcBy(through=(s * r, -q * r), end=(r, -r)),
            LineTo(half_mm, -z_mm + r),
            ArcBy(through=(-q * r, -s * r), end=(-r, -r)),
            LineTo(x_mm + t, -z_mm),
            ArcBy(through=(-s * t, -q * t), end=(-t, -t)),
            LineTo(x_mm, -half_mm + r),
            ArcBy(through=(-q * r, -s * r), end=(-r, -r)),
            LineTo(-x_mm + r, -half_mm),
            ArcBy(through=(-s * r, q * r), end=(-r, r)),
            LineTo(-x_mm, -z_mm - t),
            ArcBy(through=(-q * t, s * t), end=(-t, t)),
            LineTo(-half_mm + r, -z_mm),
            ArcBy(through=(-s * r, q * r), end=(-r, r)),
            LineTo(-half_mm, z_mm - r),
            ArcBy(through=(q * r, s * r), end=(r, r)),
            LineTo(-x_mm - t, z_mm),
            ArcBy(through=(s * t, q * t), end=(t, t)),
            Close(),
        ]
    )


def guide_profile(half_mm, x_mm, z_mm, outer_mm, inner_mm):
    """One curved guide quadrant; the sketch mirrors the other three."""
    ix_mm = RIB_X_MM + fit_mm
    iz_mm = RIB_Z_MM + fit_mm
    jx_mm = RIB_X_MM + BAY_RADIUS_MM
    jz_mm = RIB_Z_MM + BAY_RADIUS_MM
    bay_mm = BAY_RADIUS_MM - fit_mm
    g_mm = cadmath.min(GUIDE_RADIUS_MM, wall_mm / 2 - OVERLAP_MM)
    edge_mm = half_mm - outer_mm
    ox_mm = x_mm - outer_mm
    oz_mm = z_mm - outer_mm
    gx_mm = ix_mm + g_mm
    gz_mm = iz_mm + g_mm
    # Tangent direction of the end rounding, and its half-angle bisectors.
    cos_ratio = (outer_mm - wall_mm + g_mm) / (outer_mm - g_mm)
    sin_ratio = cadmath.sqrt(1 - cos_ratio * cos_ratio)
    half_sin = cadmath.sqrt((1 - cos_ratio) / 2)
    half_cos = cadmath.sqrt((1 + cos_ratio) / 2)
    end_mm = edge_mm + (outer_mm - g_mm) * sin_ratio
    tx_mm = edge_mm + outer_mm * sin_ratio
    tz_mm = oz_mm + outer_mm * cos_ratio
    ux_mm = ox_mm + outer_mm * cos_ratio

    s = 0.7071067811865476
    return Path2D(
        [
            Start(-end_mm, -iz_mm),
            ArcTo(
                through=(-end_mm - g_mm * half_cos, -gz_mm + g_mm * half_sin),
                end=(-tx_mm, -tz_mm),
            ),
            ArcTo(
                through=(-edge_mm - outer_mm * half_sin, -oz_mm - outer_mm * half_cos),
                end=(-edge_mm, -z_mm),
            ),
            LineTo(-x_mm - inner_mm, -z_mm),
            ArcTo(
                through=(-x_mm - inner_mm * (1 - s), -z_mm - inner_mm * (1 - s)),
                end=(-x_mm, -z_mm - inner_mm),
            ),
            LineTo(-x_mm, -edge_mm),
            ArcTo(
                through=(-ox_mm - outer_mm * half_cos, -edge_mm - outer_mm * half_sin),
                end=(-ux_mm, -tx_mm),
            ),
            ArcTo(
                through=(-gx_mm + g_mm * half_sin, -end_mm - g_mm * half_cos),
                end=(-ix_mm, -end_mm),
            ),
            LineTo(-ix_mm, -jz_mm),
            ArcTo(
                through=(-jx_mm + bay_mm * s, -jz_mm + bay_mm * s),
                end=(-jx_mm, -iz_mm),
            ),
            Close(),
        ]
    )


with Sketch("Rounded cross base", plane=Plane.XZ) as sketch:
    rounded_cross(_half_mm, _cross_x_mm, _cross_z_mm, _outer_r_mm, _inner_r_mm)
body = sketch.extrude(base_depth_mm, name="Center")

with Sketch("Guide quadrants", plane=Plane.XZ, offset=OVERLAP_MM) as sketch:
    seed = guide_profile(_half_mm, _cross_x_mm, _cross_z_mm, _outer_r_mm, _inner_r_mm)
    left = sketch.mirror(seed, Axis.Y)
    sketch.mirror(seed, Axis.X)
    sketch.mirror(left, Axis.X)
body = body + sketch.extrude(guide_depth_mm + OVERLAP_MM, dir=Direction.NEGATIVE)

# Two circular bushing clearances.
with Sketch(
    "Bushing clearance", plane=Plane.XZ, offset=-guide_depth_mm - OVERLAP_MM
) as sketch:
    Circle2D(r=BUSHING_RADIUS_MM + BUSHING_GAP_MM).move(x=-screw_x_mm, y=BUSHING_Z_MM)
clearance = sketch.extrude(guide_depth_mm + OVERLAP_MM)
body = (body - clearance).circular_pattern(clearance, count=2, axis=Axis.Y)

# One stepped screw seat, repeated on the other side.
_bore_r_mm = screw_d_mm / 2
_seat_r_mm = TUBE_RADIUS_MM + TUBE_GAP_MM
with Sketch("Mounting half section") as sketch:
    Polygon2D(
        [
            (0, -base_depth_mm - 0.1),
            (_bore_r_mm + RELIEF_RADIUS_MM, -base_depth_mm - 0.1),
            (_bore_r_mm + RELIEF_RADIUS_MM, -base_depth_mm + RELIEF_DEPTH_MM),
            (_bore_r_mm, -base_depth_mm + RELIEF_DEPTH_MM),
            (_bore_r_mm, -TUBE_DEPTH_MM),
            (_seat_r_mm, -TUBE_DEPTH_MM),
            (_seat_r_mm, 0.025),
            (0, 0.025),
        ]
    ).move(x=-screw_x_mm)
mount = sketch.revolve(axis=AxisLine(Axis.Y, origin=(-screw_x_mm, 0, 0)))
body = (body - mount).linear_pattern(mount, count=2, spacing=2 * screw_x_mm)

# One locator pin and foot, repeated diagonally.
with Sketch("Locator half section", offset=BUSHING_Z_MM) as sketch:
    Polygon2D(
        [
            (0, -OVERLAP_MM),
            (PAD_RADIUS_MM, -OVERLAP_MM),
            (PAD_RADIUS_MM, PAD_HEIGHT_MM),
            (PIN_RADIUS_MM, PAD_HEIGHT_MM),
            (PIN_RADIUS_MM, PAD_HEIGHT_MM + PIN_HEIGHT_MM),
            (0, PAD_HEIGHT_MM + PIN_HEIGHT_MM),
        ]
    ).move(x=-screw_x_mm)
locator = sketch.revolve(axis=AxisLine(Axis.Y, origin=(-screw_x_mm, 0, BUSHING_Z_MM)))
body = (body + locator).circular_pattern(locator, count=2, axis=Axis.Y)

# Exact two-section rounded seam guide.
_key_width_mm = SEAM_WIDTH_MM - 2 * fit_mm
_taper_ratio = cadmath.min(key_height_mm, TAPER_LENGTH_MM) / TAPER_LENGTH_MM
_tip_width_mm = _key_width_mm - 2 * TAPER_INSET_MM * _taper_ratio
with Sketch("Seam foot", plane=Plane.XZ, offset=OVERLAP_MM) as foot:
    RoundedRectangle2D(
        _key_width_mm,
        size_mm,
        radius=cadmath.min(KEY_END_RADIUS_MM, _key_width_mm / 2 - 0.01),
    )
with Sketch("Seam tip", plane=Plane.XZ, offset=-key_height_mm - OVERLAP_MM) as tip:
    RoundedRectangle2D(
        _tip_width_mm,
        size_mm,
        radius=cadmath.min(KEY_END_RADIUS_MM, _tip_width_mm / 2 - 0.01),
    )
body = body + Loft([foot, tip])
