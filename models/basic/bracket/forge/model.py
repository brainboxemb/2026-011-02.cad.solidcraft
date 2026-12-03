from forge import (
    Close, Direction, Edges, Hole, Left, Path2D, Plane,
    Right, Sketch, Start, Up, half,
)

length_mm = 40
height_mm = 30
width_mm = 60
thickness_mm = 6
fillet_mm = 2

hole_diameter_mm = 8
hole_x_mm = 25
hole_offset_mm = 15
hole_y_mm = half(width_mm) - hole_offset_mm

# Profile in world XZ, viewed with +Z up (same geometry as the sketch).
# Local Up goes toward world -Z; extrusion is along world +/-Y.
#
# (0, 0)       (1) Right / +X
#    A ----------------------------> B
#    ^                               | (2) Up
#    | (6) Close / local Down        v
#    |           D <---------------- C
#    |           |     (3) Left
#    |           | (4) Up
#    |           v
#    F <-------- E
#       (5) Left
#
# +Z is upward on this drawing; the profile extends toward -Z.
with Sketch("Profile", plane=Plane.XZ) as sketch:
    Path2D([
        Start(0, 0),
        Right(length_mm, name="bottom"),
        Up(thickness_mm, name="outer"),
        Left(length_mm - thickness_mm, name="shoulder"),
        Up(height_mm - thickness_mm, name="inner"),
        Left(thickness_mm, name="top"),
        Close(name="back"),
    ])

body = sketch.extrude(width_mm, dir=Direction.BOTH)
body = body.fillet(fillet_mm, edges=Edges.between("outer", "shoulder"))

body = body + Hole(d=hole_diameter_mm, through_all=True).at(hole_x_mm, -hole_y_mm, 0)
body = body + Hole(d=hole_diameter_mm, through_all=True).at(hole_x_mm, hole_y_mm, 0)
