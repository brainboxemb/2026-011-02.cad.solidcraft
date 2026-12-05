"""Reusable fixed-size measured panel connector and orientation-mark envelopes.

The part origins are at each connector/mark center in XY and its bottom in Z.
Panel station placement remains the responsibility of the owning panel assembly.
"""
from forge import Anchor, Box, Polygon2D, Plane, Sketch, component

WHITE_INK = {"name":"Witte opdruk","density_g_cm3":1.2,"color":"#FFFFFF"}


class DataConnectorGeometry:
    def build(self):
        outer = Box(27.90,9.50,10.64,anchor=Anchor.BOTTOM)
        recess = Box(21.762,5.89,0.80,anchor=Anchor.BOTTOM).at(z=10.24)
        return outer-recess


class PowerConnectorGeometry:
    def build(self):
        # Source envelope is approximate; do not imply electrical detail.
        return Box(13,20,7,anchor=Anchor.BOTTOM)


class ArrowDownGeometry:
    def build(self):
        with Sketch("Down orientation mark",plane=Plane.XY) as sketch:
            Polygon2D([(-1.68,7.56),(1.68,7.56),(1.68,-2.10),(4.20,-2.10),
                       (0,-7.56),(-4.20,-2.10),(-1.68,-2.10)])
        return sketch.extrude(0.10).with_material(**WHITE_INK)


class ArrowRightGeometry:
    def build(self):
        with Sketch("Right orientation mark",plane=Plane.XY) as sketch:
            Polygon2D([(-9,-2),(-9,2),(2.5,2),(2.5,5),(9,0),(2.5,-5),(2.5,-2)])
        return sketch.extrude(0.10).with_material(**WHITE_INK)


DataConnector = component(name="DataConnector")(DataConnectorGeometry)
PowerConnector = component(name="PowerConnector")(PowerConnectorGeometry)
ArrowDown = component(name="ArrowDown")(ArrowDownGeometry)
ArrowRight = component(name="ArrowRight")(ArrowRightGeometry)
