"""Temporary fixed-measured seven-occurrence check, without the housing.

S87 Occurrence.at accepts numeric coordinates only; this deliberately has
no editable assembly dimensions. Parameterized placement remains upstream.
"""
from models.components.hub75_panel.detailed.forge.details import (
    DataConnector, PowerConnector, ArrowDown, ArrowRight,
)
from models.components.hub75_panel.detailed.forge.materials import WHITE_INK


WIDTH_MM = 159.7
HEIGHT_MM = 319.71
FRONT_DEPTH_MM = 2
REAR_SIDE_RAIL_MM = 12.5
REAR_END_RAIL_MM = 10.75
REAR_CROSSBAR_MM = 20


class PanelDetailsGeometry:
    def build(self):
        data = DataConnector(name="data")
        data.at(y=-113.5,z=FRONT_DEPTH_MM+0.63)
        data.copy(name="data_upper").at(y=113.5,z=FRONT_DEPTH_MM+0.63)
        PowerConnector(name="power").at(
            x=WIDTH_MM*(0.5-53/160),y=HEIGHT_MM*(128/320-0.5),
            z=FRONT_DEPTH_MM+1)
        arrow_x=WIDTH_MM/2-REAR_SIDE_RAIL_MM*0.998125-21
        lower=(REAR_END_RAIL_MM*0.999094+HEIGHT_MM/4-
               REAR_CROSSBAR_MM*0.999094/2)/2-HEIGHT_MM/2
        down=ArrowDown(name="arrow_down").with_material(WHITE_INK)
        down.at(x=-38,y=113.5,z=FRONT_DEPTH_MM)
        down.copy(name="arrow_down_lower").at(x=-38,y=lower,z=FRONT_DEPTH_MM)
        right=ArrowRight(name="arrow_right").with_material(WHITE_INK)
        right.at(x=arrow_x,y=HEIGHT_MM/8,z=FRONT_DEPTH_MM)
        right.copy(name="arrow_right_lower").at(x=arrow_x,y=lower,z=FRONT_DEPTH_MM)

