"""Reusable detailed HUB75 panel with local XY/Z geometry and linked details."""
from forge import component
from models.components.hub75_panel.detailed.forge.housing_geometry import Hub75PanelHousing
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL
from models.components.hub75_panel.detailed.forge.detail_layout import place_details


@component
class Hub75PanelDetailed:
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
        housing = Hub75PanelHousing(
            name="housing",
            width_mm=self.width_mm,
            height_mm=self.height_mm,
            depth_mm=self.depth_mm,
            front_depth_mm=self.front_depth_mm,
            rear_inset_mm=self.rear_inset_mm,
            rear_side_rail_mm=self.rear_side_rail_mm,
            rear_crossbar_mm=self.rear_crossbar_mm,
            rear_end_rail_mm=self.rear_end_rail_mm,
            mount_x_mm=self.mount_x_mm,
            mount_y_mm=self.mount_y_mm,
            hole_diameter_mm=self.hole_diameter_mm,
        )
        housing.with_material(HOUSING_MATERIAL)
        place_details(
            width_mm=self.width_mm,
            height_mm=self.height_mm,
            front_depth_mm=self.front_depth_mm,
            rear_side_rail_mm=self.rear_side_rail_mm,
            rear_end_rail_mm=self.rear_end_rail_mm,
            rear_crossbar_mm=self.rear_crossbar_mm,
        )
