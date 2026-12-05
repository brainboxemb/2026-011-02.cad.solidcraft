"""Fixed product layout, imported so S87 does not promote grid constants to parameters."""
from models.components.hub75_panel.detailed.forge.detailed_component import Hub75PanelDetailed


PANEL_PITCH_MM = 160
PANEL_CENTER_Z_MM = 160


class ScreenFiveGeometry:
    def build(self):
        middle=Hub75PanelDetailed(name="PanelCenter")
        middle.at(z=PANEL_CENTER_Z_MM,rotation=(90,0,0))
        for column in (0,1,3,4):
            x=(column-2)*PANEL_PITCH_MM
            rotation=(-90,0,180) if column in (1,3) else (90,0,0)
            middle.copy(name=f"Panel{column}").at(x=x,z=PANEL_CENTER_Z_MM,rotation=rotation)

