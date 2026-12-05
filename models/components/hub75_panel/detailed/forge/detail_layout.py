"""Source-derived connector and orientation-mark placement in the panel frame."""
from models.components.hub75_panel.detailed.forge.details import (
    DataConnector, PowerConnector, ArrowDown, ArrowRight,
)
from models.components.hub75_panel.detailed.forge.materials import WHITE_INK


def place_details(*, width_mm, height_mm, front_depth_mm, rear_side_rail_mm,
                  rear_end_rail_mm, rear_crossbar_mm):
    # Each pair shares one definition. Copy before symbolic placement so both
    # occurrence positions can retain their own editable native expressions.
    data = DataConnector(name="data")
    data_upper = data.copy(name="data_upper")
    data.at(y=-113.5, z=front_depth_mm + 0.63)
    data_upper.at(y=113.5, z=front_depth_mm + 0.63)

    power = PowerConnector(name="power")
    power.at(x=width_mm * (0.5 - 53 / 160),
             y=height_mm * (128 / 320 - 0.5), z=front_depth_mm + 1)

    arrow_x = width_mm / 2 - rear_side_rail_mm * 0.998125 - 21
    lower_y = (
        rear_end_rail_mm * 0.999094 + height_mm / 4
        - rear_crossbar_mm * 0.999094 / 2
    ) / 2 - height_mm / 2

    down = ArrowDown(name="arrow_down").with_material(WHITE_INK)
    down_lower = down.copy(name="arrow_down_lower")
    down.at(x=-38, y=113.5, z=front_depth_mm)
    down_lower.at(x=-38, y=lower_y, z=front_depth_mm)

    right = ArrowRight(name="arrow_right").with_material(WHITE_INK)
    right_lower = right.copy(name="arrow_right_lower")
    right.at(x=arrow_x, y=height_mm / 8, z=front_depth_mm)
    right_lower.at(x=arrow_x, y=lower_y, z=front_depth_mm)


class PanelDetailsGeometry:
    """Fixed-measured detail-only diagnostic, without housing."""
    def build(self):
        place_details(width_mm=159.7, height_mm=319.71, front_depth_mm=2,
                      rear_side_rail_mm=12.5, rear_end_rail_mm=10.75,
                      rear_crossbar_mm=20)
