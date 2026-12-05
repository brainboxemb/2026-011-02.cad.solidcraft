"""Native FlexBenchDog: worktop at Z=0, flex stem below, working head above."""

from forge import (
    Anchor, Cone, Cylinder, Edges, Faces, Plane, Polygon2D, Rectangle2D,
    Sketch, component, num,
)


def _logo_strip_points(p0, p1, width):
    """Fixed source logo: square-ended strips overlap at their junctions."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / length, dy / length
    px, py = -uy * width / 2, ux * width / 2
    ex, ey = ux * width / 2, uy * width / 2
    return (
        (x0 - ex + px, y0 - ey + py),
        (x1 + ex + px, y1 + ey + py),
        (x1 + ex - px, y1 + ey - py),
        (x0 - ex - px, y0 - ey - py),
    )


@component
class FlexBenchDog:
    hole_diameter_mm = 20.0
    interference_mm = 0.20
    rim_diameter_mm = 22.0
    slot_width_mm = 1.5
    slot_corner_radius_mm = 0.5

    ABOVE_WORKTOP_MM = 20.0
    RIM_THICKNESS_MM = 1.5
    RIM_SEAT_CHAMFER_MM = 1.0
    INSERTION_LENGTH_MM = 20.0
    SLOT_LENGTH_MM = 16.0
    TOP_CHAMFER_MM = 0.6
    BOTTOM_CHAMFER_MM = 1.0
    LOGO_LINE_WIDTH_MM = 0.6
    LOGO_DEPTH_MM = 0.6

    LOGO_SEGMENTS = (
        ((0.0, 4.0), (3.5, 2.0)),
        ((3.5, 2.0), (3.5, -2.0)),
        ((3.5, -2.0), (0.0, -4.0)),
        ((0.0, -4.0), (-3.5, -2.0)),
        ((-3.5, -2.0), (-3.5, 2.0)),
        ((-3.5, 2.0), (0.0, 4.0)),
        ((0.0, 0.0), (0.0, 4.0)),
        ((0.0, 0.0), (3.5, -2.0)),
        ((0.0, 0.0), (-3.5, -2.0)),
    )

    def build(self):
        # Stop collar: 45 degree lower seat.
        rim = Cylinder(d=self.rim_diameter_mm, h=self.RIM_THICKNESS_MM,
                       anchor=Anchor.BOTTOM, name="FlexBenchDog")
        rim = rim.chamfer(self.RIM_SEAT_CHAMFER_MM,
                          edges=Edges.from_faces(Faces.BOTTOM))

        upper = Cylinder(d=self.hole_diameter_mm,
                         h=self.ABOVE_WORKTOP_MM - self.RIM_THICKNESS_MM,
                         anchor=Anchor.BOTTOM).at(z=self.RIM_THICKNESS_MM)
        dog = rim + upper

        # One continuous native taper, not a series of steps.
        insert = Cone(d=self.hole_diameter_mm + self.interference_mm,
                      top_d=self.hole_diameter_mm, h=self.INSERTION_LENGTH_MM,
                      anchor=Anchor.BOTTOM).at(z=-self.INSERTION_LENGTH_MM)
        dog = dog + insert
        dog = dog.chamfer(self.BOTTOM_CHAMFER_MM,
                          edges=Edges.from_faces(Faces.BOTTOM))

        # Two separate cuts; a 4 mm solid root remains below the worktop.
        slot_span_mm = self.hole_diameter_mm + self.interference_mm + 2.0
        with Sketch("Flex slot X", plane=Plane.XY,
                    offset=-self.INSERTION_LENGTH_MM) as slot_x:
            Rectangle2D(slot_span_mm, self.slot_width_mm)
        dog = dog - slot_x.extrude(self.SLOT_LENGTH_MM)

        with Sketch("Flex slot Y", plane=Plane.XY,
                    offset=-self.INSERTION_LENGTH_MM) as slot_y:
            Rectangle2D(self.slot_width_mm, slot_span_mm)
        dog = dog - slot_y.extrude(self.SLOT_LENGTH_MM)

        # The four intersection edges are cut-created. Numeric initial
        # picks are limited to edge selection; saved edit persistence is
        # still an explicit qualification requirement.
        slot_half_mm = num(self.slot_width_mm / 2)
        slot_edge_z_mm = -self.INSERTION_LENGTH_MM + self.SLOT_LENGTH_MM / 2
        dog = dog.fillet(self.slot_corner_radius_mm, edges=[
            (slot_half_mm, slot_half_mm, slot_edge_z_mm),
            (-slot_half_mm, slot_half_mm, slot_edge_z_mm),
            (-slot_half_mm, -slot_half_mm, slot_edge_z_mm),
            (slot_half_mm, -slot_half_mm, slot_edge_z_mm),
        ])
        dog = dog.chamfer(self.TOP_CHAMFER_MM,
                          edges=[(num(self.hole_diameter_mm / 2), 0,
                                  self.ABOVE_WORKTOP_MM)])

        # Preserve the nine independently cut fixed source logo strips.
        for index, (p0, p1) in enumerate(self.LOGO_SEGMENTS, start=1):
            with Sketch(f"Top logo rib {index}", plane=Plane.XY,
                        offset=self.ABOVE_WORKTOP_MM) as rib:
                Polygon2D(_logo_strip_points(p0, p1, self.LOGO_LINE_WIDTH_MM))
            dog = dog - rib.extrude(-self.LOGO_DEPTH_MM)
        return dog


model = FlexBenchDog.instance()
