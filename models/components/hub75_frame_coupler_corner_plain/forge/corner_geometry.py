"""Exact plain Corner geometry shared by both handed variants."""
import math

from forge import (
    Anchor, ArcBy, ArcTo, Axis, Close, Cylinder, Direction, Hole,
    LineTo, Loft, Path2D, Plane, Sketch, Start, Vector, cadmath,
)
from models.components.hub75_frame_coupler_center.forge.center_coupler import (
    RIB_X_MM, BAY_RADIUS_MM, OUTER_RADIUS_MM, INNER_RADIUS_MM,
    GUIDE_MARGIN_MM, BUSHING_Z_MM, BUSHING_RADIUS_MM, BUSHING_GAP_MM,
    RELIEF_RADIUS_MM, RELIEF_DEPTH_MM, TUBE_RADIUS_MM, TUBE_GAP_MM,
    TUBE_DEPTH_MM, PAD_RADIUS_MM, PAD_HEIGHT_MM, PIN_RADIUS_MM,
    PIN_HEIGHT_MM, SEAM_WIDTH_MM, TAPER_LENGTH_MM, SOURCE_RED,
)
from models.components.hub75_frame_coupler_edge_plain.forge.edge_geometry import (
    EDGE_END_REAR_MM, EDGE_END_INNER_MM, EDGE_SCREW_IN_MM,
)

from models.components.hub75_frame_coupler_edge_plain.forge.reference_features import (
    cut_reference_marks, cut_corner_reference_holes,
)

CORNER_OUT_MM = 19.5
CLEARANCE_SPAN_MM = 100
DIAGONAL = math.sqrt(0.5)


class CornerGeometry:
    size_mm = 80
    wall_mm = 4
    base_depth_mm = 3
    guide_depth_mm = 6
    fit_mm = 0.25
    screw_d_mm = 3.4
    screw_x_mm = 8
    right = False
    reference_pattern = False
    _feature_prefix = ""  # Temporary #435 diagnostic only

    def build(self):
        half = self.size_mm / 2
        inside_x = RIB_X_MM + self.fit_mm
        inside_top = self.fit_mm - EDGE_END_REAR_MM
        inside_bottom = -EDGE_END_INNER_MM - self.fit_mm
        arm_x = inside_x + self.wall_mm
        outside_x = SEAM_WIDTH_MM/2 - self.fit_mm - self.wall_mm
        top = inside_top + self.wall_mm
        bottom = inside_bottom - self.wall_mm
        r = cadmath.min(OUTER_RADIUS_MM,
                        cadmath.min((arm_x-outside_x)/2, (top-bottom)/2)-0.01)
        i = cadmath.min(INNER_RADIUS_MM,
                        cadmath.min(cadmath.min(half-arm_x, CORNER_OUT_MM+outside_x),
                                    cadmath.min(CORNER_OUT_MM-top, half+bottom))-0.01)
        with Sketch(self._feature_prefix+"Rounded Corner stock", plane=Plane.XZ, offset=self.base_depth_mm) as stock:
            Path2D(_stock(half, outside_x, arm_x, top, bottom, r, i))
        stock_body = stock.extrude(self.base_depth_mm+self.guide_depth_mm,
                             dir=Direction.NEGATIVE, name=self._feature_prefix+"Corner")
        body = stock_body
        support_z = -EDGE_SCREW_IN_MM-BUSHING_Z_MM
        support = Cylinder(r=BUSHING_RADIUS_MM+BUSHING_GAP_MM+self.wall_mm,
                           h=self.base_depth_mm+self.guide_depth_mm,
                           axis=Axis.Y, anchor=Anchor.FRONT)
        body = body + support.at(x=self.screw_x_mm, y=-self.base_depth_mm, z=support_z)
        body = body - self._rib_clearance(inside_x, inside_top, inside_bottom)
        body = self._mounting_features(body, support_z)
        if self.reference_pattern:
            body = cut_reference_marks(body, stock_body.front, self.base_depth_mm, (
                (Axis.X, -1, 4), (Axis.X, 1, 10),
                (Axis.Y, -1, 10), (Axis.Y, 1, 4),
            ), prefix=self._feature_prefix)
            body = cut_corner_reference_holes(
                body, self.size_mm, self.base_depth_mm, arm_x, -bottom,
            )
        body = self._tube_interface(body)
        if self.right:
            body = body.mirror(Plane.YZ)
        return body.with_appearance(SOURCE_RED)

    def _tube_interface(self, body):
        return body

    def _rib_clearance(self, inside_x, top, bottom):
        depth = self.guide_depth_mm+GUIDE_MARGIN_MM
        taper = 0.1*cadmath.min(depth, TAPER_LENGTH_MM)
        seam = SEAM_WIDTH_MM/2-self.fit_mm
        r = BAY_RADIUS_MM-self.fit_mm
        with Sketch(self._feature_prefix+"Corner clearance foot", plane=Plane.XZ) as foot:
            Path2D(_relief(seam, inside_x, top, bottom, r))
        with Sketch(self._feature_prefix+"Corner clearance tip", plane=Plane.XZ, offset=-depth) as tip:
            Path2D(_relief(seam-taper, inside_x, top+taper, bottom, r))
        return Loft([foot, tip])

    def _mounting_features(self, body, support_z):
        clearance = Cylinder(r=BUSHING_RADIUS_MM+BUSHING_GAP_MM,
                             h=self.guide_depth_mm+GUIDE_MARGIN_MM,
                             axis=Axis.Y, anchor=Anchor.FRONT)
        body = body - clearance.at(x=self.screw_x_mm, z=support_z)
        mount = (
            Hole(r=TUBE_RADIUS_MM+TUBE_GAP_MM, depth=TUBE_DEPTH_MM,
                 direction=Vector(0, -1, 0)).at(0, 0, 0)
            + Hole(d=self.screw_d_mm+2*RELIEF_RADIUS_MM, depth=RELIEF_DEPTH_MM,
                   direction=Vector(0, 1, 0)).at(0, -self.base_depth_mm, 0)
            + Hole(d=self.screw_d_mm, depth=self.base_depth_mm-TUBE_DEPTH_MM,
                   direction=Vector(0, -1, 0)).at(0, -TUBE_DEPTH_MM, 0)
        )
        body = body + mount.move(x=self.screw_x_mm, z=-EDGE_SCREW_IN_MM)
        locator = (
            Cylinder(r=PAD_RADIUS_MM, h=PAD_HEIGHT_MM+GUIDE_MARGIN_MM,
                     axis=Axis.Y, anchor=Anchor.FRONT).at(y=-GUIDE_MARGIN_MM)
            + Cylinder(r=PIN_RADIUS_MM, h=PIN_HEIGHT_MM,
                       axis=Axis.Y, anchor=Anchor.FRONT).at(y=PAD_HEIGHT_MM)
        )
        return body + locator.move(x=self.screw_x_mm, z=support_z)


