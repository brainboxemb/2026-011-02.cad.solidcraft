"""Plain Edge Coupler in the Center mounting coordinate system.

One symbolic geometry for the Small, Medium and Large plain controls.
The native configuration table, panel-pin suppression and optional rear
markings are deliberately outside this first geometry qualification.
"""
import math

from forge import (
    Anchor, ArcBy, ArcTo, Axis, Box, Close, Cylinder, Direction, Hole,
    LineTo, Loft, Path2D, Plane, RoundedRectangle2D, Sketch, Start,
    Vector, cadmath,
)
from models.components.hub75_frame_coupler_center.forge.center_coupler import (
    RIB_X_MM, BAY_RADIUS_MM, OUTER_RADIUS_MM, INNER_RADIUS_MM,
    GUIDE_RADIUS_MM, GUIDE_MARGIN_MM, BUSHING_Z_MM, BUSHING_RADIUS_MM,
    BUSHING_GAP_MM, RELIEF_RADIUS_MM, RELIEF_DEPTH_MM, TUBE_RADIUS_MM,
    TUBE_GAP_MM, TUBE_DEPTH_MM, PAD_RADIUS_MM, PAD_HEIGHT_MM,
    PIN_RADIUS_MM, PIN_HEIGHT_MM, SEAM_WIDTH_MM, TAPER_LENGTH_MM,
    TAPER_INSET_MM, KEY_END_RADIUS_MM, SEAM_OVERLAP_MM, SOURCE_RED,
)

from models.components.hub75_frame_coupler_edge_plain.forge.reference_features import (
    cut_reference_marks, cut_edge_reference_holes,
)

EDGE_END_REAR_MM = 1.395
EDGE_END_INNER_MM = 10.8852578125
EDGE_SCREW_IN_MM = 8
CLEARANCE_SPAN_MM = 100
DIAGONAL = math.sqrt(0.5)


