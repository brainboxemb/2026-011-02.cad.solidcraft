"""Reusable fixed-Medium two-panel layout; Free geometry, not Installed."""
from models.subassemblies.hub75_display_frame_2panel.forge.mechanical_frame import MechanicalFrame
from models.components.hub75_panel.detailed.forge.detailed_component import Hub75PanelDetailed


class TubeDisplayGeometry:
    _receiver = False
    _reference_pattern = False

    def build(self):
        MechanicalFrame(name="Mechanical", receiver=self._receiver,
                        _reference_pattern=self._reference_pattern)
        left = Hub75PanelDetailed(name="PanelLeft")
        left.at(x=-80, z=160, rotation=(90, 0, 0))
        left.copy(name="PanelRight").at(x=80, z=160, rotation=(-90, 0, 180))
