"""Reusable fixed-Medium two-panel display layout."""
from models.subassemblies.hub75_display_frame_2panel.forge.mechanical_frame import MechanicalFrame
from models.components.hub75_panel.forge.component import Hub75Panel, RenderDetail


class DisplayFrameGeometry:
    _receiver = False
    _reference_pattern = False
    _tube_supported = True

    def build(self):
        MechanicalFrame.instance(name="Mechanical", receiver=self._receiver,
                        _reference_pattern=self._reference_pattern,
                        _tube_supported=self._tube_supported)
        Hub75Panel.instance(render_detail=RenderDetail.DETAILED, name="PanelLeft").at(
            x=-80, z=160, rotation=(90, 0, 0))
        Hub75Panel.instance(render_detail=RenderDetail.DETAILED, name="PanelRight").at(
            x=80, z=160, rotation=(-90, 0, 180))
