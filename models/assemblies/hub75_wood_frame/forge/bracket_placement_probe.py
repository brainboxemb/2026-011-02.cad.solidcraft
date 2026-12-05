"""Focused real-consumer isolation: eight original cabinet bracket occurrences."""
from forge import assembly

from models.assemblies.hub75_wood_frame.forge.assemblies import CornerBrackets


@assembly
class CabinetBracketPlacementProbe:
    frame_wood_thickness_mm = 12.0
    corner_radius_mm = 4.0
    bracket_width_mm = 24.0

    def build(self):
        CornerBrackets.instance(
            opening_width_mm=844, opening_height_mm=362, cabinet_depth_mm=100,
            frame_wood_thickness_mm=self.frame_wood_thickness_mm,
            corner_radius_mm=self.corner_radius_mm,
            bracket_width_mm=self.bracket_width_mm,
        )


model = CabinetBracketPlacementProbe()
