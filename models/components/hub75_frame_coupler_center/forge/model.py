"""Reusable HUB75 Center Coupler, with native associative geometry.

Small/Medium/Large share one symbolic geometry. Native configuration tables
are separate future qualification work.
"""

from typing import NamedTuple

from forge import (
    ArcBy,
    ArcTo,
    Anchor,
    Axis,
    AxisLine,
    Close,
    Cylinder,
    Direction,
    Down,
    Hole,
    Left,
    LineTo,
    Loft,
    Path2D,
    Plane,
    Polygon2D,
    Rectangle2D,
    Right,
    RoundedRectangle2D,
    Sketch,
    Start,
    Up,
    Vector,
    cadmath,
    component,
)

# Fixed panel-interface dimensions from the retained SolidCraft design.
RIB_X_MM = 12.6265625
RIB_Z_MM = 9.9909375
BAY_RADIUS_MM = 4.990625

# Rounded base and tangent guide wall.
OUTER_RADIUS_MM = 6
INNER_RADIUS_MM = 10
GUIDE_RADIUS_MM = 1.5
GUIDE_MARGIN_MM = 0.05

# Mounting seats, bushings and stepped panel locators.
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

# Tapered seam guide.
SEAM_WIDTH_MM = 2.8
TAPER_LENGTH_MM = 12.5
TAPER_INSET_MM = 1.25
KEY_END_RADIUS_MM = 1
SEAM_OVERLAP_MM = 0.05

# Rear reference scale and blind-hole dimensions.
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

SOURCE_RED = "#B80D0A"


