"""Temporary seven-occurrence source station check, without the housing."""
from forge import component
from models.components.hub75_panel.forge.details import (
    DataConnector, PowerConnector, ArrowDown, ArrowRight,
)


@component
class PanelDetails:
    width_mm = 159.7
    height_mm = 319.71
    front_depth_mm = 2
    rear_side_rail_mm = 12.5
    rear_end_rail_mm = 10.75
    rear_crossbar_mm = 20

    def build(self):
        data = DataConnector(name="data")
        data.at(y=-113.5,z=self.front_depth_mm+0.63)
        data.copy(name="data_upper").at(y=113.5,z=self.front_depth_mm+0.63)
        PowerConnector(name="power").at(
            x=self.width_mm*(0.5-53/160),y=self.height_mm*(128/320-0.5),
            z=self.front_depth_mm+1)
        arrow_x=self.width_mm/2-self.rear_side_rail_mm*0.998125-21
        lower=(self.rear_end_rail_mm*0.999094+self.height_mm/4-
               self.rear_crossbar_mm*0.999094/2)/2-self.height_mm/2
        down=ArrowDown(name="arrow_down")
        down.at(x=-38,y=113.5,z=self.front_depth_mm)
        down.copy(name="arrow_down_lower").at(x=-38,y=lower,z=self.front_depth_mm)
        right=ArrowRight(name="arrow_right")
        right.at(x=arrow_x,y=self.height_mm/8,z=self.front_depth_mm)
        right.copy(name="arrow_right_lower").at(x=arrow_x,y=lower,z=self.front_depth_mm)


model=PanelDetails()