class EdgeGeometry:
    """T-shaped panel edge with two mounting seats and exact native lofts."""

    size_mm = 80
    wall_mm = 4
    base_depth_mm = 3
    guide_depth_mm = 6
    fit_mm = 0.25
    screw_d_mm = 3.4
    screw_x_mm = 8
    key_height_mm = 4
    reference_pattern = False
    _feature_prefix = ""  # Temporary #435 diagnostic only

    def build(self):
        half = self.size_mm / 2
        inside_x = RIB_X_MM + self.fit_mm
        inside_top = self.fit_mm - EDGE_END_REAR_MM
        inside_bottom = -EDGE_END_INNER_MM - self.fit_mm
        arm_x = inside_x + self.wall_mm
        top = inside_top + self.wall_mm
        bottom = inside_bottom - self.wall_mm
        # The stock half-width is always greater than the half-height:
        # RIB_X_MM > (EDGE_END_INNER_MM - EDGE_END_REAR_MM) / 2.
        # Cancel the common fit and wall terms without freezing either.
        outer = cadmath.min(
            OUTER_RADIUS_MM,
            (EDGE_END_INNER_MM - EDGE_END_REAR_MM) / 2
            + self.fit_mm + self.wall_mm - 0.01,
        )
        inner = cadmath.min(
            INNER_RADIUS_MM,
            cadmath.min(half-arm_x, half-cadmath.max(cadmath.abs(top), cadmath.abs(bottom)))-0.01,
        )
        with Sketch(self._feature_prefix+"Rounded stock", plane=Plane.XZ, offset=self.base_depth_mm) as stock:
            right = Path2D(_stock_half(half, arm_x, top, bottom, outer, inner))
            stock.mirror(right, Axis.Y)
        stock_body = stock.extrude(
            self.base_depth_mm + self.guide_depth_mm,
            dir=Direction.NEGATIVE, name=self._feature_prefix+"Edge",
        )
        # Remove the outward arm above the panel edge.
        clip = Box(self.size_mm+2, self.base_depth_mm+self.guide_depth_mm+2,
                   half-top, anchor=Anchor.BOTTOM).at(
                       y=(self.guide_depth_mm-self.base_depth_mm)/2, z=top+1)
        body = stock_body - clip
        support_z = -EDGE_SCREW_IN_MM - BUSHING_Z_MM
        support = Cylinder(
            r=BUSHING_RADIUS_MM+BUSHING_GAP_MM+self.wall_mm,
            h=self.base_depth_mm+self.guide_depth_mm,
            axis=Axis.Y, anchor=Anchor.FRONT,
        )
        for sign in (-1, 1):
            body = body + support.at(x=sign*self.screw_x_mm, y=-self.base_depth_mm, z=support_z)
        body = body - self._rib_clearance(inside_x, inside_top, inside_bottom)
        body = self._mounting_features(body, support_z)
        body = self._rounded_ends(body, stock_body, half, outer, inside_x, inside_top, inside_bottom)
        body = body + self._seam_guide()
        if self.reference_pattern:
            body = cut_reference_marks(body, stock_body.front, self.base_depth_mm, (
                (Axis.X, -1, 10), (Axis.X, 1, 10),
                (Axis.Y, -1, 10), (Axis.Y, 1, 2),
            ), prefix=self._feature_prefix)
            body = cut_edge_reference_holes(
                body, self.size_mm, self.base_depth_mm, arm_x, -bottom,
            )
        body = self._tube_interface(body)
        return body.with_appearance(SOURCE_RED)

    def _tube_interface(self, body):
        return body

    def _rib_clearance(self, inside_x, inside_top, inside_bottom):
        depth = self.guide_depth_mm + GUIDE_MARGIN_MM
        radius = BAY_RADIUS_MM - self.fit_mm
        taper = 0.1 * cadmath.min(depth, TAPER_LENGTH_MM)
        with Sketch(self._feature_prefix+"Rib clearance foot", plane=Plane.XZ) as foot:
            Path2D(_rib_path(inside_x, inside_top, inside_bottom, radius))
        with Sketch(self._feature_prefix+"Rib clearance tip", plane=Plane.XZ, offset=-depth) as tip:
            Path2D(_rib_path(inside_x, inside_top+taper, inside_bottom, radius))
        return Loft([foot, tip])

    def _mounting_features(self, body, support_z):
        clearance = Cylinder(r=BUSHING_RADIUS_MM+BUSHING_GAP_MM,
                             h=self.guide_depth_mm+GUIDE_MARGIN_MM,
                             axis=Axis.Y, anchor=Anchor.FRONT)
        mount = (
            # Native Hole measures from the material entry face, not the
            # source revolve's 0.025 mm air-side extension.
            Hole(r=TUBE_RADIUS_MM+TUBE_GAP_MM, depth=TUBE_DEPTH_MM,
                 direction=Vector(0, -1, 0)).at(0, 0, 0)
            + Hole(d=self.screw_d_mm+2*RELIEF_RADIUS_MM, depth=RELIEF_DEPTH_MM,
                   direction=Vector(0, 1, 0)).at(0, -self.base_depth_mm, 0)
            + Hole(d=self.screw_d_mm, depth=self.base_depth_mm-TUBE_DEPTH_MM,
                   direction=Vector(0, -1, 0)).at(0, -TUBE_DEPTH_MM, 0)
        )
        locator = (
            Cylinder(r=PAD_RADIUS_MM, h=PAD_HEIGHT_MM+GUIDE_MARGIN_MM,
                     axis=Axis.Y, anchor=Anchor.FRONT).at(y=-GUIDE_MARGIN_MM)
            + Cylinder(r=PIN_RADIUS_MM, h=PIN_HEIGHT_MM,
                       axis=Axis.Y, anchor=Anchor.FRONT).at(y=PAD_HEIGHT_MM)
        )
        for sign in (-1, 1):
            body = body - clearance.at(x=sign*self.screw_x_mm, z=support_z)
        for sign in (-1, 1):
            # Relative placement preserves the coaxial depth offsets.
            body = body + mount.copy().move(x=sign*self.screw_x_mm, z=-EDGE_SCREW_IN_MM)
            placed = locator.copy() if sign < 0 else locator
            body = body + placed.move(x=sign*self.screw_x_mm, z=support_z)
        return body

    def _rounded_ends(self, body, stock_body, half, outer, inside_x, inside_top, inside_bottom):
        """Cut six exact tangent wedges in one applied native extrusion."""
        radius = cadmath.min(GUIDE_RADIUS_MM, self.wall_mm/2-GUIDE_MARGIN_MM)
        # Historical stock back datum is at +guide_depth in Y. Its local
        # vertical axis is -Z; cut inward to Y=0, not through the rear base.
        # This is the same interval as source feature 138, traversed in reverse.
        with Sketch(self._feature_prefix+"Rounded guide ends", plane=stock_body.back) as ends:
            for frame in (
                lambda s, t: (s, -(inside_bottom-t)),
                lambda s, t: (inside_x+t, s),
                lambda s, t: (s, -(inside_top+t)),
            ):
                right = Path2D(_tip_cut(half, self.wall_mm, outer, radius, frame))
                ends.mirror(right, Axis.Y)
        return body - ends.extrude(self.guide_depth_mm, dir=Direction.NEGATIVE)

    def _seam_guide(self):
        half = self.size_mm/2
        width = SEAM_WIDTH_MM-2*self.fit_mm
        taper = 2*TAPER_INSET_MM*cadmath.min(self.key_height_mm, TAPER_LENGTH_MM)/TAPER_LENGTH_MM
        tip_width = width-taper
        with Sketch(self._feature_prefix+"Seam foot", plane=Plane.XZ, offset=SEAM_OVERLAP_MM) as foot:
            RoundedRectangle2D(width, half, radius=cadmath.min(KEY_END_RADIUS_MM, width/2-0.01)).move(y=-half/2)
        with Sketch(self._feature_prefix+"Seam tip", plane=Plane.XZ, offset=-self.key_height_mm-SEAM_OVERLAP_MM) as tip:
            RoundedRectangle2D(tip_width, half, radius=cadmath.min(KEY_END_RADIUS_MM, tip_width/2-0.01)).move(y=-half/2)
        return Loft([foot, tip])


