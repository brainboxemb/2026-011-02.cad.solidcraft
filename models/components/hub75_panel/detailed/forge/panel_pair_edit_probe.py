"""Separate edit probe: one shared native bore parameter; placement stays fixed."""
from forge import component
from models.components.hub75_panel.detailed.forge.detailed_component import Hub75PanelDetailed


@component
class Hub75PanelPairEdit:
    hole_diameter_mm=3.0

    def build(self):
        left=Hub75PanelDetailed(name="PanelLeft",hole_diameter_mm=self.hole_diameter_mm)
        left.at(x=-80,z=160,rotation=(90,0,0))
        left.copy(name="PanelRight").at(x=80,z=160,rotation=(-90,0,180))


model=Hub75PanelPairEdit()
