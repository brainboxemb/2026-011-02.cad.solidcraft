"""WIP Benchdog Clamp reconstructed from the supplied SolidCraft source.

This model intentionally follows only the final visible source state. Earlier
dog-expansion and compact-fork concepts remain in the retained native source,
but are hidden/replaced there and are not part of this first Forge baseline.

World axes match the native document:
    X: across the rail profile
    Y: along the rail / hinge pin
    Z: up

The native document finishes with one common +Z move (feature 83). The reusable
parts below keep their pre-move source coordinates and the assembly applies the
same final placement once per occurrence.
"""

from forge import (
    Anchor,
    Axis,
    Box,
    Cylinder,
    Edges,
    Direction,
    Plane,
    assembly,
    Polygon2D,
    Sketch,
    component,
)


def _box_from_corner(length, width, height, x, y, z):
    return Box(
        length,
        width,
        height,
        anchor=Anchor.BOTTOM,
    ).at(
        x + length / 2,
        y + width / 2,
        z)


@component
class BenchdogClampSlide:
    """Final visible T-slide with fixed centre hinge eye (source 63-66, 71, 80)."""

    rail_inside_width_mm = 12.0
    rail_opening_mm = 7.0
    rail_clearance_mm = 0.3
    rail_top_mm = 6.0
    pin_diameter_mm = 3.0
    hinge_height_mm = 3.5
    hinge_outer_radius_mm = 3.0
    hinge_axial_clearance_mm = 0.25
    hinge_left_shift_mm = 3.0

    def build(self):
        foot_x = -self.rail_inside_width_mm / 2 + self.rail_clearance_mm + 2.0
        foot_z = self.rail_top_mm - 8.4 + self.rail_clearance_mm
        foot_height = (
            self.rail_top_mm - 2.0 - self.rail_clearance_mm
            - foot_z
        )
        slide = _box_from_corner(
            self.rail_inside_width_mm - 2 * self.rail_clearance_mm,
            16.0,
            foot_height,
            foot_x,
            -8.0,
            foot_z,
        )

        neck_x = -self.rail_opening_mm / 2 + self.rail_clearance_mm + 2.0
        neck_z = self.rail_top_mm - 2.0 - self.rail_clearance_mm
        eye_base_z = (
            self.rail_top_mm
            + self.hinge_height_mm
            - self.hinge_outer_radius_mm
            - self.rail_clearance_mm
        )
        slide = slide + _box_from_corner(
            self.rail_opening_mm - 2 * self.rail_clearance_mm,
            16.0,
            eye_base_z - neck_z,
            neck_x,
            -8.0,
            neck_z,
        )

        eye_x = -self.hinge_left_shift_mm + 2.0
        eye_width = -2 * self.hinge_axial_clearance_mm + 8.0
        slide = slide + _box_from_corner(
            4.0,
            eye_width,
            self.rail_top_mm + self.hinge_height_mm - eye_base_z,
            -self.hinge_left_shift_mm,
            -4.0 + self.hinge_axial_clearance_mm,
            eye_base_z,
        )
        slide = slide + Cylinder(
            d=2 * self.hinge_outer_radius_mm,
            h=eye_width,
            axis=Axis.Y,
            anchor=Anchor.FRONT,
        ).at(
            eye_x,
            -4.0 + self.hinge_axial_clearance_mm,
            self.rail_top_mm + self.hinge_height_mm)

        # Late source feature 80 thickens the right side of the fixed eye.
        thick_x = -self.hinge_left_shift_mm + 3.75
        slide = slide + _box_from_corner(
            -thick_x + 6.5,
            eye_width,
            (
                self.rail_top_mm + self.hinge_height_mm + 2.0
                - eye_base_z
            ),
            thick_x,
            -4.0 + self.hinge_axial_clearance_mm,
            eye_base_z,
        )

        pin_hole = Cylinder(
            d=self.pin_diameter_mm + 0.2,
            h=20.0,
            axis=Axis.Y,
            anchor=Anchor.FRONT,
        ).at(
            eye_x,
            -10.0,
            self.rail_top_mm + self.hinge_height_mm)
        return slide - pin_hole


