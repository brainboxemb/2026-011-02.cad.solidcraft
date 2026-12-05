"""Fixed measured detailed panel diagnostic; not a parametric assembly."""
from forge import component
from models.components.hub75_panel.detailed.forge.housing_geometry import Hub75PanelHousing
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL
from models.components.hub75_panel.detailed.forge.detail_layout import PanelDetailsGeometry


@component
class Hub75PanelDetailed(PanelDetailsGeometry):
    def build(self):
        Hub75PanelHousing(name="housing").with_material(HOUSING_MATERIAL)
        super().build()


model = Hub75PanelDetailed()
