"""Sample plate: three native sketches and one applied hole-cut pattern."""
from forge import Circle2D, Cylinder, Edges, Faces, Rectangle2D, Sketch, component, half


@component
class SamplePlate:
    width_mm = 80
    depth_mm = 50
    thickness_mm = 8

    def build(self):
        with Sketch("Base") as base:
            Rectangle2D(self.width_mm, self.depth_mm)
        plate = base.extrude(self.thickness_mm)
        plate = plate.fillet(6, edges=Edges.VERTICAL)

        with Sketch("Holes", plane=plate.face(Faces.TOP)) as holes:
            Circle2D(d=8).move(x=-half(self.width_mm - 24))
        source_cut = holes.extrude(through_all=True)
        plate = plate - source_cut
        plate = plate.rectangular_pattern(
            source_cut, count=(2, 1), spacing=(self.width_mm - 24, 1)
        )

        plate = plate + Cylinder(d=24, h=14).on(plate.face(Faces.TOP))

        with Sketch("Bore", plane=plate.face(Faces.TOP)) as bore:
            Circle2D(d=12)
        return plate - bore.extrude(through_all=True)


model = SamplePlate.instance()
