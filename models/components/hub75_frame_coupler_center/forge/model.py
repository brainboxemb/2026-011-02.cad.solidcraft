"""Reusable HUB75 Center Coupler, with native associative geometry.

Small/Medium/Large share one symbolic geometry. Native configuration tables
are separate future qualification work.
"""

from forge import (
    Anchor,
    ArcBy,
    ArcTo,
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

DIAGONAL = 0.7071067811865476
ARC_INSET = 1 - DIAGONAL
SOURCE_RED = "#B80D0A"


@component
class CenterCoupler:
    """Join four panel corners around the centered XZ mounting datum."""

    appearance = None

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
            quadrant = Path2D([
                Start(0, 0),
                LineTo(0, half_size_mm),
                LineTo(arm_half_width_x_mm - outer_radius_mm, half_size_mm),
                ArcBy(
                    through=(DIAGONAL * outer_radius_mm, -ARC_INSET * outer_radius_mm),
                    end=(outer_radius_mm, -outer_radius_mm),
                ),
                LineTo(arm_half_width_x_mm, arm_half_width_z_mm + inner_radius_mm),
                ArcBy(
                    through=(ARC_INSET * inner_radius_mm, -DIAGONAL * inner_radius_mm),
                    end=(inner_radius_mm, -inner_radius_mm),
                ),
                LineTo(half_size_mm - outer_radius_mm, arm_half_width_z_mm),
                ArcBy(
                    through=(DIAGONAL * outer_radius_mm, -ARC_INSET * outer_radius_mm),
                    end=(outer_radius_mm, -outer_radius_mm),
                ),
                LineTo(half_size_mm, 0),
                Close(),
            ])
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
        # The original tangent guide contour, authored once and mirrored.
        guide_inner_x_mm = RIB_X_MM + self.fit_mm
        guide_inner_z_mm = RIB_Z_MM + self.fit_mm
        bay_center_x_mm = RIB_X_MM + BAY_RADIUS_MM
        bay_center_z_mm = RIB_Z_MM + BAY_RADIUS_MM
        bay_clearance_radius_mm = BAY_RADIUS_MM - self.fit_mm
        guide_tip_radius_mm = cadmath.min(
            GUIDE_RADIUS_MM, self.wall_mm / 2 - GUIDE_MARGIN_MM
        )
        arm_end_center_mm = half_size_mm - outer_radius_mm
        outer_center_x_mm = arm_half_width_x_mm - outer_radius_mm
        outer_center_z_mm = arm_half_width_z_mm - outer_radius_mm

        # Internal tangency: the distance between the two circle centers
        # is the difference of their radii. Project this distance onto the
        # wall direction to obtain the tangent angle and its contact points.
        tangent_center_distance_mm = outer_radius_mm - guide_tip_radius_mm
        tangent_cos = (
            (outer_radius_mm - self.wall_mm + guide_tip_radius_mm)
            / tangent_center_distance_mm
        )
        tangent_sin = cadmath.sqrt(1 - tangent_cos * tangent_cos)
        guide_end_center_mm = (
            arm_end_center_mm + tangent_center_distance_mm * tangent_sin
        )
        tangent_long_mm = arm_end_center_mm + outer_radius_mm * tangent_sin
        tangent_z_mm = outer_center_z_mm + outer_radius_mm * tangent_cos
        tangent_x_mm = outer_center_x_mm + outer_radius_mm * tangent_cos

        # ArcTo needs a point on each exact circle. These half-angle terms only
        # translate the retained center/end arcs into the three-point API.
        half_angle_sin = cadmath.sqrt((1 - tangent_cos) / 2)
        half_angle_cos = cadmath.sqrt((1 + tangent_cos) / 2)

        with Sketch("Guides", plane=base.back) as sketch:
            guide = Path2D([
                Start(-guide_end_center_mm, -guide_inner_z_mm),
                ArcTo(
                    through=(
                        -guide_end_center_mm - guide_tip_radius_mm * half_angle_cos,
                        -(guide_inner_z_mm + guide_tip_radius_mm) + guide_tip_radius_mm * half_angle_sin,
                    ),
                    end=(-tangent_long_mm, -tangent_z_mm),
                ),
                ArcTo(
                    through=(
                        -arm_end_center_mm - outer_radius_mm * half_angle_sin,
                        -outer_center_z_mm - outer_radius_mm * half_angle_cos,
                    ),
                    end=(-arm_end_center_mm, -arm_half_width_z_mm),
                ),
                LineTo(-arm_half_width_x_mm - inner_radius_mm, -arm_half_width_z_mm),
                ArcTo(
                    through=(
                        -arm_half_width_x_mm - inner_radius_mm * ARC_INSET,
                        -arm_half_width_z_mm - inner_radius_mm * ARC_INSET,
                    ),
                    end=(-arm_half_width_x_mm, -arm_half_width_z_mm - inner_radius_mm),
                ),
                LineTo(-arm_half_width_x_mm, -arm_end_center_mm),
                ArcTo(
                    through=(
                        -outer_center_x_mm - outer_radius_mm * half_angle_cos,
                        -arm_end_center_mm - outer_radius_mm * half_angle_sin,
                    ),
                    end=(-tangent_x_mm, -tangent_long_mm),
                ),
                ArcTo(
                    through=(
                        -(guide_inner_x_mm + guide_tip_radius_mm) + guide_tip_radius_mm * half_angle_sin,
                        -guide_end_center_mm - guide_tip_radius_mm * half_angle_cos,
                    ),
                    end=(-guide_inner_x_mm, -guide_end_center_mm),
                ),
                LineTo(-guide_inner_x_mm, -bay_center_z_mm),
                ArcTo(
                    through=(
                        -bay_center_x_mm + bay_clearance_radius_mm * DIAGONAL,
                        -bay_center_z_mm + bay_clearance_radius_mm * DIAGONAL,
                    ),
                    end=(-bay_center_x_mm, -guide_inner_z_mm),
                ),
                Close(),
            ])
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


model = CenterCoupler(appearance=SOURCE_RED)
