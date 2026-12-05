"""Reusable measured v2 HUB75 housing in stable local XY/Z coordinates.

The retained source's final presentation rotation is not part of this body.
Separate connector envelopes and orientation marks are future work.
"""
from math import sqrt
from forge import (
    Anchor, ArcTo, Box, Close, Cylinder, Direction, Hole, LineTo, Loft,
    Path2D, Plane, Polygon2D, Rectangle2D, Sketch, Start, Vector, component,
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


class HousingGeometry:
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
    material = None

    def build(self):
        # Straight front and exact two-section rear loft.
        body = Box(self.width_mm, self.height_mm, self.front_depth_mm,
                   anchor=Anchor.BOTTOM)
        with Sketch("Panel rear start", plane=Plane.XY, offset=self.front_depth_mm) as start:
            Rectangle2D(self.width_mm, self.height_mm)
        with Sketch("Panel rear perimeter", plane=Plane.XY, offset=self.depth_mm) as end:
            Rectangle2D(self.width_mm-2*self.rear_inset_mm,
                        self.height_mm-2*self.rear_inset_mm)
        body = body + Loft([start,end])
        h = self.height_mm/2
        q = h/2
        rib = self.rear_crossbar_mm*END_SCALE/2
        rail = self.rear_end_rail_mm*END_SCALE
        # S87 cannot directly apply the detached four-profile cut and
        # defers the composite top reference. Keep exact source loops, but
        # use one finite tool per disconnected bay until those gates close.
        for index,(bottom,top) in enumerate((
            (-h+rail,-q-rib),(-q+rib,-rib),(rib,q-rib),(q+rib,h-rail),
        ),1):
            with Sketch(f"Rear electronics bay {index}", plane=Plane.XY,
                        offset=self.depth_mm) as bay:
                self._bay(bottom,top)
            body = body - bay.extrude(self.depth_mm-self.front_depth_mm,dir=Direction.NEGATIVE)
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
        if self.material is not None:
            body=body.with_material(**self.material)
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


HOUSING_MATERIAL = {"name":"HUB75 housing", "density_g_cm3":1.20, "color":"#B8B8B8"}
Hub75PanelHousing = component(name="Hub75PanelHousing")(HousingGeometry)
