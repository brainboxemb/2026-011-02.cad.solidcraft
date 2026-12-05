"""Second-generation five-panel cabinet with a lower storage compartment."""
from forge import (
    Anchor, Box, Direction, Material, Plane, RoundedRectangle2D, Sketch,
    SlotCenterToCenter2D, assembly, component, num,
)
from models.assemblies.hub75_wood_frame.forge.assemblies import (
    HUB75Panels, CornerBrackets, GlassFrame,
)
from models.assemblies.hub75_wood_frame.forge.materials import (
    BOTTOM_PLY, SIDE_PLY, ROOF_PLY, REAR_PLY, PLEXIGLASS,
)
from models.assemblies.hub75_wood_frame.forge.parts import Board

HANDLE_SLOT_WIDTH_MM = 30.0
HANDLE_SLOT_BOTTOM_MM = 162.0
HANDLE_SLOT_TOP_MM = 364.0
SIDE_PANEL_NOMINAL_DEPTH_MM = 120.0
HANDLE_SLOT_REAR_CLEARANCE_MM = 20.0
HANDLE_SLOT_CENTER_Y_MM = (
    SIDE_PANEL_NOMINAL_DEPTH_MM - HANDLE_SLOT_REAR_CLEARANCE_MM - HANDLE_SLOT_WIDTH_MM / 2
)
REAR_OPENING_DEPTH_MM = 50.0
REAR_OPENING_RADIUS_MM = 20.0

GLASS_WIDTH_MM = 840.0
GLASS_HEIGHT_MM = 360.0
GLASS_THICKNESS_MM = 4.0
LOWER_SIDE_BAY_FRACTION = 0.30
REAR_BOARD_ZONE_DEPTH_MM = 10.0

SHELF_PLY = Material("LIGHTPLY intermediate shelf", density_g_cm3=0.55, color="#CBA36B")
DIVIDER_PLY = Material("LIGHTPLY lower divider", density_g_cm3=0.55, color="#CBA36B")


@component
class SideBoard:
    thickness_mm = 12.0
    depth_mm = 120.0
    height_mm = 444.0

    def build(self):
        board = Box(self.thickness_mm, self.depth_mm, self.height_mm,
                    anchor=Anchor.FRONT_BOTTOM)
        # The source defines the hand slot as fixed design geometry, not an
        # editable parameter. Evaluate only these constant expressions.
        radius_mm = num(HANDLE_SLOT_WIDTH_MM) / 2
        center_y_mm = num(HANDLE_SLOT_CENTER_Y_MM)
        bottom_mm = num(HANDLE_SLOT_BOTTOM_MM)
        top_mm = num(HANDLE_SLOT_TOP_MM)
        with Sketch("Side hand slot", plane=Plane.YZ) as slot:
            SlotCenterToCenter2D(
                (center_y_mm, bottom_mm + radius_mm),
                (center_y_mm, top_mm - radius_mm),
                num(HANDLE_SLOT_WIDTH_MM),
            )
        # The YZ plane bisects this centered-thickness board.
        return board - slot.extrude(self.thickness_mm + 2, dir=Direction.BOTH)


@component
class RearBoard:
    width_mm = 844.0
    depth_mm = 9.0
    height_mm = 374.0
    opening_bottom_mm = 92.0

    def build(self):
        board = Box(self.width_mm, self.depth_mm, self.height_mm,
                    anchor=Anchor.FRONT_BOTTOM)
        opening_height = HANDLE_SLOT_TOP_MM - HANDLE_SLOT_BOTTOM_MM
        cut_width = REAR_OPENING_DEPTH_MM + REAR_OPENING_RADIUS_MM
        center_x = self.width_mm / 2 - REAR_OPENING_DEPTH_MM + cut_width / 2
        center_z = self.opening_bottom_mm + opening_height / 2
        with Sketch("Rear side openings", plane=Plane.XZ) as openings:
            for x in (-center_x, center_x):
                RoundedRectangle2D(
                    cut_width, opening_height, radius=REAR_OPENING_RADIUS_MM,
                ).move(x=x, y=center_z)
        # XZ normal is -Y; the rear board occupies positive local Y.
        return board - openings.extrude(self.depth_mm + 1, dir=Direction.NEGATIVE)


