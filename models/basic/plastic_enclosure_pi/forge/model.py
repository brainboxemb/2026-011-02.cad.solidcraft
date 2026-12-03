"""First native qualification slice: rounded open shell and floor vents.

Full Pi enclosure, including bosses, rim and connector cuts and engraving,
remains in migration. Do not enable this incomplete owner.
"""

from forge import (
    BOTTOM, Axis, Box, Direction, Edges, Faces, Rectangle2D, Sketch, component,
)


@component
class PlasticEnclosurePi:
    material = None
    appearance = None

    board_width_mm = 85
    board_depth_mm = 56
    height_mm = 24
    wall_mm = 2
    corner_radius_mm = 5

    CASE_ALLOWANCE_MM = 10
    VENT_WIDTH_MM = 5
    VENT_LENGTH_MM = 28
    VENT_PITCH_MM = 7
    VENT_COUNT = 5

    def build(self):
        enclosure = Box(
            self.board_width_mm + self.CASE_ALLOWANCE_MM,
            self.board_depth_mm + self.CASE_ALLOWANCE_MM,
            self.height_mm,
            anchor=BOTTOM,
            name="PlasticEnclosurePi",
        )
        enclosure = enclosure.fillet(self.corner_radius_mm, edges=Edges.VERTICAL)
        enclosure = enclosure.shell(self.wall_mm, open=Faces.TOP)

        # The exterior underside is a unique actual face. Its local Y is
        # reversed relative to the original interior XY floor coordinates.
        with Sketch("Floor vents", plane=enclosure.face(Faces.BOTTOM)) as vents:
            seed = Rectangle2D(
                self.VENT_WIDTH_MM, self.VENT_LENGTH_MM
            ).move(x=-22, y=16.5)
            vents.linear_pattern(
                seed,
                count=self.VENT_COUNT,
                spacing=self.VENT_PITCH_MM,
                direction=Axis.X,
            )
        enclosure = enclosure - vents.extrude(
            self.wall_mm, dir=Direction.NEGATIVE
        )

        if self.material is not None:
            enclosure = enclosure.with_material(**self.material)
        if self.appearance is not None:
            enclosure = enclosure.with_appearance(self.appearance)
        return enclosure


PETG = {
    "name": "PETG",
    "density_g_cm3": 1.27,
    "color": "#2a8696",
}

model = PlasticEnclosurePi(material=PETG)
