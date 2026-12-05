"""Actual plywood and bracket subassemblies: isolate shared root edits."""
from forge import assembly

from models.assemblies.hub75_wood_frame.forge.assemblies import CornerBrackets, WoodFrame


@assembly
class CabinetBracketPlacementProbe:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    frame_wood_thickness_mm = 12.0
    panel_wood_thickness_mm = 9.0
    cabinet_depth_mm = 100.0
    roof_front_overhang_mm = 10.0
    roof_rear_overhang_mm = 1.0
    corner_radius_mm = 4.0
    bracket_width_mm = 24.0

    def build(self):
        CornerBrackets.instance(
            opening_width_mm=self.opening_width_mm,
            opening_height_mm=self.opening_height_mm,
            cabinet_depth_mm=self.cabinet_depth_mm,
            frame_wood_thickness_mm=self.frame_wood_thickness_mm,
            corner_radius_mm=self.corner_radius_mm,
            bracket_width_mm=self.bracket_width_mm,
        )
        WoodFrame.instance(
            opening_width_mm=self.opening_width_mm,
            opening_height_mm=self.opening_height_mm,
            frame_wood_thickness_mm=self.frame_wood_thickness_mm,
            panel_wood_thickness_mm=self.panel_wood_thickness_mm,
            cabinet_depth_mm=self.cabinet_depth_mm,
            roof_front_overhang_mm=self.roof_front_overhang_mm,
            roof_rear_overhang_mm=self.roof_rear_overhang_mm,
            corner_radius_mm=self.corner_radius_mm,
        )


model = CabinetBracketPlacementProbe()
