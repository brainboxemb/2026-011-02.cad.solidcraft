"""Standalone native panel housing with editable geometry."""
from models.components.hub75_panel.detailed.forge.housing_geometry import Hub75PanelHousing
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL

model = Hub75PanelHousing().with_material(HOUSING_MATERIAL)
