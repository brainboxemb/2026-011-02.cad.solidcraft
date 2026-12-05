"""Fixed basic panel envelope for the historical wooden cabinets.

The local frame is intentionally different from the detailed panel:
X width, Y symmetric depth, Z bottom at zero. No detailed pin or connector
geometry belongs to this explicitly lightweight envelope.
"""
from models.components.hub75_panel.basic.forge.component import (
    Hub75PanelBasic, WIDTH_MM, HEIGHT_MM, DEPTH_MM,
)
from models.components.hub75_panel.basic.forge.materials import LED_ENVELOPE

PITCH_MM = 160.0


class CabinetPanelGridGeometry:
    _opening_bottom_mm = 12.0

    def build(self):
        # Fixed-default diagnostic of the original cabinet layout.
        # Full editable cabinet placement depends on Forge DEV #210.
        y = 25.0 + DEPTH_MM/2
        z = self._opening_bottom_mm + (362.0-HEIGHT_MM)/2
        middle=Hub75PanelBasic(name="PanelCenter").with_material(LED_ENVELOPE)
        middle.at(y=y,z=z)
        for column in (0,1,3,4):
            middle.copy(name=f"Panel{column}").at(x=(column-2)*PITCH_MM,y=y,z=z)
