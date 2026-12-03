"""Printable MFT rail corner bracket; support-foot underside at local Z=0."""

from forge import (
    FRONT, LEFT, Axis, Close, CountersinkHole, Down, Hole, Left, LineTo,
    Path2D, Plane, Right, Sketch, Start, Up, Vector, component, half,
)

# MountingRailM8 profile dimensions; keep aligned with the rail contract.
RAIL_HEIGHT_MM = 27
RAIL_DEPTH_MM = 18


@component
class MFTRailCornerBracket:
    material = None
    appearance = None

    arm_length_mm = 75
    wall_thickness_mm = 5

    top_gusset_leg_mm = 55
    top_gusset_thickness_mm = 5
    bottom_gusset_leg_mm = 55
    bottom_gusset_thickness_mm = 5

    foot_thickness_mm = 6

    rail_bolt_diameter_mm = 8.5
    rail_hole_first_mm = 12.5
    rail_hole_second_mm = 62.5

    mft_screw_diameter_mm = 5.5
    mft_screw_head_diameter_mm = 10.5
    screwdriver_clearance_diameter_mm = 14
    mft_screw_x_mm = 20
    mft_screw_y_mm = 20

    def build(self):
        arm_length_mm = self.arm_length_mm
        wall_mm = self.wall_thickness_mm
        arm_height_mm = RAIL_HEIGHT_MM + self.foot_thickness_mm

        # Vertical walls, XY profile, extruded up from the support-foot underside.
        # F <--- E
        # |      ^
        # |      |
        # |      D <---------------- C
        # |                          ^
        # A -----------------------> B
        # (0,0)
        with Sketch("Walls", plane=Plane.XY) as sketch:
            Path2D([
                Start(0, 0),
                Right(arm_length_mm),
                Up(wall_mm),
                Left(arm_length_mm - wall_mm),
                Up(arm_length_mm - wall_mm),
                Left(wall_mm),
                Close(),
            ])

        walls = sketch.extrude(arm_height_mm)

        # Top triangular gusset, flush with the worktop.
        # C
        # |\
        # | \
        # A--B
        with Sketch("Top gusset", plane=Plane.XY) as sketch:
            Path2D([
                Start(0, 0),
                Right(self.top_gusset_leg_mm),
                LineTo(0, self.top_gusset_leg_mm),
                Close(),
            ])

        top_gusset = sketch.extrude(self.top_gusset_thickness_mm)
        # Screw enters from below toward +Z.
        top_gusset = top_gusset + CountersinkHole(
            d=self.mft_screw_diameter_mm,
            countersink_d=self.mft_screw_head_diameter_mm,
            countersink_angle=90,
            through_all=True,
        ).on(
            top_gusset.bottom,
            x=self.mft_screw_x_mm,
            y=-self.mft_screw_y_mm,
        )

        # Bottom triangular gusset, placed above the support foot.
        with Sketch("Bottom gusset", plane=Plane.XY) as sketch:
            Path2D([
                Start(0, 0),
                Right(self.bottom_gusset_leg_mm),
                LineTo(0, self.bottom_gusset_leg_mm),
                Close(),
            ])

        bottom_gusset = sketch.extrude(self.bottom_gusset_thickness_mm)
        # Driver access follows the same world XY position.
        bottom_gusset = bottom_gusset + Hole(
            d=self.screwdriver_clearance_diameter_mm,
            through_all=True,
        ).on(
            bottom_gusset.top,
            x=self.mft_screw_x_mm,
            y=self.mft_screw_y_mm,
        )

        # Continuous support foot; round only the outside corner D.
        # E -----> F
        # ^        |
        # |        |
        # |        A ---------------------> B
        # |      (0,0)                       |
        # D <------------------------------ C
        # R18 at D, tangent to both outer edges.
        with Sketch("Support feet", plane=Plane.XY) as sketch:
            Path2D([
                Start(0, 0),
                Right(arm_length_mm),
                Down(RAIL_DEPTH_MM),
                Left(arm_length_mm + RAIL_DEPTH_MM),
                Up(arm_length_mm + RAIL_DEPTH_MM),
                Right(RAIL_DEPTH_MM),
                Close(),
            ])

        foot = sketch.extrude(self.foot_thickness_mm)
        foot = foot.fillet(
            RAIL_DEPTH_MM,
            edges=FRONT + LEFT,
        )

        # Join the finished shapes only after their local machining.
        body = walls + top_gusset.move(
            z=arm_height_mm - self.top_gusset_thickness_mm
        )
        body = body + bottom_gusset.move(z=self.foot_thickness_mm)
        body = body + foot

        # Two holes per rail, repeated along the respective arm.
        hole_z_mm = self.foot_thickness_mm + half(RAIL_HEIGHT_MM)
        hole_spacing_mm = self.rail_hole_second_mm - self.rail_hole_first_mm

        hole = Hole(
            d=self.rail_bolt_diameter_mm,
            depth=wall_mm,
            direction=Vector(0, -1, 0),
        ).at(self.rail_hole_first_mm, wall_mm, hole_z_mm)
        body = body + hole
        body = body.linear_pattern(
            hole, count=2, spacing=hole_spacing_mm, direction=Axis.X
        )

        hole = Hole(
            d=self.rail_bolt_diameter_mm,
            depth=wall_mm,
            direction=Vector(-1, 0, 0),
        ).at(wall_mm, self.rail_hole_first_mm, hole_z_mm)
        body = body + hole
        body = body.linear_pattern(
            hole, count=2, spacing=hole_spacing_mm, direction=Axis.Y
        )

        if self.material is not None:
            body = body.with_material(**self.material)
        if self.appearance is not None:
            body = body.with_appearance(self.appearance)
        return body


# Material selection belongs to the standalone consumer, not the geometry.
PETG = {
    "name": "PETG prototype",
    "density_g_cm3": 1.27,
    "color": "#30343B",
}

model = MFTRailCornerBracket(material=PETG)
