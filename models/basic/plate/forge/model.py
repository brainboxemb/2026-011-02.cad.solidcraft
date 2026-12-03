from forge import Anchor, Box, Edges, Hole, Plane, feature, half

length_mm = 100
width_mm = 60
thickness_mm = 10
fillet_mm = 2

hole_diameter_mm = 8
hole_spacing_x_mm = 70
hole_spacing_y_mm = 30

plate = Box(length_mm, width_mm, thickness_mm, anchor=Anchor.BOTTOM)
plate = plate.fillet(fillet_mm, edges=Edges.VERTICAL)

with feature("mounting_hole") as mounting_hole:
    plate = plate + Hole(d=hole_diameter_mm, through_all=True).on(
        plate.top, x=-half(hole_spacing_x_mm), y=-half(hole_spacing_y_mm)
    )

plate = plate.rectangular_pattern(
    feature=mounting_hole,
    count=(2, 2),
    spacing=(hole_spacing_x_mm, hole_spacing_y_mm),
    plane=Plane.XY,
)
