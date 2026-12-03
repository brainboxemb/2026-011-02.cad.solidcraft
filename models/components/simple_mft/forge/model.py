"""Simple MFT worktop; centered XY, underside at local Z=0.

Retain the existing photo-derived layout. Underside fixing holes are
intentionally deferred until the actual worktop has been measured.
"""

from math import sqrt

from forge import (
    BOTTOM, Axis, Box, Circle2D, Edges, Faces, Sketch, SlotCenterToCenter2D,
    Vector, component,
)


@component
class SimpleMFT:
    material = None
    appearance = None

    width_mm = 805
    depth_mm = 555
    thickness_mm = 18
    hole_diameter_mm = 20
    hole_pitch_mm = 76
    corner_chamfer_mm = 20

    COLUMNS = 9
    ROWS = 7
    SLOT_WIDTH_MM = 24
    SLOT_CENTER_DISTANCE_MM = 80

    def build(self):
        board = Box(
            self.width_mm,
            self.depth_mm,
            self.thickness_mm,
            anchor=BOTTOM,
        )

        pitch_mm = self.hole_pitch_mm

        # Keep all 63 sketch circles; cut only the 59 dog-hole profiles.
        # Zero-based indices: four diagonal ring-2 positions.
        with Sketch("Dog holes", plane=board.face(Faces.TOP)) as holes:
            seed = Circle2D(d=self.hole_diameter_mm)
            grid = holes.rectangular_pattern(
                seed,
                count=(self.COLUMNS, self.ROWS),
                spacing=pitch_mm,
                alignment="center",
            )

        board = board - holes.extrude(
            through_all=True,
            profiles=grid.exclude([(2, 1), (2, 5), (6, 1), (6, 5)]),
        )

        # Inner slot begins at grid ring 1. Outer slot ends at ring 3.
        # One native seed, one diagonal linear pattern, three mirrors.
        along_axis = self.SLOT_CENTER_DISTANCE_MM / sqrt(2)
        slot_spacing_mm = 2 * sqrt(2) * pitch_mm - self.SLOT_CENTER_DISTANCE_MM

        with Sketch("Clamp slots", plane=board.face(Faces.TOP)) as slots:
            master_slot = SlotCenterToCenter2D(
                (0, 0),
                (along_axis, along_axis),
                self.SLOT_WIDTH_MM,
            ).move(x=pitch_mm, y=pitch_mm)

            upper_right = slots.linear_pattern(
                master_slot,
                count=2,
                spacing=slot_spacing_mm,
                direction=Vector(1, 1, 0),
            )
            upper_left = slots.mirror(upper_right, Axis.Y)
            slots.mirror(upper_right, Axis.X)
            slots.mirror(upper_left, Axis.X)

        board = board - slots.extrude(through_all=True)

        board = board.chamfer(self.corner_chamfer_mm, edges=Edges.VERTICAL)

        if self.material is not None:
            board = board.with_material(**self.material)
        if self.appearance is not None:
            board = board.with_appearance(self.appearance)
        return board


# Material selection belongs to the standalone consumer, not the geometry.
MDF = {
    "name": "MDF",
    "density_g_cm3": 0.70,
    "color": "#C8A46A",
}

model = SimpleMFT(material=MDF)
