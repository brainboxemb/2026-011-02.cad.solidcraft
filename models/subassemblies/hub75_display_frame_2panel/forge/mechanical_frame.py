"""Fixed-Medium native mechanical placement probe, not Installed geometry."""
from forge import assembly
from models.components.hub75_frame_coupler.forge.center.component import CenterCoupler
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.tube_components import EdgeTubeRail, EdgeTubeReceiver
from models.components.hub75_frame_coupler.forge.corner.tube_components import CornerTubeRail, CornerTubeReceiver
from models.components.hub75_frame_tube.forge.component import Hub75FrameTube10mm
from models.components.hub75_frame_tube.forge.materials import ALUMINIUM
from models.components.hub75_tube_clamp.forge.female_component import Hub75TubeClampFree
from models.components.hub75_tube_clamp.forge.male_component import Hub75TubeClampMaleFree

# Fixed Medium source datum; no unsupported size/configuration claims.
PANEL_PITCH_MM = 160
FRAME_HEIGHT_MM = 320
COUPLER_Y_MM = -14.5
TUBE_Y_MM = -6
TUBE_TOP_Z_MM = 330
TUBE_BOTTOM_Z_MM = -10
CLAMP_STATIONS_MM = (-153,-20,20,153)
TOP_ROTATION = (90,0,90)
BOTTOM_ROTATION = (-90,0,90)


@assembly
class MechanicalFrame:
    receiver = False
    # Select optional rear markings here, not as separate catalog products.
    _reference_pattern = True  # Retained patterned reference qualification
    _partial_without_right = True  # Partial control, diagnostic only

    def build(self):
        # Center
        center = CenterCoupler(
            reference_pattern=self._reference_pattern,
            name="Coupler-Center-Top",
        )
        center.with_appearance(SOURCE_RED)

        # Edge
        if self.receiver:
            edge = EdgeTubeReceiver(
                reference_pattern=self._reference_pattern,
                name="Coupler-Edge-Top",
            )
        else:
            edge = EdgeTubeRail(
                reference_pattern=self._reference_pattern,
                name="Coupler-Edge-Top",
            )
        edge.with_appearance(SOURCE_RED)

        # Left corner: one definition, two placements.
        if self.receiver:
            left = CornerTubeReceiver(
                right=False, reference_pattern=self._reference_pattern,
                name="Coupler-Left-Top",
            )
        else:
            left = CornerTubeRail(
                right=False, reference_pattern=self._reference_pattern,
                name="Coupler-Left-Top",
            )
        left.with_appearance(SOURCE_RED)

        # Right corner: a separate definition, not an occurrence of left.
        # The partial-control omission is diagnostic-only.
        if not self._partial_without_right:
            if self.receiver:
                right = CornerTubeReceiver(
                    right=True, reference_pattern=self._reference_pattern,
                    name="Coupler-Right-Top",
                )
            else:
                right = CornerTubeRail(
                    right=True, reference_pattern=self._reference_pattern,
                    name="Coupler-Right-Top",
                )
            right.with_appearance(SOURCE_RED)
            right_bottom = right.copy(name="Coupler-Right-Bottom")

        # Diagnostic ordering: create the mirrored definition and its copy
        # before other linked copies or captured placements.
        edge_bottom = edge.copy(name="Coupler-Edge-Bottom")
        left_bottom = left.copy(name="Coupler-Left-Bottom")

        # Place the couplers; geometry and poses are unchanged.
        center.at(y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM / 2)
        edge.at(y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        edge_bottom.at(y=COUPLER_Y_MM, rotation=(0, 180, 0))
        left.at(x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        left_bottom.at(x=PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0))
        if not self._partial_without_right:
            right.at(x=PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
            right_bottom.at(x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0))

        # Tubes
        tube = Hub75FrameTube10mm(name="Tube-Top")
        tube.with_material(ALUMINIUM)
        tube.at(y=TUBE_Y_MM, z=TUBE_TOP_Z_MM)
        tube.copy(name="Tube-Bottom").at(y=TUBE_Y_MM, z=TUBE_BOTTOM_Z_MM)

        # Eight identical clamp occurrences share one definition.
        if self.receiver:
            clamp = Hub75TubeClampMaleFree(name="Clamp-Top--153")
        else:
            clamp = Hub75TubeClampFree(name="Clamp-Top--153")
        clamp.at(x=CLAMP_STATIONS_MM[0], y=TUBE_Y_MM,
                 z=TUBE_TOP_Z_MM, rotation=TOP_ROTATION)
        for x in CLAMP_STATIONS_MM[1:]:
            clamp.copy(name=f"Clamp-Top-{x:+g}").at(
                x=x, y=TUBE_Y_MM, z=TUBE_TOP_Z_MM, rotation=TOP_ROTATION
            )
        for x in CLAMP_STATIONS_MM:
            clamp.copy(name=f"Clamp-Bottom-{x:+g}").at(
                x=x, y=TUBE_Y_MM, z=TUBE_BOTTOM_Z_MM, rotation=BOTTOM_ROTATION
            )
