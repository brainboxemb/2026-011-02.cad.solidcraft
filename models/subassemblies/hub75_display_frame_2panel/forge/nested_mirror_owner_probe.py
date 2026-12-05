"""Independent nested owner collision / mirror diagnostic on S97."""
from forge import Assembly, Component, Plane, Rectangle2D, Sketch


with Assembly("Display") as model:
    with Assembly("Mechanical") as mechanical:
        with Component("First") as first:
            with Sketch("Profile") as profile:
                Rectangle2D(10, 8)
            profile.extrude(3, name="Corner")
        with Component("Second") as second:
            with Sketch("Profile") as profile:
                Rectangle2D(12, 6)
            profile.extrude(4, name="Corner").mirror(Plane.YZ)
        linked = second.copy(name="Linked")
        first.at(x=-40)
        second.at(x=40)
        linked.at(x=80)
