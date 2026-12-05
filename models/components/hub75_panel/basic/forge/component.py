"""Fixed measured HUB75 envelope for wooden display cabinets.

Original source: models/components/hub75_panel/basic/scpf/model.py
Local X is width, Y is centered depth, Z begins at the panel bottom.
This is a clearance envelope, not the detailed panel or a printable part.
"""
from forge import Anchor, Box, Material, component

WIDTH_MM = 159.70
HEIGHT_MM = 319.71
DEPTH_MM = 14.50
LED_ENVELOPE = Material("LED panel envelope", density_g_cm3=1.2, color="#242B32")


class Hub75PanelBasicDefinition:
    def build(self):
        return Box(WIDTH_MM, DEPTH_MM, HEIGHT_MM, anchor=Anchor.BOTTOM)


Hub75PanelBasic = component(name="Hub75PanelBasic")(Hub75PanelBasicDefinition)
