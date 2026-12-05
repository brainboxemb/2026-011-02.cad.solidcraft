from forge import (
    Anchor,
    Axis,
    CountersinkHole,
    Cylinder,
    Direction,
    Edges,
    Faces,
    Plane,
    Polygon2D,
    Sketch,
    Vector,
    cadmath,
    num,
)

overall_height_mm = 57
thickness_mm = 15
rib_mm = 6
opening_width_mm = 20
opening_depth_mm = 25
short_tip_rise_mm = 10
short_outer_height_mm = 16

hole_diameter_mm = 4.2
upper_hole_from_top_mm = 10
lower_hole_from_bottom_mm = 17
front_hole_chamfer_mm = 1
rear_hole_relief_mm = 0.3
tool_access_diameter_mm = 8

face_chamfer_mm = 1.5
profile_fillet_mm = 2
window_fillet_mm = 2

crossbar_z_mm = overall_height_mm - opening_depth_mm
right_inner_x_mm = rib_mm + opening_width_mm
right_outer_x_mm = right_inner_x_mm + rib_mm
right_top_z_mm = crossbar_z_mm + short_tip_rise_mm
right_outer_bottom_z_mm = right_top_z_mm - short_outer_height_mm

diagonal_offset_mm = rib_mm * cadmath.sqrt(2)
window_top_z_mm = crossbar_z_mm - rib_mm
window_left_bottom_z_mm = diagonal_offset_mm
window_right_top_x_mm = window_top_z_mm - diagonal_offset_mm + rib_mm

# Sketch XZ coordinates are (X, Z).
with Sketch("Outline", plane=Plane.XZ) as sketch:
    Polygon2D(
        [
            (0, 0),
            (rib_mm, 0),
            (right_outer_x_mm, right_outer_bottom_z_mm),
            (right_outer_x_mm, right_top_z_mm),
            (right_inner_x_mm, right_top_z_mm),
            (right_inner_x_mm, crossbar_z_mm),
            (rib_mm, crossbar_z_mm),
            (rib_mm, overall_height_mm),
            (0, overall_height_mm),
        ]
    )

body = sketch.extrude(thickness_mm, dir=Direction.BOTH, name="WallHook")
body = body.fillet(profile_fillet_mm, edges=Edges.parallel(Axis.Y))

with Sketch("Window", plane=Plane.XZ) as sketch:
    Polygon2D(
        [
            (rib_mm, window_left_bottom_z_mm),
            (window_right_top_x_mm, window_top_z_mm),
            (rib_mm, window_top_z_mm),
        ]
    )

body = body - sketch.extrude(thickness_mm, dir=Direction.BOTH)
body = body.fillet(
    window_fillet_mm,
    edges=[
        (num(rib_mm), 0, num(window_left_bottom_z_mm)),
        (num(window_right_top_x_mm), 0, num(window_top_z_mm)),
        (num(rib_mm), 0, num(window_top_z_mm)),
    ],
)

body = body - Cylinder(
    d=tool_access_diameter_mm,
    h=right_outer_x_mm - rib_mm,
    axis=Axis.X,
    anchor=Anchor.LEFT,
).at(rib_mm, 0, lower_hole_from_bottom_mm)

body = body.chamfer(face_chamfer_mm, edges=Edges.from_faces(Faces.FRONT, Faces.BACK))

for z in (overall_height_mm - upper_hole_from_top_mm, lower_hole_from_bottom_mm):
    body = body + CountersinkHole(
        d=hole_diameter_mm,
        countersink_d=hole_diameter_mm + 2 * front_hole_chamfer_mm,
        depth=rib_mm,
        direction=Vector(-1, 0, 0),
    ).at(rib_mm, 0, z)

    body = body + CountersinkHole(
        d=hole_diameter_mm,
        countersink_d=hole_diameter_mm + 2 * rear_hole_relief_mm,
        depth=rib_mm,
        direction=Vector(1, 0, 0),
    ).at(0, 0, z)

body = body.with_appearance("#FFD21A")
