"""Purchased aluminum frame tube, centered along local X."""
from forge import Circle2D, Direction, Plane, Sketch, component

OUTER_DIAMETER_MM = 10
WALL_MM = 1

ALUMINIUM = {
    "name": "Aluminium",
    "density_g_cm3": 2.70,
    "color": "#C4C8CB",
}


@component
class Hub75FrameTube10mm:
    length_mm = 360
    material = None

    def build(self):
        inner_diameter_mm = OUTER_DIAMETER_MM - 2 * WALL_MM
        with Sketch("Annular tube section", plane=Plane.YZ) as sketch:
            Circle2D(d=OUTER_DIAMETER_MM)
            Circle2D(d=inner_diameter_mm)
        body = sketch.extrude(self.length_mm, dir=Direction.BOTH)
        if self.material is not None:
            body = body.with_material(**self.material)
        return body


model = Hub75FrameTube10mm(material=ALUMINIUM)
