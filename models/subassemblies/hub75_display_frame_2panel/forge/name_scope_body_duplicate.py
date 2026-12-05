"""Minimal independent local explicit body-name reproduction (#473)."""
from forge import Component, Plane, Rectangle2D, Sketch


with Component("Assembly") as model:
    with Component("First") as first:
        with Sketch("Profile",plane=Plane.XY) as profile:
            Rectangle2D(10,8)
        profile.extrude(3,name="LocalBody")
    first.at(x=-40)
    first.copy(name="Linked").at(x=0)
    with Component("Second") as second:
        with Sketch("Profile",plane=Plane.XY) as profile:
            Rectangle2D(12,6)
        profile.extrude(4,name="LocalBody")
    second.at(x=40)
