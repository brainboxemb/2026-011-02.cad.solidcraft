"""Native reconstruction of the retained SolidCraft sheet bracket."""
from forge import Polygon2D, Sketch

width_mm = 120
depth_mm = 60
thickness_mm = 2
bend_radius_mm = 2
k_factor = 0.44

long_flange_height_mm = 30
long_flange_angle_deg = 90
end_flange_height_mm = 20
end_flange_angle_deg = 60
hem_length_mm = 8

# XY blank, origin at the lower-left corner of the source.
with Sketch("Base") as blank:
    Polygon2D([(0, 0), (width_mm, 0),
               (width_mm, depth_mm), (0, depth_mm)])

sheet = blank.sheet_metal(
    thickness=thickness_mm,
    bend_radius=bend_radius_mm,
    k_factor=k_factor,
    rule_name="Steel 2mm",
)

# Fixed source edge picks; associative picks are not yet a public API.
sheet = sheet.flange(
    edges=[(60, 0, 2), (60, 60, 2)],
    height=long_flange_height_mm,
    angle=long_flange_angle_deg,
    position="inside",
)
sheet = sheet.flange(
    edges=[(120, 30, 2)],
    height=end_flange_height_mm,
    angle=end_flange_angle_deg,
    position="inside",
)
# Inherit the active native rule's hem gap, as in the original document.
model = sheet.hem(edges=[(0, 30, 2)], length=hem_length_mm)
