"""Full source-parity candidate; independent STEP and saved-edit qualification required."""

from forge import (
    BOTTOM, Axis, Boss, Box, Direction, Edges, Faces, Rectangle2D, Sketch, Text2D, component,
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

        # Original native point pick propagated along the tangent outer rim.
        enclosure = enclosure.fillet(1, edges=Edges.between(Faces.OUTER_BACK, Faces.RIM_TOP), tangent_chain=True)

        # Native bosses on the observed shell inner-floor lineage.
        for x,y in ((-39,-24.5),(19,-24.5),(-39,24.5),(19,24.5)):
            enclosure = enclosure + Boss(d=6,h=4,hole_d=2.5).on(
                enclosure.face(Faces.INNER_BOTTOM), x=x, y=y
            )

        # Preserve the measured production replay centers, not its misleading
        # source offset comments. Use exact exterior shell faces.
        with Sketch("Pi ports", plane=enclosure.face(Faces.OUTER_FRONT)) as ports:
            for x,width in ((-36.3,10),(-20.5,8),(-7,8)):
                Rectangle2D(width,4).move(x=x,y=7.5)
        enclosure = enclosure - ports.extrude(-self.wall_mm)

        with Sketch("USB and Ethernet", plane=enclosure.face(Faces.OUTER_RIGHT)) as end_ports:
            Rectangle2D(50,14).move(x=-25,y=8)
        enclosure = enclosure - end_ports.extrude(-self.wall_mm)

        # The exterior underside is a unique actual face. Its local Y is
        # reversed relative to the original interior XY floor coordinates.
        with Sketch("Floor vents", plane=enclosure.face(Faces.OUTER_BOTTOM)) as vents:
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

        # Engraving last: the remaining floor can split at glyph counters.
        with Sketch("Pi 4 engraving", plane=enclosure.face(Faces.INNER_BOTTOM)) as label:
            Text2D("Pi 4",height=6,font="DejaVu Sans Bold").move(x=-9,y=18)
        enclosure = enclosure - label.extrude(-0.6)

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
