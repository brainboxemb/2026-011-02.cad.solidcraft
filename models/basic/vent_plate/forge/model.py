from forge import Anchor, Box, Edges, Faces, Rectangle2D, Sketch, half

length_mm = 120
width_mm = 80
thickness_mm = 4
fillet_mm = 8

vent_length_mm = 6
vent_width_mm = 14
offset_x_mm = 21
offset_y_mm = 19
columns_count = 6
rows_count = 3
pitch_x_mm = 16
pitch_y_mm = 22

plate = Box(length_mm, width_mm, thickness_mm, anchor=Anchor.BOTTOM)
plate = plate.fillet(fillet_mm, edges=Edges.VERTICAL)

with Sketch("Vent", plane=plate.face(Faces.TOP)) as sketch:
    # Offsets are measured from the left/front edges of the centered plate.
    Rectangle2D(vent_length_mm, vent_width_mm).move(
        x=offset_x_mm - half(length_mm),
        y=offset_y_mm - half(width_mm),
    )

plate = plate - sketch.extrude(through_all=True)
plate = plate.rectangular_pattern(
    plate,
    count=(columns_count, rows_count),
    spacing=(pitch_x_mm - (pitch_x_mm - 16) / 2, pitch_y_mm),
)
