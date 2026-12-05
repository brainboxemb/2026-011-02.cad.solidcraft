"""Standalone qualified native panel housing with editable geometry."""
from forge import component
from models.components.hub75_panel.detailed.forge.housing_geometry import HousingGeometry
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL


@component
class Hub75PanelHousing(HousingGeometry):
    pass


model = Hub75PanelHousing()
model.with_material(HOUSING_MATERIAL)
