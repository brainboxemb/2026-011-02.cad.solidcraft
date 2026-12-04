"""Source-faithful loose tube clamp, shared by both Free interfaces."""
from math import sqrt

from forge import ArcTo, Close, Path2D, Plane, Sketch, Start

CLAMP_WALL_MM = 2
CLAMP_WIDTH_MM = 12
DOVE_RUN_MM = 16
DOVE_HEAD_MM = 12
DOVE_DEPTH_MM = 2.05
DOVE_LAND_ROOT_MM = 0.65
DOVE_LAND_HEAD_MM = 0.8
DOVE_ROUND_MM = 0.2
DOVE_GROOVE_FLAT_MM = 0.4
# The source has a fixed 90-degree opening and 45-degree dovetail flanks.
DIAGONAL = sqrt(0.5)


class FreeClampGeometry:
    """Two public dimensions; the Free bore is derived, not independently edited."""

    tube_d_mm = 10
    clamp_interference_mm = 0.4

    def ring(self):
        r = (self.tube_d_mm - self.clamp_interference_mm) / 2
        outer = r + CLAMP_WALL_MM
        mid = r + CLAMP_WALL_MM/2
        q = DIAGONAL
        # Both major arcs traverse the rear 270 degrees. Each rounded lip
        # is a semicircle of radius wall/2, tangent to inner and outer arcs.
        with Sketch("Open clamp ring", plane=Plane.XY, offset=-CLAMP_WIDTH_MM/2) as sketch:
            Path2D([
                Start(q*outer, q*outer),
                ArcTo(through=(-outer, 0), end=(q*outer, -q*outer)),
                ArcTo(through=(q*(mid+CLAMP_WALL_MM/2), -q*(mid-CLAMP_WALL_MM/2)),
                      end=(q*r, -q*r)),
                ArcTo(through=(-r, 0), end=(q*r, q*r)),
                ArcTo(through=(q*(mid+CLAMP_WALL_MM/2), q*(mid-CLAMP_WALL_MM/2)),
                      end=(q*outer, q*outer)),
                Close(),
            ])
        return sketch.extrude(CLAMP_WIDTH_MM, name="Clamp ring")

    def dovetail_datum(self):
        return self.tube_d_mm/2 + CLAMP_WALL_MM - self.clamp_interference_mm/2

    def web_front(self):
        return self.tube_d_mm/2 + 0.65
