"""One purchased HUB75 panel with optional geometric detail.

Local XY is the panel face; Z is depth from the front face.
The Basic and Detailed representations use the same local datum.
"""
from enum import Enum
from math import sqrt
from forge import (
    Anchor, ArcTo, Box, Close, Cylinder, Direction, Hole, LineTo,
    Path2D, Plane, Polygon2D, Sketch, Start, TaperedBox, Vector,
    component,
)

SIDE_SCALE = 0.998125
END_SCALE = 0.999094
Q = sqrt(0.5)
MOUNT_OUTER_MM = 8.5
MOUNT_PROUD_MM = 0.5
RELIEF_DIAMETER_MM = 10
RELIEF_DEPTH_MM = 0.8
BOSS_DIAMETER_MM = 14
RECESS_DIAMETER_MM = 10
RECESS_DEPTH_MM = 2.5
BOSS_BORE_DIAMETER_MM = 2.5
BOSS_BORE_DEPTH_MM = 10
BOSS_OFFSET_MM = 11
PIN_DIAMETER_MM = 3
PIN_HEIGHT_MM = 3


class RenderDetail(Enum):
    BASIC = "basic"
    DETAILED = "detailed"


@component
class Hub75Panel:
    render_detail = RenderDetail.DETAILED

    width_mm = 159.7
    height_mm = 319.71
    depth_mm = 14.5
    front_depth_mm = 2
    rear_inset_mm = 1.25
    rear_side_rail_mm = 12.5
    rear_crossbar_mm = 20
    rear_end_rail_mm = 10.75
    mount_x_mm = 72
    mount_y_mm = 152
    hole_diameter_mm = 3

    def build(self):
        if self.render_detail == RenderDetail.BASIC:
            return Box(self.width_mm, self.height_mm, self.depth_mm,
                       anchor=Anchor.BOTTOM).with_appearance("#242B32")
        if self.render_detail != RenderDetail.DETAILED:
            raise ValueError("Unsupported HUB75 panel render detail")

        # The panel owns its housing and every geometric detail directly.
        self._housing().with_appearance("#B8B8B8")

        # Rear data connector envelopes, including the shallow recess.
        data_z = self.front_depth_mm + 0.63
        for y in (-113.5, 113.5):
            data = Box(27.90, 9.50, 10.64, anchor=Anchor.BOTTOM).at(y=y, z=data_z)
            recess = Box(21.762, 5.89, 0.80, anchor=Anchor.BOTTOM).at(
                y=y, z=data_z + 10.24)
            data = data - recess

        # Rear power connector envelope.
        Box(13, 20, 7, anchor=Anchor.BOTTOM).at(
            x=self.width_mm * (0.5 - 53 / 160),
            y=self.height_mm * (128 / 320 - 0.5),
            z=self.front_depth_mm + 1,
        )

        # White printed orientation marks, not separate components.
        lower_y = (
            self.rear_end_rail_mm * END_SCALE + self.height_mm / 4
            - self.rear_crossbar_mm * END_SCALE / 2
        ) / 2 - self.height_mm / 2
        right_x = self.width_mm / 2 - self.rear_side_rail_mm * SIDE_SCALE - 21
        for label, y in (("Upper", 113.5), ("Lower", lower_y)):
            with Sketch(f"{label} down mark", plane=Plane.XY,
                        offset=self.front_depth_mm) as mark:
                Polygon2D([
                    (-1.68, 7.56), (1.68, 7.56), (1.68, -2.10),
                    (4.20, -2.10), (0, -7.56), (-4.20, -2.10), (-1.68, -2.10),
                ]).move(x=-38, y=y)
            mark.extrude(0.10).with_appearance("#FFFFFF")

        for label, y in (("Upper", self.height_mm / 8), ("Lower", lower_y)):
            with Sketch(f"{label} right mark", plane=Plane.XY,
                        offset=self.front_depth_mm) as mark:
                Polygon2D([
                    (-9, -2), (-9, 2), (2.5, 2), (2.5, 5),
                    (9, 0), (2.5, -5), (2.5, -2),
                ]).move(x=right_x, y=y)
            mark.extrude(0.10).with_appearance("#FFFFFF")

    def _housing(self):
        # Equal inset on all four sides: one native drafted upper extrusion.
        body = TaperedBox(
            self.width_mm, self.height_mm, self.depth_mm,
            from_z=self.front_depth_mm, inset=self.rear_inset_mm,
            anchor=Anchor.BOTTOM, name="Box",
        )
        h = self.height_mm/2
        q = h/2
        rib = self.rear_crossbar_mm*END_SCALE/2
        rail = self.rear_end_rail_mm*END_SCALE
        # S95 supports one native cut for all four disconnected bay profiles.
        with Sketch("Four rear electronics bays", plane=Plane.XY, offset=self.depth_mm) as bays:
            for bottom,top in ((-h+rail,-q-rib),(-q+rib,-rib),(rib,q-rib),(q+rib,h-rail)):
                self._bay(bottom,top)
        body = body - bays.extrude(self.depth_mm-self.front_depth_mm,dir=Direction.NEGATIVE)
        # Reproduce the original alternating relief and mount-tube order.
        mounts = tuple((x,y) for x in (-self.mount_x_mm,self.mount_x_mm)
                       for y in (-self.mount_y_mm,0,self.mount_y_mm))
        for x,y in mounts:
            body = body + self._hole(RELIEF_DIAMETER_MM,RELIEF_DEPTH_MM,x,y,self.depth_mm)
            body = body + Cylinder(d=MOUNT_OUTER_MM,
                h=self.depth_mm+MOUNT_PROUD_MM-self.front_depth_mm,
                anchor=Anchor.BOTTOM).at(x=x,y=y,z=self.front_depth_mm)
        # Correct v2 middle pair: +X/+11 and -X/-11.
        for x,y in ((-self.mount_x_mm,-self.mount_y_mm+BOSS_OFFSET_MM),
                    (self.mount_x_mm,-self.mount_y_mm+BOSS_OFFSET_MM),
                    (self.mount_x_mm,BOSS_OFFSET_MM),(-self.mount_x_mm,-BOSS_OFFSET_MM),
                    (-self.mount_x_mm,self.mount_y_mm-BOSS_OFFSET_MM),
                    (self.mount_x_mm,self.mount_y_mm-BOSS_OFFSET_MM)):
            length=RECESS_DEPTH_MM+BOSS_BORE_DEPTH_MM
            body = body + Cylinder(d=BOSS_DIAMETER_MM,h=length,anchor=Anchor.BOTTOM).at(
                x=x,y=y,z=self.depth_mm-length)
            body = body + self._hole(RECESS_DIAMETER_MM,RECESS_DEPTH_MM,x,y,self.depth_mm)
            body = body + self._hole(BOSS_BORE_DIAMETER_MM,BOSS_BORE_DEPTH_MM,x,y,
                                     self.depth_mm-RECESS_DEPTH_MM)
        for x,y in ((75,110),(-75,-110)):
            body = body + Cylinder(d=PIN_DIAMETER_MM,h=PIN_HEIGHT_MM,anchor=Anchor.BOTTOM).at(
                x=x,y=y,z=self.depth_mm)
        for x,y in mounts:
            body = body + self._hole(self.hole_diameter_mm,
                self.depth_mm+MOUNT_PROUD_MM-self.front_depth_mm,x,y,self.depth_mm+MOUNT_PROUD_MM)
        # Exact two side wedges, preserving the original trim after the bosses.
        half=self.width_mm/2
        for sign,label in ((-1,"Left"),(1,"Right")):
            with Sketch(f"{label} panel side trim",plane=Plane.XZ) as trim:
                Polygon2D([(sign*x,z) for x,z in (
                    (half,self.front_depth_mm),(half-self.rear_inset_mm,self.depth_mm),
                    (half+5,self.depth_mm),(half+5,self.front_depth_mm),
                )])
            body=body-trim.extrude(self.height_mm+2,dir=Direction.BOTH)
        return body

    def _hole(self,diameter,depth,x,y,z):
        # The source records three different entry levels; keep the explicit
        # component-local source datums until a stable generated-face selector
        # is available for all the partially trimmed bosses.
        return Hole(d=diameter,depth=depth,direction=Vector(0,0,-1)).at(x,y,z)

    def _bay(self,bottom,top):
        """One 16-segment source profile; exact quarter-circle transitions."""
        r=5*self.width_mm/160
        inner=self.width_mm/2-self.rear_side_rail_mm*SIDE_SCALE
        x=inner-r
        n=15*self.width_mm/160
        t=3*self.height_mm/320
        Path2D([
            Start(-x,bottom), LineTo(-n-t,bottom), LineTo(-n,bottom-t),
            LineTo(n,bottom-t), LineTo(n+t,bottom), LineTo(x,bottom),
            ArcTo(through=(x+Q*r,bottom+r-Q*r),end=(inner,bottom+r)),
            LineTo(inner,top-r),
            ArcTo(through=(x+Q*r,top-r+Q*r),end=(x,top)),
            LineTo(n+t,top),LineTo(n,top+t),LineTo(-n,top+t),
            LineTo(-n-t,top),LineTo(-x,top),
            ArcTo(through=(-x-Q*r,top-r+Q*r),end=(-inner,top-r)),
            LineTo(-inner,bottom+r),
            ArcTo(through=(-x-Q*r,bottom+r-Q*r),end=(-x,bottom)),Close(),
        ])
