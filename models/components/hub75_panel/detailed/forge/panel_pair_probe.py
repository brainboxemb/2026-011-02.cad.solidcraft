"""Temporary two-panel hierarchy diagnostic; fixed Medium poses only."""
from forge import component
from models.components.hub75_panel.detailed.forge.detailed_component import Hub75PanelDetailed


@component
class Hub75PanelPair:
    def build(self):
        left = Hub75PanelDetailed(name="PanelLeft")
        left.at(x=-80,z=160,rotation=(90,0,0))
        left.copy(name="PanelRight").at(x=80,z=160,rotation=(-90,0,180))


model = Hub75PanelPair()
