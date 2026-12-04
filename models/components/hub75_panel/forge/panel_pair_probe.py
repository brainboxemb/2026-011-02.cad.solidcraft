"""Temporary two-panel hierarchy diagnostic; fixed Medium poses only."""
from forge import component
from models.components.hub75_panel.forge.housing_geometry import Hub75PanelHousing, HOUSING_MATERIAL
from models.components.hub75_panel.forge.detail_layout import PanelDetailsGeometry


@component
class Hub75PanelDetailed(PanelDetailsGeometry):
    def build(self):
        Hub75PanelHousing(name="housing",material=HOUSING_MATERIAL)
        super().build()


@component
class Hub75PanelPair:
    def build(self):
        left = Hub75PanelDetailed(name="PanelLeft")
        left.at(x=-80,z=160,rotation=(90,0,0))
        left.copy(name="PanelRight").at(x=80,z=160,rotation=(-90,0,180))


model = Hub75PanelPair()
