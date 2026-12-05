"""Source cabinet subassemblies using the accepted S100 component factories."""
from forge import assembly

from models.assemblies.hub75_wood_frame.forge.parts import Board, GlassStrip
from models.assemblies.hub75_wood_frame.forge.materials import (
    BOTTOM_PLY, SIDE_PLY, ROOF_PLY, REAR_PLY,
    GLAZING_HORIZONTAL, GLAZING_VERTICAL, PANEL_ENVELOPE,
)
from models.components.corner_bracket.forge.corner_bracket import CornerBracket
from models.components.hub75_panel.forge.component import Hub75Panel, RenderDetail

PANEL_COUNT = 5
PANEL_PITCH_MM = 160.0
PANEL_DEPTH_MM = 14.5


@assembly
class HUB75Panels:
    opening_height_mm = 362.0
    opening_bottom_z_mm = 12.0
    panel_recess_depth_mm = 25.0

    def build(self):
        panel_front_y = self.panel_recess_depth_mm + PANEL_DEPTH_MM
        panel_center_z = self.opening_bottom_z_mm + self.opening_height_mm / 2
        panel = Hub75Panel.with_material(PANEL_ENVELOPE)
        for column in range(PANEL_COUNT):
            panel.instance(
                name=f"Panel-{column + 1}", render_detail=RenderDetail.BASIC
            ).at(
                x=(column - PANEL_COUNT // 2) * PANEL_PITCH_MM,
                y=panel_front_y, z=panel_center_z, rotation=(90, 0, 0),
            )


@assembly
class CornerBrackets:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    frame_wood_thickness_mm = 12.0
    cabinet_depth_mm = 100.0
    bracket_width_mm = 24.0
    corner_radius_mm = 4.0
    _lower_compartment = False
    lower_compartment_height_mm = 70.0

    def build(self):
        outer_half = self.opening_width_mm / 2 + self.frame_wood_thickness_mm
        top_z = self.opening_height_mm + 2 * self.frame_wood_thickness_mm
        if self._lower_compartment:
            top_z = top_z + self.lower_compartment_height_mm + self.frame_wood_thickness_mm
        front_y = self.bracket_width_mm / 2
        rear_y = self.cabinet_depth_mm - self.bracket_width_mm / 2
        for corner, x, z, angle in (
            ("TopLeft", -outer_half, top_z, 0),
            ("TopRight", outer_half, top_z, 90),
            ("BottomRight", outer_half, 0, 180),
            ("BottomLeft", -outer_half, 0, 270),
        ):
            for side, y in (("Front", front_y), ("Rear", rear_y)):
                CornerBracket.instance(
                    name=f"{corner}-{side}",
                    arm_width_mm=self.bracket_width_mm,
                    inner_corner_size_mm=self.corner_radius_mm,
                    material_thickness_mm=12.0,  # deliberate negative-control mutation
                ).at(x=x, y=y, z=z, rotation=(0, angle, 0))


@assembly
class GlassFrame:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    opening_bottom_z_mm = 12.0
    glazing_wood_width_mm = 12.0
    glazing_wood_depth_mm = 12.0

    def build(self):
        bottom = self.opening_bottom_z_mm
        top = bottom + self.opening_height_mm
        center = bottom + self.opening_height_mm / 2
        horizontal = GlassStrip.with_material(GLAZING_HORIZONTAL)
        vertical = GlassStrip.with_material(GLAZING_VERTICAL)
        for name, y, z, angle in (
            ("Bottom", 0, bottom, 0),
            ("Top", self.glazing_wood_depth_mm, top, 180),
        ):
            horizontal.instance(
                name=name, length_mm=self.opening_width_mm,
                width_mm=self.glazing_wood_width_mm, depth_mm=self.glazing_wood_depth_mm,
            ).at(y=y, z=z, rotation=(angle, 0, 0))
        for name, x, angle in (
            ("Left", -self.opening_width_mm / 2, 90),
            ("Right", self.opening_width_mm / 2, -90),
        ):
            vertical.instance(
                name=name, length_mm=self.opening_height_mm,
                width_mm=self.glazing_wood_width_mm, depth_mm=self.glazing_wood_depth_mm,
            ).at(x=x, z=center, rotation=(0, angle, 0))


@assembly
class WoodFrame:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    frame_wood_thickness_mm = 12.0
    panel_wood_thickness_mm = 9.0
    cabinet_depth_mm = 100.0
    roof_front_overhang_mm = 10.0
    roof_rear_overhang_mm = 1.0
    corner_radius_mm = 4.0

    def build(self):
        rear_y = self.cabinet_depth_mm
        roof_front = -self.roof_front_overhang_mm
        roof_rear = rear_y + self.panel_wood_thickness_mm + self.roof_rear_overhang_mm
        outer_width = self.opening_width_mm + 2 * self.frame_wood_thickness_mm
        opening_bottom = self.frame_wood_thickness_mm
        opening_top = opening_bottom + self.opening_height_mm
        side_center = (self.opening_width_mm + self.frame_wood_thickness_mm) / 2

        Board.with_material(BOTTOM_PLY).instance(
            name="Bottom", width_mm=outer_width, depth_mm=self.cabinet_depth_mm,
            height_mm=self.frame_wood_thickness_mm, corner_radius_mm=self.corner_radius_mm,
            _rounded_edge="bottom",
        )
        side = Board.with_material(SIDE_PLY)
        for name, x in (("Left", -side_center), ("Right", side_center)):
            side.instance(
                name=name, width_mm=self.frame_wood_thickness_mm,
                depth_mm=self.cabinet_depth_mm, height_mm=self.opening_height_mm,
            ).at(x=x, z=opening_bottom)
        Board.with_material(ROOF_PLY).instance(
            name="Roof", width_mm=outer_width, depth_mm=roof_rear - roof_front,
            height_mm=self.frame_wood_thickness_mm, corner_radius_mm=self.corner_radius_mm,
            _rounded_edge="top",
        ).at(y=roof_front, z=opening_top)
        Board.with_material(REAR_PLY).instance(
            name="Rear", width_mm=outer_width, depth_mm=self.panel_wood_thickness_mm,
            height_mm=opening_top,
        ).at(y=rear_y)
