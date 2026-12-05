"""Reusable geometry for the wooden HUB75 cabinet; no presentation policy."""
from forge import Anchor, Box, Direction, Edges, Plane, Polygon2D, Sketch, component


@component
class Board:
    width_mm = 100.0
    depth_mm = 100.0
    height_mm = 100.0
    corner_radius_mm = 0.0
    _rounded_edge = None

    def build(self):
        board = Box(self.width_mm, self.depth_mm, self.height_mm,
                    anchor=Anchor.FRONT_BOTTOM)
        if self._rounded_edge == "bottom":
            return board.fillet(
                self.corner_radius_mm,
                edges=Edges.from_anchor(Anchor.BOTTOM_LEFT)
                + Edges.from_anchor(Anchor.BOTTOM_RIGHT),
            )
        if self._rounded_edge == "top":
            return board.fillet(
                self.corner_radius_mm,
                edges=Edges.from_anchor(Anchor.TOP_LEFT)
                + Edges.from_anchor(Anchor.TOP_RIGHT),
            )
        return board


@component
class GlassStrip:
    length_mm = 844.0
    width_mm = 12.0
    depth_mm = 12.0

    def build(self):
        half_length = self.length_mm / 2
        with Sketch("Profile", plane=Plane.XZ) as profile:
            Polygon2D([
                (-half_length, 0), (half_length, 0),
                (half_length - self.width_mm, self.width_mm),
                (-half_length + self.width_mm, self.width_mm),
            ])
        # Forge XZ normal is -Y; the source strip occupies +Y.
        return profile.extrude(self.depth_mm, dir=Direction.NEGATIVE)