@component
class BenchdogClampHingeArm:
    """One source hinge arm; the assembly places a mirrored pair at ±Y."""

    rail_top_mm = 6.0
    pin_diameter_mm = 3.0
    hinge_height_mm = 3.5
    hinge_outer_radius_mm = 3.0
    hinge_left_shift_mm = 3.0

    def build(self):
        eye_x = -self.hinge_left_shift_mm + 2.0
        arm = _box_from_corner(
            11.0,
            4.0,
            3.0,
            -self.hinge_left_shift_mm - 9.0,
            -2.0,
            self.rail_top_mm + self.hinge_height_mm - 1.5,
        )
        arm = arm + Cylinder(
            d=2 * self.hinge_outer_radius_mm,
            h=4.0,
            axis=Axis.Y,
        ).at(
            eye_x,
            0.0,
            self.rail_top_mm + self.hinge_height_mm)
        pin_hole = Cylinder(
            d=self.pin_diameter_mm + 0.2,
            h=20.0,
            axis=Axis.Y,
        ).at(
            eye_x,
            0.0,
            self.rail_top_mm + self.hinge_height_mm)
        return arm - pin_hole


@component
class BenchdogClampHingePin:
    """Low Ø3 hinge pin with a Ø5 × 1.5 mm head (source 73-74)."""

    rail_top_mm = 6.0
    pin_diameter_mm = 3.0
    hinge_height_mm = 3.5
    hinge_left_shift_mm = 3.0

    def build(self):
        x = -self.hinge_left_shift_mm + 2.0
        z = self.rail_top_mm + self.hinge_height_mm
        pin = Cylinder(
            d=self.pin_diameter_mm,
            h=16.5,
            axis=Axis.Y,
            anchor=Anchor.FRONT,
        ).at(x, -8.0, z)
        head = Cylinder(
            d=5.0,
            h=1.5,
            axis=Axis.Y,
            anchor=Anchor.FRONT,
        ).at(x, -9.5, z)
        return pin + head


@component
class BenchdogClampRailContext:
    """40 mm native dummy rail profile retained as WIP fit context."""

    rail_top_mm = 6.0
    profile_inside_width_mm = 12.55
    profile_opening_mm = 8.30
    profile_length_mm = 40.0

    SLOT_LIP_RADIUS = 1.6
    LOWER_RADIUS = 0.9

    def build(self):
        half_inside = self.profile_inside_width_mm / 2
        half_opening = self.profile_opening_mm / 2

        # These are world (X, Z) points reconstructed from native Sketch 76.
        # Forge's XZ sketch coordinates are (X, Z).
        points = [
            ("l1", (-half_inside + 0.2, self.rail_top_mm)),
            ("l2", (-half_opening + 2.0, self.rail_top_mm)),
            ("l3", (-half_opening + 2.0, self.rail_top_mm - 2.0)),
            ("l4", (-half_inside + 2.0, self.rail_top_mm - 2.0)),
            ("l5", (-half_inside + 2.0, self.rail_top_mm - 8.4)),
            ("l6", (2.0 + half_inside, self.rail_top_mm - 8.4)),
            ("l7", (2.0 + half_inside, self.rail_top_mm - 2.0)),
            ("l8", (2.0 + half_opening, self.rail_top_mm - 2.0)),
            ("l9", (2.0 + half_opening, self.rail_top_mm)),
            ("l10", (2.0 + half_inside + 1.8, self.rail_top_mm)),
            ("l11", (2.0 + half_inside + 1.8, self.rail_top_mm - 6.8)),
            ("l12", (17.1, self.rail_top_mm - 6.8)),
            ("l13", (17.1, self.rail_top_mm - 7.6)),
            ("l14", (29.0, self.rail_top_mm - 7.6)),
            ("l15", (29.0, self.rail_top_mm - 6.8)),
            ("l16", (39.5, self.rail_top_mm - 6.8)),
            ("l17", (39.5, self.rail_top_mm - 9.4)),
            ("l18", (2.0 + half_inside + 1.8, self.rail_top_mm - 9.4)),
            ("l19", (2.0 + half_inside + 1.8, self.rail_top_mm - 10.4)),
            ("l20", (-half_inside + 0.2, self.rail_top_mm - 10.4)),
        ]

        with Sketch("Dummy rail profile", plane=Plane.XZ) as sketch:
            Polygon2D(points)

        rail = sketch.extrude(self.profile_length_mm, dir=Direction.BOTH)

        # Native source features 78/79 round the extrusion-axis edges at
        # source curve junctions l1/l20, l10/l9 and l19/l20.
        rail = rail.fillet(
            self.SLOT_LIP_RADIUS,
            edges=Edges.from_vertices("l1", "l10"),
        )
        rail = rail.fillet(
            self.LOWER_RADIUS,
            edges=Edges.from_vertices("l20"),
        )
        return rail


