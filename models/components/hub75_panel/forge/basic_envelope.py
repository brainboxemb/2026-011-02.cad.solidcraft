"""Fixed basic panel envelope for the historical wooden cabinets.

The local frame is intentionally different from the detailed panel:
X width, Y symmetric depth, Z bottom at zero. No detailed pin or connector
geometry belongs to this explicitly lightweight envelope.
"""
from forge import Anchor, Box, Material, component


WIDTH_MM = 159.70
HEIGHT_MM = 319.71
DEPTH_MM = 14.50
PITCH_MM = 160.0
LED_ENVELOPE = Material("LED panel envelope", density_g_cm3=1.2, color="#242B32")


@component
class Hub75PanelBasic:
    def build(self):
        return Box(WIDTH_MM, DEPTH_MM, HEIGHT_MM, anchor=Anchor.BOTTOM)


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
