"""One reusable guide rail; fixed source cross-section, editable length."""
from enum import Enum

from forge import Direction, Plane, Polygon2D, Sketch, component

from models.components.guide_rail.scpf.profiles import festool, makita


class GuideRailProfile(Enum):
    FESTOOL = "festool"
    MAKITA = "makita"


@component
class GuideRail:
    length_mm = 600
    profile = GuideRailProfile.FESTOOL

    def build(self):
        if self.profile == GuideRailProfile.FESTOOL:
            points = festool.POINTS
        elif self.profile == GuideRailProfile.MAKITA:
            points = makita.POINTS
        else:
            raise ValueError("Unsupported guide rail profile")

        with Sketch("Guide rail cross-section", plane=Plane.XZ) as sketch:
            Polygon2D(points)

        return sketch.extrude(self.length_mm, dir=Direction.BOTH)