def _stock(half, a, b, top, bottom, r, i):
    """Twelve orthogonal corners with exact tangent quarter-circle arcs.

    Use the fixed edge directions, never numeric evaluation of symbolic
    coordinates. Each corner arc starts/ends at the tangent points and
    its through point is the 45-degree point on the circle.
    """
    out = CORNER_OUT_MM
    vertices = (
        (a, out, r), (b, out, r), (b, top, i),
        (half, top, r), (half, bottom, r), (b, bottom, i),
        (b, -half, r), (a, -half, r), (a, bottom, i),
        (-out, bottom, r), (-out, top, r), (a, top, i),
    )
    east, west, up, down = (1, 0), (-1, 0), (0, 1), (0, -1)
    directions = (east, down, east, down, west, down,
                  west, up, west, up, east, up)
    q = 1-DIAGONAL
    elements = []
    for index, (x, z, radius) in enumerate(vertices):
        dx, dz = directions[index-1]
        ex, ez = directions[index]
        start = (x-dx*radius, z-dz*radius)
        through = (x+(ex-dx)*q*radius, z+(ez-dz)*q*radius)
        end = (x+ex*radius, z+ez*radius)
        elements.append(Start(*start) if index == 0 else LineTo(*start))
        elements.append(ArcTo(through=through, end=end))
    return [*elements, Close()]


def _relief(seam, inside_x, top, bottom, r):
    d, q = DIAGONAL, 1-DIAGONAL
    span = CLEARANCE_SPAN_MM
    return [
        Start(seam, top), LineTo(span, top), LineTo(span, bottom),
        LineTo(inside_x+r, bottom),
        ArcBy(through=(-d*r, -q*r), end=(-r, -r)),
        LineTo(inside_x, -span), LineTo(seam, -span), Close(),
    ]
