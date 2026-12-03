"""Class-based CornerBracket; preserve the production fixing geometry."""

from enum import Enum
from math import sqrt

from forge import (
    Close, CountersinkHole, Direction, Down, Edges, Faces, Hole, Left,
    Path2D, Plane, Polygon2D, Right, Sketch, Start, Up, Vector, component, half,
)

DIAGONAL = 1 / sqrt(2)
SQRT_TWO = sqrt(2)


class CornerType(Enum):
    SHARP = "sharp"
    FILLET = "fillet"
    CHAMFER = "chamfer"


@component
class CornerBracket:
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

        # Exact local arm-tip wedge reliefs, retaining production dimensions.
        half_width = half(self.arm_width_mm)
        cut_length = self.side_edge_chamfer_mm * SQRT_TWO + 2
        horizontal_x = horizontal - self.side_edge_chamfer_mm - DIAGONAL
        vertical_y = half_width - self.side_edge_chamfer_mm - DIAGONAL
        wedge_frames = (
            ((horizontal_x, half_width + DIAGONAL, 0), (90, 0, 45), cut_length),
            ((horizontal_x, -half_width - DIAGONAL, 0), (90, 0, -45), -cut_length),
            ((0, vertical_y, -vertical - DIAGONAL), (0, 45, 90), cut_length),
            ((0, -vertical_y, -vertical - DIAGONAL), (180, 45, -90), -cut_length),
        )
        for origin, rotation, distance in wedge_frames:
            wedge = Polygon2D([
                (-relief - 1, -1), (1, -1), (1, relief + 1),
            ]).extrude(distance)
            body = body - wedge.rotate(
                x=rotation[0], y=rotation[1], z=rotation[2]
            ).move(*origin)

        # Four seats, each with a flat recess, countersink and two edge flats.
        first = self.material_thickness_mm + self.bolt_offset_mm
        second = first + self.bolt_spacing_mm
        y = self.bolt_y_offset_mm
        through_d = self.bolt_diameter_mm + self.bolt_clearance_mm
        head_d = self.head_diameter_mm + self.head_clearance_mm
        recess = self.head_recess_mm
        edge_relief = self.bolt_hole_edge_relief_mm

        for position in (first, second):
            for outside, entry, inside, inward, outward in (
                ((position, y, wall), (position, y, wall - recess),
                 (position, y, 0), Vector(0, 0, -1), Vector(0, 0, 1)),
                ((-wall, y, -position), (-wall + recess, y, -position),
                 (0, y, -position), Vector(1, 0, 0), Vector(-1, 0, 0)),
            ):
                body = body + Hole(
                    d=head_d, depth=recess, direction=inward,
                ).at(*outside)
                body = body + CountersinkHole(
                    d=through_d, countersink_d=head_d, countersink_angle=90,
                    depth=wall - recess, direction=inward,
                ).at(*entry)
                body = body + Hole(
                    d=head_d + 2 * edge_relief, depth=edge_relief, direction=inward,
                ).at(*outside)
                body = body + Hole(
                    d=through_d + 2 * edge_relief, depth=edge_relief, direction=outward,
                ).at(*inside)

        return body


model = CornerBracket()
