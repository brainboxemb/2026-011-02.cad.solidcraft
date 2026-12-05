"""Temporary shared detailed panel definition for fixed-grid qualification."""
from forge import assembly
from models.components.hub75_panel.detailed.forge.housing_geometry import Hub75PanelHousing
from models.components.hub75_panel.detailed.forge.materials import HOUSING_MATERIAL
from models.components.hub75_panel.detailed.forge.detail_layout import PanelDetailsGeometry


@assembly
class Hub75PanelDetailed(PanelDetailsGeometry):
    def build(self):
        Hub75PanelHousing(name="housing").with_material(HOUSING_MATERIAL)
        super().build()