@assembly
class WoodFrameV2:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    lower_compartment_height_mm = 70.0
    frame_wood_thickness_mm = 12.0
    panel_wood_thickness_mm = 9.0
    cabinet_depth_mm = 120.0
    side_panel_depth_mm = 120.0
    roof_front_overhang_mm = 10.0
    roof_rear_overhang_mm = 1.0
    corner_radius_mm = 4.0

    def build(self):
        wood_thickness_mm = self.frame_wood_thickness_mm
        outer_width_mm = self.opening_width_mm + 2 * wood_thickness_mm
        shelf_bottom_mm = wood_thickness_mm + self.lower_compartment_height_mm
        opening_bottom_mm = shelf_bottom_mm + wood_thickness_mm
        opening_top_mm = opening_bottom_mm + self.opening_height_mm
        side_height_mm = opening_top_mm - wood_thickness_mm
        side_center_mm = (self.opening_width_mm + wood_thickness_mm) / 2
        internal_depth_mm = self.cabinet_depth_mm - REAR_BOARD_ZONE_DEPTH_MM
        divider_offset_mm = (self.opening_width_mm / 2
                          - (self.opening_width_mm - 2 * wood_thickness_mm) * LOWER_SIDE_BAY_FRACTION
                          - wood_thickness_mm / 2)

        side = SideBoard.with_material(SIDE_PLY)
        for name, x in (("Left", -side_center_mm), ("Right", side_center_mm)):
            side.instance(name=name, thickness_mm=wood_thickness_mm, depth_mm=self.side_panel_depth_mm,
                          height_mm=side_height_mm).at(x=x, z=wood_thickness_mm)
        Board.with_material(BOTTOM_PLY).instance(
            name="Bottom", width_mm=outer_width_mm, depth_mm=self.side_panel_depth_mm,
            height_mm=wood_thickness_mm, corner_radius_mm=self.corner_radius_mm, _rounded_edge="bottom",
        )
        Board.with_material(SHELF_PLY).instance(
            name="Shelf", width_mm=self.opening_width_mm, depth_mm=internal_depth_mm,
            height_mm=wood_thickness_mm,
        ).at(z=shelf_bottom_mm)
        divider = Board.with_material(DIVIDER_PLY)
        for name, x in (("DividerLeft", -divider_offset_mm), ("DividerRight", divider_offset_mm)):
            divider.instance(name=name, width_mm=wood_thickness_mm, depth_mm=internal_depth_mm,
                             height_mm=self.lower_compartment_height_mm).at(x=x, z=wood_thickness_mm)
        Board.with_material(ROOF_PLY).instance(
            name="Roof", width_mm=outer_width_mm,
            depth_mm=self.side_panel_depth_mm + self.roof_front_overhang_mm + self.roof_rear_overhang_mm,
            height_mm=wood_thickness_mm, corner_radius_mm=self.corner_radius_mm, _rounded_edge="top",
        ).at(y=-self.roof_front_overhang_mm, z=opening_top_mm)
        RearBoard.with_material(REAR_PLY).instance(
            name="Rear", width_mm=self.opening_width_mm, depth_mm=self.panel_wood_thickness_mm,
            height_mm=opening_top_mm - shelf_bottom_mm,
            opening_bottom_mm=wood_thickness_mm + HANDLE_SLOT_BOTTOM_MM - shelf_bottom_mm,
        ).at(y=self.cabinet_depth_mm - self.panel_wood_thickness_mm, z=shelf_bottom_mm)


@assembly
class Hub75DisplayCaseV2:
    opening_width_mm = 844.0
    opening_height_mm = 362.0
    panel_recess_depth_mm = 25.0
    lower_compartment_height_mm = 70.0
    frame_wood_thickness_mm = 12.0
    panel_wood_thickness_mm = 9.0
    cabinet_depth_mm = 120.0
    side_panel_depth_mm = 120.0
    roof_front_overhang_mm = 10.0
    roof_rear_overhang_mm = 1.0
    corner_radius_mm = 4.0
    bracket_width_mm = 24.0
    glazing_wood_width_mm = 12.0
    glazing_wood_depth_mm = 12.0

    def build(self):
        opening_bottom = 2 * self.frame_wood_thickness_mm + self.lower_compartment_height_mm
        HUB75Panels.instance(
            opening_height_mm=self.opening_height_mm, opening_bottom_z_mm=opening_bottom,
            panel_recess_depth_mm=self.panel_recess_depth_mm,
        )
        WoodFrameV2.instance(
            opening_width_mm=self.opening_width_mm, opening_height_mm=self.opening_height_mm,
            lower_compartment_height_mm=self.lower_compartment_height_mm,
            frame_wood_thickness_mm=self.frame_wood_thickness_mm,
            panel_wood_thickness_mm=self.panel_wood_thickness_mm,
            cabinet_depth_mm=self.cabinet_depth_mm, side_panel_depth_mm=self.side_panel_depth_mm,
            roof_front_overhang_mm=self.roof_front_overhang_mm,
            roof_rear_overhang_mm=self.roof_rear_overhang_mm, corner_radius_mm=self.corner_radius_mm,
        )
        CornerBrackets.instance(
            opening_width_mm=self.opening_width_mm, opening_height_mm=self.opening_height_mm,
            frame_wood_thickness_mm=self.frame_wood_thickness_mm,
            cabinet_depth_mm=self.cabinet_depth_mm, bracket_width_mm=self.bracket_width_mm,
            corner_radius_mm=self.corner_radius_mm, _lower_compartment=True,
            lower_compartment_height_mm=self.lower_compartment_height_mm,
        )
        GlassFrame.instance(
            opening_width_mm=self.opening_width_mm, opening_height_mm=self.opening_height_mm,
            opening_bottom_z_mm=opening_bottom, glazing_wood_width_mm=self.glazing_wood_width_mm,
            glazing_wood_depth_mm=self.glazing_wood_depth_mm,
        )
        Board.with_material(PLEXIGLASS).instance(
            name="Window", width_mm=GLASS_WIDTH_MM,
            depth_mm=GLASS_THICKNESS_MM, height_mm=GLASS_HEIGHT_MM,
        ).at(y=self.glazing_wood_depth_mm,
             z=opening_bottom + (self.opening_height_mm - GLASS_HEIGHT_MM) / 2)


model = Hub75DisplayCaseV2()
