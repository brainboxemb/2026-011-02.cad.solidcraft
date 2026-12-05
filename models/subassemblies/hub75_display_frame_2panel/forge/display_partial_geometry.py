"""Temporary partial native display; two right Corner instances omitted (#436)."""
from models.subassemblies.hub75_display_frame_2panel.forge.mechanical_frame import MechanicalFrame
from models.components.hub75_panel.detailed.forge.detailed_component import Hub75PanelDetailed


class DisplayPartialGeometry:
    receiver=False
    _partial_without_right=True
    _reference_pattern=True

    def build(self):
        MechanicalFrame(name="Mechanical",receiver=self.receiver,
                        _partial_without_right=self._partial_without_right,
                        _reference_pattern=self._reference_pattern)
        left=Hub75PanelDetailed(name="PanelLeft")
        left.at(x=-80,z=160,rotation=(90,0,0))
        left.copy(name="PanelRight").at(x=80,z=160,rotation=(-90,0,180))
