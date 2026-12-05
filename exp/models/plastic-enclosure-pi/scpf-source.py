"""Native parametric Raspberry Pi 4 enclosure, restoring the intended ports and original floor ventilation."""

from forge import (
    BOTTOM, Axis, Box, Circle2D, Edges, Faces, Rectangle2D, Sketch, Text2D, component,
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
    VENT_WIDTH_MM = 3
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

        # Sketch pattern: four annular mounting posts on the floor.
        # Both concentric circles use the same 2 x 2 rectangular grid.
        with Sketch("Mounting posts", plane=enclosure.face(Faces.INNER_BOTTOM)) as posts:
            outer = Circle2D(d=6).move(x=-39, y=-24.5)
            bore = Circle2D(d=2.5).move(x=-39, y=-24.5)
            posts.rectangular_pattern(outer, count=(2, 2), spacing=(58, 49))
            posts.rectangular_pattern(bore, count=(2, 2), spacing=(58, 49))

        # Patterned nested circles currently require annular profile selection.
        enclosure = enclosure + posts.extrude(
            4, profiles=[(-37, -24.5), (21, -24.5), (-37, 24.5), (21, 24.5)]
        )

        # Original connector centers before SCPF Change0018 changed the
        # rectangle origin from lower-left to center.
        with Sketch("Pi ports", plane=enclosure.face(Faces.OUTER_FRONT)) as ports:
            Rectangle2D(10, 4).move(x=-31.3, y=9.5)
            Rectangle2D(8, 4).move(x=-16.5, y=9.5)
            Rectangle2D(8, 4).move(x=-3, y=9.5)
        enclosure = enclosure - ports.extrude(-self.wall_mm)

        with Sketch("USB and Ethernet", plane=enclosure.face(Faces.OUTER_RIGHT)) as end_ports:
            Rectangle2D(50,14).move(x=0,y=15)
        enclosure = enclosure - end_ports.extrude(-self.wall_mm)

        # Original SolidCraft saved design: five 28 x 3 mm slots, long
        # axis X, repeated along Y. The underside reverses local Y.
        with Sketch("Floor vents", plane=enclosure.face(Faces.OUTER_BOTTOM)) as vents:
            seed = Rectangle2D(
                self.VENT_LENGTH_MM, self.VENT_WIDTH_MM
            ).move(x=-8, y=-14)
            vents.linear_pattern(
                seed,
                count=self.VENT_COUNT,
                spacing=self.VENT_PITCH_MM,
                direction=Axis.Y,
            )
        enclosure = enclosure - vents.extrude(through_all=True)

        # Engrave from the top opening to the inner floor. The rim plane
        # stays unique when the annular posts divide the floor face.
        with Sketch("Pi 4 engraving", plane=enclosure.face(Faces.RIM_TOP)) as label:
            Text2D("Pi 4",height=6,font="DejaVu Sans Bold").move(x=-9,y=18)
        enclosure = enclosure - label.extrude(-(self.height_mm - self.wall_mm + 0.6))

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
