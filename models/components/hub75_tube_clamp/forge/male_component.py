"""Male dovetail clamp: final active Free source profile, not suppressed trials."""
from forge import Direction, Plane, Polygon2D, Sketch, component
from models.components.hub75_tube_clamp.forge.common import (
    DOVE_DEPTH_MM, DOVE_GROOVE_FLAT_MM, DOVE_HEAD_MM, DOVE_LAND_HEAD_MM,
    DOVE_LAND_ROOT_MM, DOVE_ROUND_MM, DOVE_RUN_MM, FreeClampGeometry,
)

DOVE_NECK_MM = DOVE_HEAD_MM-2*(DOVE_DEPTH_MM-DOVE_LAND_ROOT_MM-DOVE_LAND_HEAD_MM)


class Hub75TubeClampMaleFreeDefinition(FreeClampGeometry):
    def build(self):
        body = self.ring()
        datum = self.dovetail_datum()
        root = -datum-DOVE_LAND_ROOT_MM
        groove = root+DOVE_GROOVE_FLAT_MM
        transition = root+(DOVE_HEAD_MM-DOVE_NECK_MM)/2
        outer = -datum-DOVE_DEPTH_MM
        web = -self.web_front()
        h, n = DOVE_HEAD_MM/2, DOVE_NECK_MM/2
        with Sketch("Male dovetail with flat groove bottoms", plane=Plane.XZ,
                    offset=DOVE_RUN_MM/2) as dovetail:
            Polygon2D([
                (outer+DOVE_ROUND_MM,h), (outer+DOVE_LAND_HEAD_MM,h),
                (root,n), (groove,n), (transition,h), (web,h),
                (web,-h), (transition,-h), (groove,-n), (root,-n),
                (outer+DOVE_LAND_HEAD_MM,-h), (outer+DOVE_ROUND_MM,-h),
                (outer,-h+DOVE_ROUND_MM), (outer,h-DOVE_ROUND_MM),
            ])
        body = body + dovetail.extrude(DOVE_RUN_MM, dir=Direction.NEGATIVE)
        middle = root+DOVE_GROOVE_FLAT_MM/2
        limit = groove+(h-n+0.1)
        for sign, side in ((-1, "Lower"), (1, "Upper")):
            with Sketch(f"{side} 45 degree flank correction", plane=Plane.XZ,
                        offset=DOVE_RUN_MM/2+0.1) as correction:
                Polygon2D([(x,sign*z) for x,z in (
                    (middle,n+0.05), (groove,n), (limit,h+0.1), (middle,h+0.1),
                )])
            body = body - correction.extrude(DOVE_RUN_MM+0.2, dir=Direction.NEGATIVE)
        return body


Hub75TubeClampMaleFree = component(name="Hub75TubeClampMaleFree")(Hub75TubeClampMaleFreeDefinition)
