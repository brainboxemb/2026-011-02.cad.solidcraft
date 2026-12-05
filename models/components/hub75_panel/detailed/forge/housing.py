"""Standalone qualified native panel housing with editable geometry."""
from forge import component
from models.components.hub75_panel.detailed.forge.housing_geometry import HousingGeometry, HOUSING_MATERIAL


@component
class Hub75PanelHousing(HousingGeometry):
    pass


model = Hub75PanelHousing(material=HOUSING_MATERIAL)
