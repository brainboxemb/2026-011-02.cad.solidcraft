"""Reusable fixed-Medium coupler frame and optional tube/Free-clamp hardware."""
from forge import assembly
from models.components.hub75_frame_coupler.forge.center.component import CenterCoupler
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.edge_geometry import EdgeCoupler
from models.components.hub75_frame_coupler.forge.corner.corner_geometry import CornerCoupler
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
    _reference_pattern = False
    _tube_supported = True

    def build(self):
        # Center
        center = CenterCoupler(
            reference_pattern=self._reference_pattern,
            name="Coupler-Center-Top",
        )
        center.with_appearance(SOURCE_RED)
        center.at(y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM / 2)

        # Edge
        if not self._tube_supported:
            edge = EdgeCoupler(reference_pattern=self._reference_pattern,
                               name="Coupler-Edge-Top")
        elif self.receiver:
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
        edge.at(y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        edge.copy(name="Coupler-Edge-Bottom").at(
            y=COUPLER_Y_MM, rotation=(0, 180, 0)
        )

        # Left corner: one definition, two placements.
        if not self._tube_supported:
            left = CornerCoupler(right=False, reference_pattern=self._reference_pattern,
                                 name="Coupler-Left-Top")
        elif self.receiver:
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
        left.at(x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        left.copy(name="Coupler-Left-Bottom").at(
            x=PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0)
        )

        # Right corner: a separate definition, not an occurrence of left.
        if not self._tube_supported:
            right = CornerCoupler(right=True, reference_pattern=self._reference_pattern,
                                  name="Coupler-Right-Top")
        elif self.receiver:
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
        right.at(x=PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        right.copy(name="Coupler-Right-Bottom").at(
            x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0)
        )

        if not self._tube_supported:
            return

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