@component
class CenterCoupler:
    """Join four panel corners around the centered XZ mounting datum."""

    appearance = None
    reference_pattern = True

    # Independent editable inputs; the remaining dimensions are derived.
    size_mm = 80
    wall_mm = 4
    base_depth_mm = 3
    guide_depth_mm = 6
    fit_mm = 0.25
    screw_d_mm = 3.4
    screw_x_mm = 8
    key_height_mm = 4

    def build(self):
        """Build the base, panel interface, and rear reference details."""
        base = self._build_base()
        body = base + self._build_guides(base)
        body = self._add_mounting_features(body)
        body = body + self._build_seam_guide()
        if self.reference_pattern:
            body = self._cut_reference_marks(body, base)
            body = self._cut_reference_holes(body)
        if self.appearance is not None:
            body = body.with_appearance(self.appearance)
        return body

    def _build_base(self):
        """Extrude one rounded quadrant mirrored about both sketch axes."""
        # XZ plane: +X right, +Z up; extrusion points toward -Y.
        # One quadrant, mirrored to form the complete cross:
        #       +Z
        #        ^
        #        +----)  outer radius
        #        |    |
        #        |    (-----)  inner/outer radii
        #        O----------+--> +X
        half_size_mm = self.size_mm / 2
        arm_half_width_x_mm = RIB_X_MM + self.fit_mm + self.wall_mm
        arm_half_width_z_mm = RIB_Z_MM + self.fit_mm + self.wall_mm
        outer_radius_mm = cadmath.min(
            OUTER_RADIUS_MM,
            cadmath.min(arm_half_width_x_mm, arm_half_width_z_mm) - 0.01,
        )
        inner_radius_mm = cadmath.min(
            INNER_RADIUS_MM,
            half_size_mm - cadmath.max(arm_half_width_x_mm, arm_half_width_z_mm) - 0.01,
        )
        with Sketch("Rounded cross base", plane=Plane.XZ) as sketch:
            quadrant = Path2D(_rounded_cross_quadrant(
                half_size_mm=half_size_mm,
                arm_half_width_x_mm=arm_half_width_x_mm,
                arm_half_width_z_mm=arm_half_width_z_mm,
                outer_radius_mm=outer_radius_mm,
                inner_radius_mm=inner_radius_mm,
            ))
            left = sketch.mirror(quadrant, Axis.Y)
            sketch.mirror(quadrant, Axis.X)
            sketch.mirror(left, Axis.X)

        base = sketch.extrude(self.base_depth_mm, name="Center")
        return base

    def _build_guides(self, base):
        """Create one tangent wall contour on the original mounting face."""
        # The two arm-tip transitions share the same tangent circle geometry.
        # Local sketch frame: guide follows the outside arm edge and the
        # panel rib clearance inside it; reflect to all four quadrants.
        #        outside arm
        #       +-----------)
        #       |  wall    /
        #       +---------)  rounded inner clearance
        half_size_mm = self.size_mm / 2
        arm_half_width_x_mm = RIB_X_MM + self.fit_mm + self.wall_mm
        arm_half_width_z_mm = RIB_Z_MM + self.fit_mm + self.wall_mm
        outer_radius_mm = cadmath.min(
            OUTER_RADIUS_MM,
            cadmath.min(arm_half_width_x_mm, arm_half_width_z_mm) - 0.01,
        )
        inner_radius_mm = cadmath.min(
            INNER_RADIUS_MM,
            half_size_mm - cadmath.max(arm_half_width_x_mm, arm_half_width_z_mm) - 0.01,
        )
        with Sketch("Guides", plane=base.back) as sketch:
            guide = Path2D(_guide_wall_path(
                half_size_mm=half_size_mm,
                rib_x_mm=RIB_X_MM,
                rib_z_mm=RIB_Z_MM,
                bay_radius_mm=BAY_RADIUS_MM,
                fit_mm=self.fit_mm,
                wall_mm=self.wall_mm,
                outer_radius_mm=outer_radius_mm,
                inner_radius_mm=inner_radius_mm,
                tip_radius_mm=cadmath.min(
                    GUIDE_RADIUS_MM, self.wall_mm / 2 - GUIDE_MARGIN_MM
                ),
            ))
            reflected = sketch.mirror(guide, Axis.Y)
            sketch.mirror(guide, Axis.X)
            sketch.mirror(reflected, Axis.X)

        return sketch.extrude(self.guide_depth_mm)

    def _add_mounting_features(self, body):
        """Cut clearances, reuse mounting seats and place stepped locators."""
        # XZ view: two diagonal clearances/locators and two screw seats.
        #       locator o
        #    screw o --- O --- o screw
        #                       o locator
        # One cylindrical clearance, placed at both diagonal positions.
        clearance = Cylinder(
            r=BUSHING_RADIUS_MM + BUSHING_GAP_MM,
            h=self.guide_depth_mm, axis=Axis.Y, anchor=Anchor.FRONT,
        )
        body = body - clearance.at(x=-self.screw_x_mm, z=BUSHING_Z_MM)
        body = body - clearance.at(x=self.screw_x_mm, z=-BUSHING_Z_MM)

        # Three coaxial native holes form one reusable mounting seat.
        mount = (
            Hole(r=TUBE_RADIUS_MM + TUBE_GAP_MM, depth=TUBE_DEPTH_MM,
                 direction=Vector(0, -1, 0)).at(0, 0, 0)
            + Hole(d=self.screw_d_mm + 2 * RELIEF_RADIUS_MM, depth=RELIEF_DEPTH_MM,
                   direction=Vector(0, 1, 0)).at(0, -self.base_depth_mm, 0)
            + Hole(d=self.screw_d_mm, depth=self.base_depth_mm - TUBE_DEPTH_MM,
                   direction=Vector(0, -1, 0)).at(0, -TUBE_DEPTH_MM, 0)
        )
        body = body + mount.copy().at(-self.screw_x_mm, 0, 0)
        body = body + mount.copy().at(self.screw_x_mm, 0, 0)

        # One stepped locator made from two cylinders, reused at the diagonal pair.
        pad = Cylinder(
            r=PAD_RADIUS_MM, h=PAD_HEIGHT_MM, axis=Axis.Y, anchor=Anchor.FRONT
        )
        pin = Cylinder(
            r=PIN_RADIUS_MM, h=PIN_HEIGHT_MM, axis=Axis.Y, anchor=Anchor.FRONT
        ).at(y=PAD_HEIGHT_MM)
        locator = pad + pin
        body = body + locator.copy().at(x=-self.screw_x_mm, z=BUSHING_Z_MM)
        body = body + locator.at(x=self.screw_x_mm, z=-BUSHING_Z_MM)

        return body

    def _build_seam_guide(self):
        """Join two rounded cross-sections as an exact tapered loft."""
        # Side view (+Y upwards): narrow tip, wide foot at panel datum.
        #        +---+
        #       /     \
        #   ---+-------+--- Y=0
        # Exact two-section rounded seam guide.
        foot_width_mm = SEAM_WIDTH_MM - 2 * self.fit_mm
        taper_ratio = cadmath.min(self.key_height_mm, TAPER_LENGTH_MM) / TAPER_LENGTH_MM
        tip_width_mm = foot_width_mm - 2 * TAPER_INSET_MM * taper_ratio
        with Sketch("Seam foot", plane=Plane.XZ, offset=SEAM_OVERLAP_MM) as foot:
            RoundedRectangle2D(
                foot_width_mm,
                self.size_mm,
                radius=cadmath.min(KEY_END_RADIUS_MM, foot_width_mm / 2 - 0.01),
            )
        with Sketch("Seam tip", plane=Plane.XZ, offset=-self.key_height_mm - SEAM_OVERLAP_MM) as tip:
            RoundedRectangle2D(
                tip_width_mm,
                self.size_mm,
                radius=cadmath.min(KEY_END_RADIUS_MM, tip_width_mm / 2 - 0.01),
            )
        return Loft([foot, tip])

    def _cut_reference_marks(self, body, base):
        """Engrave the center cross and alternating native tick patterns."""
        half_pitch_mm = REF_PITCH_MM / 2
        last_tick_index = cadmath.floor(
            (self.size_mm / 2 - REF_MARGIN_MM - REF_WIDTH_MM / 2) / half_pitch_mm
        )
        with Sketch("Rear reference marks", plane=base.front) as marks:
            # Sketch-local u/v: a single closed plus, not overlapping profiles.
            #                +---+
            #                |   |
            #       +--------+   +--------+
            #       |          (0,0)      |  stroke width
            #       +--------+   +--------+
            #                |   |
            #                +---+
            #       <------ cross span ---->
            arm_extension_mm = (REF_CROSS_MM - REF_WIDTH_MM) / 2
            Path2D([
                Start(-REF_CROSS_MM / 2, -REF_WIDTH_MM / 2),
                Right(arm_extension_mm),
                Down(arm_extension_mm),
                Right(REF_WIDTH_MM),
                Up(arm_extension_mm),
                Right(arm_extension_mm),
                Up(REF_WIDTH_MM),
                Left(arm_extension_mm),
                Up(arm_extension_mm),
                Left(REF_WIDTH_MM),
                Down(arm_extension_mm),
                Left(arm_extension_mm),
                Close(),
            ])
            # The X axis starts at 15 mm, leaving both screw seats clear.
            for sign in (-1, 1):
                for first_tick_index, tick_length_mm in ((3, REF_MINOR_MM), (4, REF_MAJOR_MM)):
                    tick = Rectangle2D(REF_WIDTH_MM, tick_length_mm).move(
                        x=sign * first_tick_index * half_pitch_mm
                    )
                    marks.linear_pattern(
                        tick,
                        count=cadmath.floor((last_tick_index - first_tick_index) / 2) + 1,
                        spacing=REF_PITCH_MM,
                        direction=Axis.X,
                        reversed=sign < 0,
                    )
                # The Z axis starts at 5 mm.
                for first_tick_index, tick_length_mm in ((1, REF_MINOR_MM), (2, REF_MAJOR_MM)):
                    tick = Rectangle2D(tick_length_mm, REF_WIDTH_MM).move(
                        y=sign * first_tick_index * half_pitch_mm
                    )
                    marks.linear_pattern(
                        tick,
                        count=cadmath.floor((last_tick_index - first_tick_index) / 2) + 1,
                        spacing=REF_PITCH_MM,
                        direction=Axis.Y,
                        reversed=sign < 0,
                    )

        return body - marks.extrude(REF_MARK_DEPTH_MM, dir=Direction.NEGATIVE)

    def _cut_reference_holes(self, body):
        """Create four native patterns of blind, tapered measuring holes."""
        # Radial XY section: Y=-base_depth at the rear, +Y into the part.
        #      axis   radius
        #       |-----+  opening
        #       |     |
        #       |    /   tapered floor
        #       +---+
        half_size_mm = self.size_mm / 2
        arm_half_width_x_mm = RIB_X_MM + self.fit_mm + self.wall_mm
        arm_half_width_z_mm = RIB_Z_MM + self.fit_mm + self.wall_mm
        # Blind reference holes with genuinely tapered bottoms, source 153–155.
        cut_depth_mm = cadmath.min(REF_DEPTH_MM, self.base_depth_mm - REF_FLOOR_MM)
        tip_height_mm = cadmath.min(REF_TIP_HEIGHT_MM, cut_depth_mm)
        straight_depth_mm = cut_depth_mm - tip_height_mm
        station_count = cadmath.floor(
            (half_size_mm - REF_MARGIN_MM - REF_D_MM / 2) / REF_PITCH_MM
        ) - 1
        x_arm_lane_mm = (
            cadmath.round(arm_half_width_z_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM
        )
        z_arm_lane_mm = (
            cadmath.round(arm_half_width_x_mm / 2 / REF_LANE_GRID_MM) * REF_LANE_GRID_MM
        )

        for sign in (-1, 1):
            for axis, lane_mm in ((Axis.X, x_arm_lane_mm), (Axis.Z, z_arm_lane_mm)):
                if axis is Axis.X:
                    x_mm = sign * 2 * REF_PITCH_MM
                    z_mm = -lane_mm
                    count = (station_count, 2)
                    spacing = (REF_PITCH_MM, 2 * lane_mm)
                    reversed_axes = (sign < 0, False)
                else:
                    x_mm = -lane_mm
                    z_mm = sign * 2 * REF_PITCH_MM
                    count = (2, station_count)
                    spacing = (2 * lane_mm, REF_PITCH_MM)
                    reversed_axes = (False, sign < 0)

                # A tapered blind hole is one genuine radial section.
                with Sketch(f"Reference hole {axis.name} {sign:+d}", offset=z_mm) as sketch:
                    Polygon2D([
                        (0, -self.base_depth_mm),
                        (REF_D_MM / 2, -self.base_depth_mm),
                        (REF_D_MM / 2, -self.base_depth_mm + straight_depth_mm),
                        (REF_TIP_D_MM / 2, -self.base_depth_mm + cut_depth_mm),
                        (0, -self.base_depth_mm + cut_depth_mm),
                    ]).move(x=x_mm)
                bore = sketch.revolve(axis=AxisLine(Axis.Y, origin=(x_mm, 0, z_mm)))
                body = body - bore
                body = body.rectangular_pattern(
                    bore, count=count, spacing=spacing, plane=Plane.XZ,
                    reversed=reversed_axes,
                )

        return body


# Exact symbolic geometry helpers. Keep the model construction above readable;
# the mathematical derivations and circle-point calculations live here.
DIAGONAL = 0.7071067811865476


class _TipPoints(NamedTuple):
    """Five exact points in sketch-local coordinates for a rounded guide tip.

    The contour runs from inner_start through tip_through to contact,
    where the small tip circle meets the outer circle tangentially. It
    continues through outer_through to outer_end. Coordinates can be
    symbolic Forge expressions; this record only groups them and does
    not evaluate or modify them.
    """

    inner_start: tuple
    tip_through: tuple
    contact: tuple
    outer_through: tuple
    outer_end: tuple


def _rounded_cross_quadrant(
    *,
    half_size_mm,
    arm_half_width_x_mm,
    arm_half_width_z_mm,
    outer_radius_mm,
    inner_radius_mm,
):
    """Return one rounded quarter of the cross base as Path2D elements.

    Sketch-local X points right and Z points up. Start at the center O,
    follow the sharp theoretical outline O-A-B-C-D-E-O, and round B,
    C and D. The other three quadrants are created by sketch mirroring
    in the caller, not by this function.

          Z
          ^
       A----------B   outer radius
       |          |
       |          |
       |          C-----------D   outer radius
       |          ^           |
       |     inner radius     |
       O----------------------E --> X

    Args:
        half_size_mm: Distance from O to either arm end, A or E.
        arm_half_width_x_mm: X coordinate of B and C.
        arm_half_width_z_mm: Z coordinate of C and D.
        outer_radius_mm: Convex quarter-circle radius at B and D.
        inner_radius_mm: Concave quarter-circle radius at C.

    Returns:
        Ordered Start, LineTo, ArcBy and Close elements for one closed
        contour, retaining all symbolic dimensions.

    Each corner is trimmed by its radius on both neighboring straight
    segments. For a 90-degree circle the midpoint is at 45 degrees:
    its projection from the circle center is r/sqrt(2). Relative to the
    arc start, the convex midpoint is (r/sqrt(2), -r*(1-1/sqrt(2)));
    the concave midpoint exchanges those two factors. Both arcs end at
    displacement (r, -r). Thus all three arcs are exact circles and no
    additional model parameters are required.

    This radius-driven expansion uses public ArcBy until native corner
    radius plus mirror supports saved size edits (Forge DEV #369).
    """
    outer = outer_radius_mm
    inner = inner_radius_mm
    inset = 1 - DIAGONAL
    return [
        Start(0, 0),
        LineTo(0, half_size_mm),
        LineTo(arm_half_width_x_mm - outer, half_size_mm),
        ArcBy(through=(DIAGONAL * outer, -inset * outer), end=(outer, -outer)),
        LineTo(arm_half_width_x_mm, arm_half_width_z_mm + inner),
        ArcBy(through=(inset * inner, -DIAGONAL * inner), end=(inner, -inner)),
        LineTo(half_size_mm - outer, arm_half_width_z_mm),
        ArcBy(through=(DIAGONAL * outer, -inset * outer), end=(outer, -outer)),
        LineTo(half_size_mm, 0),
        Close(),
    ]


def _guide_wall_path(
    *,
    half_size_mm,
    rib_x_mm,
    rib_z_mm,
    bay_radius_mm,
    fit_mm,
    wall_mm,
    outer_radius_mm,
    inner_radius_mm,
    tip_radius_mm,
):
    """Return one closed guide contour in the negative sketch quadrant.

    The outside is the rounded cross; the inside clears the panel rib and
    its rounded bay. Each arm tip has two tangent arcs. The two remaining
    arcs are simple quarter circles. Dimensions remain symbolic so native
    parameter edits update the actual points, not a frozen numeric profile.

    Local sketch coordinates (u right, v up), not world X/Z:

       negative v
            |
            |    vertical tip
            |   /---.
            |   |   |
            |   |   |
            |   |   '----.
            |   '---.     '----. horizontal tip
            |       '----------'
            +-------------------------- negative u

    The contour begins at the horizontal tip's inner edge, follows the
    outside toward the vertical tip, and returns along the rib clearance.
    """
    inside_x = rib_x_mm + fit_mm
    inside_z = rib_z_mm + fit_mm
    outside_x = inside_x + wall_mm
    outside_z = inside_z + wall_mm
    horizontal = _tangent_tip(
        half_size_mm, outside_z, wall_mm, outer_radius_mm, tip_radius_mm
    )
    vertical = _tangent_tip(
        half_size_mm, outside_x, wall_mm, outer_radius_mm, tip_radius_mm
    )
    bay_x = rib_x_mm + bay_radius_mm
    bay_z = rib_z_mm + bay_radius_mm
    bay_clearance = bay_radius_mm - fit_mm
    inner_inset = inner_radius_mm * (1 - DIAGONAL)

    return [
        Start(*horizontal.inner_start),
        ArcTo(through=horizontal.tip_through, end=horizontal.contact),
        ArcTo(through=horizontal.outer_through, end=horizontal.outer_end),
        LineTo(-outside_x - inner_radius_mm, -outside_z),
        ArcTo(
            through=(-outside_x - inner_inset, -outside_z - inner_inset),
            end=(-outside_x, -outside_z - inner_radius_mm),
        ),
        LineTo(*_swap(vertical.outer_end)),
        ArcTo(through=_swap(vertical.outer_through), end=_swap(vertical.contact)),
        ArcTo(through=_swap(vertical.tip_through), end=_swap(vertical.inner_start)),
        LineTo(-inside_x, -bay_z),
        ArcTo(
            through=(-bay_x + bay_clearance * DIAGONAL,
                     -bay_z + bay_clearance * DIAGONAL),
            end=(-bay_x, -inside_z),
        ),
        Close(),
    ]


def _tangent_tip(
    half_size,
    outside_width,
    wall,
    outer_radius,
    tip_radius,
) -> _TipPoints:
    """Calculate five points for two internally tangent circular arcs.

    Use a positive local frame for the calculation: s along the arm,
    t across its wall. The outside circle has center O; the rounded guide
    tip has center G. They touch at T, on the line O-G:

                     T
                    /|
                   G |
                  /  |  transverse center separation
                 O---+
                    longitudinal separation

    |OG| = R - r because the smaller circle lies inside the outer circle.
    The transverse separation is R - wall + r. Dividing by R - r gives
    cos(theta); Pythagoras supplies sin(theta). This single angle locates
    both centers and T. Half-angle identities give one exact point on each
    arc, because Forge ArcTo accepts start/through/end rather than centers.

    Return negative sketch coordinates for the horizontal arm. Exchanging
    the two coordinates and traversing in reverse constructs the other tip.
    No approximation or conversion to a numeric value is performed.
    """
    inside_width = outside_width - wall
    outer_center_s = half_size - outer_radius
    outer_center_t = outside_width - outer_radius
    center_distance = outer_radius - tip_radius
    cos_theta = (outer_radius - wall + tip_radius) / center_distance
    sin_theta = cadmath.sqrt(1 - cos_theta * cos_theta)
    tip_center_s = outer_center_s + center_distance * sin_theta

    contact_s = outer_center_s + outer_radius * sin_theta
    contact_t = outer_center_t + outer_radius * cos_theta

    sin_half = cadmath.sqrt((1 - cos_theta) / 2)
    cos_half = cadmath.sqrt((1 + cos_theta) / 2)
    return _TipPoints(
        inner_start=(-tip_center_s, -inside_width),
        tip_through=(
            -tip_center_s - tip_radius * cos_half,
            -(inside_width + tip_radius) + tip_radius * sin_half,
        ),
        contact=(-contact_s, -contact_t),
        outer_through=(
            -outer_center_s - outer_radius * sin_half,
            -outer_center_t - outer_radius * cos_half,
        ),
        outer_end=(-outer_center_s, -outside_width),
    )


def _swap(point: tuple) -> tuple:
    """Exchange arm-local coordinates for the perpendicular arm."""
    return point[1], point[0]


model = CenterCoupler(reference_pattern=True, appearance=SOURCE_RED)
