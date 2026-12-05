"""Temporary shared detailed panel definition for fixed-grid qualification."""
from forge import component
from models.components.hub75_panel.detailed.forge.housing_geometry import Hub75PanelHousing
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL
from models.components.hub75_panel.detailed.forge.detail_layout import PanelDetailsGeometry


@component
class Hub75PanelDetailed(PanelDetailsGeometry):
    hole_diameter_mm=3.0

    def build(self):
        housing = Hub75PanelHousing(name="housing",
                                    hole_diameter_mm=self.hole_diameter_mm)
        housing.with_material(HOUSING_MATERIAL)
        super().build()