@component
class BenchdogClampDog:
    """Straight Ø20 bench dog reference; source head feature 82 is suppressed."""

    rail_top_mm = 6.0
    profile_inside_width_mm = 12.55
    doghole_diameter_mm = 20.0
    benchdog_rail_clearance_mm = 0.5
    benchdog_along_position_mm = 19.5

    DOG_HEIGHT = 27.5

    def build(self):
        x = (
            -self.profile_inside_width_mm / 2
            - self.benchdog_rail_clearance_mm
            - self.doghole_diameter_mm / 2
            + 0.2
        )
        return Cylinder(
            d=self.doghole_diameter_mm,
            h=self.DOG_HEIGHT,
            anchor=Anchor.BOTTOM,
        ).at(
            x,
            self.benchdog_along_position_mm,
            self.rail_top_mm - 10.4)


@assembly
class BenchdogClamp:
    """Current visible WIP state of the source doghole-clamp design."""

    rail_inside_width_mm = 12.0
    rail_opening_mm = 7.0
    rail_top_mm = 6.0
    rail_clearance_mm = 0.3

    pin_diameter_mm = 3.0
    hinge_height_mm = 3.5
    hinge_outer_radius_mm = 3.0
    hinge_axial_clearance_mm = 0.25
    hinge_left_shift_mm = 3.0

    profile_inside_width_mm = 12.55
    profile_opening_mm = 8.30
    profile_length_mm = 40.0

    doghole_diameter_mm = 20.0
    benchdog_rail_clearance_mm = 0.5
    benchdog_along_position_mm = 19.5

    def build(self):
        # Native source feature 83 moves all final visible bodies together so
        # the reference rail datum lands at its intended final Z position.
        final_z_shift = -self.rail_top_mm + 10.4

        BenchdogClampSlide.instance(
            name="Slide",
            rail_inside_width_mm=self.rail_inside_width_mm,
            rail_opening_mm=self.rail_opening_mm,
            rail_clearance_mm=self.rail_clearance_mm,
            rail_top_mm=self.rail_top_mm,
            pin_diameter_mm=self.pin_diameter_mm,
            hinge_height_mm=self.hinge_height_mm,
            hinge_outer_radius_mm=self.hinge_outer_radius_mm,
            hinge_axial_clearance_mm=self.hinge_axial_clearance_mm,
            hinge_left_shift_mm=self.hinge_left_shift_mm,
        ).at(z=final_z_shift)

        left_arm = BenchdogClampHingeArm.instance(
            name="LeftArm",
            rail_top_mm=self.rail_top_mm,
            pin_diameter_mm=self.pin_diameter_mm,
            hinge_height_mm=self.hinge_height_mm,
            hinge_outer_radius_mm=self.hinge_outer_radius_mm,
            hinge_left_shift_mm=self.hinge_left_shift_mm,
        )
        right_arm = left_arm.copy(name="RightArm")
        left_arm.at(y=-6.0, z=final_z_shift)
        right_arm.at(y=6.0, z=final_z_shift)

        BenchdogClampHingePin.instance(
            name="Pin",
            rail_top_mm=self.rail_top_mm,
            pin_diameter_mm=self.pin_diameter_mm,
            hinge_height_mm=self.hinge_height_mm,
            hinge_left_shift_mm=self.hinge_left_shift_mm,
        ).at(z=final_z_shift)

        BenchdogClampRailContext.instance(
            name="Rail",
            rail_top_mm=self.rail_top_mm,
            profile_inside_width_mm=self.profile_inside_width_mm,
            profile_opening_mm=self.profile_opening_mm,
            profile_length_mm=self.profile_length_mm,
        ).at(z=final_z_shift)

        BenchdogClampDog.instance(
            name="Dog",
            rail_top_mm=self.rail_top_mm,
            profile_inside_width_mm=self.profile_inside_width_mm,
            doghole_diameter_mm=self.doghole_diameter_mm,
            benchdog_rail_clearance_mm=self.benchdog_rail_clearance_mm,
            benchdog_along_position_mm=self.benchdog_along_position_mm,
        ).at(z=final_z_shift)



model = BenchdogClamp()
