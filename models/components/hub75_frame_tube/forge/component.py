"""Purchased aluminum frame tube, centered along local X."""
from forge import Circle2D, Direction, Plane, Sketch, component

OUTER_DIAMETER_MM = 10
WALL_MM = 1

@component
class Hub75FrameTube10mm:
    length_mm = 360

    def build(self):
        inner_diameter_mm = OUTER_DIAMETER_MM - 2 * WALL_MM
        with Sketch("Annular tube section", plane=Plane.YZ) as sketch:
            Circle2D(d=OUTER_DIAMETER_MM)
            Circle2D(d=inner_diameter_mm)
        body = sketch.extrude(self.length_mm, dir=Direction.BOTH)
        return body