def _stock_half(half, arm, top, bottom, outer, inner):
    """Right half of the source's asymmetric rounded cross."""
    d, q = DIAGONAL, 1-DIAGONAL
    r, i = outer, inner
    return [
        Start(0, half), LineTo(arm-r, half),
        ArcBy(through=(d*r, -q*r), end=(r, -r)),
        LineTo(arm, top+i),
        ArcBy(through=(q*i, -d*i), end=(i, -i)),
        LineTo(half-r, top),
        ArcBy(through=(d*r, -q*r), end=(r, -r)),
        LineTo(half, bottom+r),
        ArcBy(through=(-q*r, -d*r), end=(-r, -r)),
        LineTo(arm+i, bottom),
        ArcBy(through=(-d*i, -q*i), end=(-i, -i)),
        LineTo(arm, -half+r),
        ArcBy(through=(-q*r, -d*r), end=(-r, -r)),
        LineTo(0, -half), Close(),
    ]


def _rib_path(inside_x, top, bottom, r):
    d, q = DIAGONAL, 1-DIAGONAL
    extent = CLEARANCE_SPAN_MM
    return [
        Start(-extent, top), LineTo(extent, top),
        LineTo(extent, bottom), LineTo(inside_x+r, bottom),
        ArcBy(through=(-d*r, -q*r), end=(-r, -r)),
        LineTo(inside_x, -extent), LineTo(-inside_x, -extent),
        LineTo(-inside_x, bottom-r),
        ArcBy(through=(-q*r, d*r), end=(-r, r)),
        LineTo(-extent, bottom), Close(),
    ]


def _tip_cut(half, wall, outer, radius, frame):
    """Two tangent circles using dimensionless directions and exact arc points."""
    u = half - outer
    center_distance = outer - radius
    cos_theta = (outer - wall + radius) / center_distance
    sin_theta = cadmath.sqrt(1 - cos_theta * cos_theta)
    cos_start = (outer - wall) / outer
    sin_start = cadmath.sqrt(1 - cos_start * cos_start)
    run = center_distance * sin_theta
    a = (u + run, 0)
    b = (u + outer * sin_start, 0)
    c = (u + outer * sin_theta, wall - outer + outer * cos_theta)
    # Normalize the sum of two unit radial directions, not lengths.
    dx = sin_start + sin_theta
    dy = cos_start + cos_theta
    # Both radial directions have unit length, so |a+b|² = 2+2(a·b).
    # Avoid duplicating the expanded expressions unnecessarily.
    norm = cadmath.sqrt(2 + 2 * (sin_start * sin_theta + cos_start * cos_theta))
    outer_mid = (u + outer * (dx / norm),
                 wall - outer + outer * (dy / norm))
    tip_mid = (u + run + radius * cadmath.sqrt((1 + cos_theta) / 2),
               radius - radius * cadmath.sqrt((1 - cos_theta) / 2))
    return [
        Start(*frame(*a)), LineTo(*frame(*b)),
        ArcTo(through=frame(*outer_mid), end=frame(*c)),
        ArcTo(through=frame(*tip_mid), end=frame(*a)), Close(),
    ]

