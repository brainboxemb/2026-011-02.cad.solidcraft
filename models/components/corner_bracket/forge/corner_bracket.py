"""Class-based CornerBracket; preserve the production fixing geometry."""

from enum import Enum
from math import sqrt

from forge import (
    Close, CountersinkHole, Direction, Down, Edges, Faces, Hole, Left,
    Path2D, Plane, Polygon2D, Right, Sketch, Start, Up, Vector, half,
)

DIAGONAL = 1 / sqrt(2)
SQRT_TWO = sqrt(2)


class CornerType(Enum):
    SHARP = "sharp"
    FILLET = "fillet"
    CHAMFER = "chamfer"


class CornerBracketGeometry:
    arm_width_mm = 24
    arm_height_mm = 12
    horizontal_arm_length_mm = 60
    vertical_arm_length_mm = 60

    outer_corner_chamfer_mm = 6
    arm_end_chamfer_mm = 3
    side_edge_chamfer_mm = 2
    elephant_foot_relief_mm = 0.6
    inner_corner_type = CornerType.FILLET
    inner_corner_size_mm = 4

    material_thickness_mm = 12
    bolt_offset_mm = 12
    bolt_spacing_mm = 18
    bolt_y_offset_mm = 0
    bolt_diameter_mm = 5
    bolt_clearance_mm = 0.4
    head_diameter_mm = 10
    head_clearance_mm = 0.4
    head_recess_mm = 1
    bolt_hole_edge_relief_mm = 0.2

    def build(self):
        wall = self.arm_height_mm
        horizontal = self.horizontal_arm_length_mm
        vertical = self.vertical_arm_length_mm
        relief = self.elephant_foot_relief_mm

        # XZ sketch: Up = +Z, Right = +X. Native features create the bevels.
        # D <---------------- C
        # |                    ^
        # |        A --------> B
        # |        ^
        # E -----> F
        with Sketch("Profile", plane=Plane.XZ) as sketch:
            Path2D([
                Start(0, 0),
                Right(horizontal, name="inner_horizontal"),
                Up(wall, name="horizontal_tip"),
                Left(horizontal + wall, name="outer_horizontal"),
                Down(wall + vertical, name="outer_vertical"),
                Right(wall, name="vertical_tip"),
                Close(name="inner_vertical"),
            ])
        body = sketch.extrude(
            self.arm_width_mm, dir=Direction.BOTH, name="CornerBracket"
        )

        match self.inner_corner_type:
            case CornerType.FILLET:
                body = body.fillet(
                    self.inner_corner_size_mm,
                    edges=Edges.at_start("inner_horizontal"),
                )
            case CornerType.CHAMFER:
                body = body.chamfer(
                    self.inner_corner_size_mm,
                    edges=Edges.at_start("inner_horizontal"),
                    name="inner_corner",
                )
            case CornerType.SHARP:
                pass
            case _:
                raise ValueError("Invalid inner corner type")

        body = body.chamfer(
            self.outer_corner_chamfer_mm,
            edges=Edges.at_start("outer_vertical"),
            name="outer_corner",
        )
        body = body.chamfer(
            self.arm_end_chamfer_mm,
            edges=Edges.at_end("horizontal_tip") + Edges.at_start("vertical_tip"),
            name="arm_ends",
        )
        body = body.chamfer(
            relief,
            edges=Edges.at_start("horizontal_tip") + Edges.at_end("vertical_tip"),
        )
        body = body.chamfer(
            self.side_edge_chamfer_mm,
            edges=(
                Edges.from_profile(
                    "outer_horizontal", "outer_vertical", "horizontal_tip", "vertical_tip"
                )
                + Edges.from_operation("outer_corner", faces=(Faces.FRONT, Faces.BACK))
                + Edges.from_operation("arm_ends", faces=(Faces.FRONT, Faces.BACK))
            ),
        )
        # A rounded corner connects the inner rails tangentially. Sharp
        # and beveled corners require explicit selection of both rails.
        match self.inner_corner_type:
            case CornerType.FILLET:
                body = body.chamfer(
                    relief,
                    edges=Edges.from_profile("inner_horizontal"),
                    tangent_chain=True,
                )
            case CornerType.SHARP:
                body = body.chamfer(
                    relief,
                    edges=Edges.from_profile("inner_horizontal", "inner_vertical"),
                )
            case CornerType.CHAMFER:
                body = body.chamfer(
                    relief,
                    edges=(
                        Edges.from_profile("inner_horizontal", "inner_vertical")
                        + Edges.from_operation(
                            "inner_corner", faces=(Faces.FRONT, Faces.BACK)
                        )
                    ),
                )

        # Remove the small triangular lip where the side bevel and the
        # print-face relief meet at each free arm tip.
        # The cutter extends 1 mm outside the workpiece at its ends.
        half_width_mm = half(self.arm_width_mm)
        cut_length_mm = self.side_edge_chamfer_mm * SQRT_TWO + 2
        triangle = [
            (-relief - 1, -1),
            (1, -1),
            (1, relief + 1),
        ]

        # Horizontal arm: cut the +Y corner, then its mirror across XZ.
        horizontal_relief = (
            Polygon2D(triangle)
            .extrude(cut_length_mm, name="HorizontalTipRelief")
            .rotate(x=90, z=45)
            .move(
                x=horizontal - self.side_edge_chamfer_mm - DIAGONAL,
                y=half_width_mm + DIAGONAL,
            )
        )
        horizontal_relief_mirror = horizontal_relief.copy(
            name="HorizontalTipReliefMirror"
        ).mirror(Plane.XZ)
        body = body - horizontal_relief - horizontal_relief_mirror

        # Vertical arm: same triangle on the perpendicular arm tip.
        vertical_relief = (
            Polygon2D(triangle)
            .extrude(cut_length_mm, name="VerticalTipRelief")
            .rotate(y=45, z=90)
            .move(
                y=half_width_mm - self.side_edge_chamfer_mm - DIAGONAL,
                z=-vertical - DIAGONAL,
            )
        )
        vertical_relief_mirror = vertical_relief.copy(
            name="VerticalTipReliefMirror"
        ).mirror(Plane.XZ)
        body = body - vertical_relief - vertical_relief_mirror

        # Two identical fixing seats on each arm.
        first_bolt_mm = self.material_thickness_mm + self.bolt_offset_mm
        second_bolt_mm = first_bolt_mm + self.bolt_spacing_mm
        bolt_y_mm = self.bolt_y_offset_mm
        through_d_mm = self.bolt_diameter_mm + self.bolt_clearance_mm
        head_d_mm = self.head_diameter_mm + self.head_clearance_mm
        recess_mm = self.head_recess_mm
        edge_relief_mm = self.bolt_hole_edge_relief_mm

        for bolt_position_mm in (first_bolt_mm, second_bolt_mm):
            # Horizontal arm: screw enters from the top (Z = wall).
            # Flat head recess.
            body = body + Hole(
                d=head_d_mm, depth=recess_mm, direction=Vector(0, 0, -1),
            ).at(x=bolt_position_mm, y=bolt_y_mm, z=wall)

            # Countersunk through bore, starting at the recess floor.
            body = body + CountersinkHole(
                d=through_d_mm, countersink_d=head_d_mm, countersink_angle=90,
                depth=wall - recess_mm, direction=Vector(0, 0, -1),
            ).at(x=bolt_position_mm, y=bolt_y_mm, z=wall - recess_mm)

            # Small cylindrical reliefs on the outside and inside.
            body = body + Hole(
                d=head_d_mm + 2 * edge_relief_mm,
                depth=edge_relief_mm, direction=Vector(0, 0, -1),
            ).at(x=bolt_position_mm, y=bolt_y_mm, z=wall)

            body = body + Hole(
                d=through_d_mm + 2 * edge_relief_mm,
                depth=edge_relief_mm, direction=Vector(0, 0, 1),
            ).at(x=bolt_position_mm, y=bolt_y_mm, z=0)

            # Vertical arm: screw enters from the left (X = -wall).
            # Flat head recess.
            body = body + Hole(
                d=head_d_mm, depth=recess_mm, direction=Vector(1, 0, 0),
            ).at(x=-wall, y=bolt_y_mm, z=-bolt_position_mm)

            # Countersunk through bore, starting at the recess floor.
            body = body + CountersinkHole(
                d=through_d_mm, countersink_d=head_d_mm, countersink_angle=90,
                depth=wall - recess_mm, direction=Vector(1, 0, 0),
            ).at(x=-wall + recess_mm, y=bolt_y_mm, z=-bolt_position_mm)

            # Small cylindrical reliefs on the outside and inside.
            body = body + Hole(
                d=head_d_mm + 2 * edge_relief_mm,
                depth=edge_relief_mm, direction=Vector(1, 0, 0),
            ).at(x=-wall, y=bolt_y_mm, z=-bolt_position_mm)

            body = body + Hole(
                d=through_d_mm + 2 * edge_relief_mm,
                depth=edge_relief_mm, direction=Vector(-1, 0, 0),
            ).at(x=0, y=bolt_y_mm, z=-bolt_position_mm)

        return body

