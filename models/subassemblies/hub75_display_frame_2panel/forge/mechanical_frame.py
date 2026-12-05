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
        # Presentation is attached to reusable definitions, not occurrences.
        RedCenter = CenterCoupler.with_appearance(SOURCE_RED)
        if not self._tube_supported:
            RedEdge = EdgeCoupler.with_appearance(SOURCE_RED)
            RedCorner = CornerCoupler.with_appearance(SOURCE_RED)
        elif self.receiver:
            RedEdge = EdgeTubeReceiver.with_appearance(SOURCE_RED)
            RedCorner = CornerTubeReceiver.with_appearance(SOURCE_RED)
        else:
            RedEdge = EdgeTubeRail.with_appearance(SOURCE_RED)
            RedCorner = CornerTubeRail.with_appearance(SOURCE_RED)

        RedCenter.instance(reference_pattern=self._reference_pattern,
                           name="Coupler-Center-Top").at(
            y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM / 2)

        RedEdge.instance(reference_pattern=self._reference_pattern,
                         name="Coupler-Edge-Top").at(
            y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        RedEdge.instance(reference_pattern=self._reference_pattern,
                         name="Coupler-Edge-Bottom").at(
            y=COUPLER_Y_MM, rotation=(0, 180, 0))

        RedCorner.instance(right=False, reference_pattern=self._reference_pattern,
                           name="Coupler-Left-Top").at(
            x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        RedCorner.instance(right=False, reference_pattern=self._reference_pattern,
                           name="Coupler-Left-Bottom").at(
            x=PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0))
        RedCorner.instance(right=True, reference_pattern=self._reference_pattern,
                           name="Coupler-Right-Top").at(
            x=PANEL_PITCH_MM, y=COUPLER_Y_MM, z=FRAME_HEIGHT_MM)
        RedCorner.instance(right=True, reference_pattern=self._reference_pattern,
                           name="Coupler-Right-Bottom").at(
            x=-PANEL_PITCH_MM, y=COUPLER_Y_MM, rotation=(0, 180, 0))

        if not self._tube_supported:
            return

        AluminiumTube = Hub75FrameTube10mm.with_material(ALUMINIUM)
        AluminiumTube.instance(name="Tube-Top").at(y=TUBE_Y_MM, z=TUBE_TOP_Z_MM)
        AluminiumTube.instance(name="Tube-Bottom").at(y=TUBE_Y_MM, z=TUBE_BOTTOM_Z_MM)

        # Each explicit instance starts at identity and shares compatible geometry.
        Clamp = Hub75TubeClampMaleFree if self.receiver else Hub75TubeClampFree
        for x in CLAMP_STATIONS_MM:
            Clamp.instance(name=f"Clamp-Top-{x:+g}").at(
                x=x, y=TUBE_Y_MM, z=TUBE_TOP_Z_MM, rotation=TOP_ROTATION)
        for x in CLAMP_STATIONS_MM:
            Clamp.instance(name=f"Clamp-Bottom-{x:+g}").at(
                x=x, y=TUBE_Y_MM, z=TUBE_BOTTOM_Z_MM, rotation=BOTTOM_ROTATION)
