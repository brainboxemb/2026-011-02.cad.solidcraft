"""Fixed-Medium native mechanical placement probe, not Installed geometry."""
from forge import component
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


@component
class MechanicalFrame:
    receiver = False
    # Select optional rear markings here, not as separate catalog products.
    _reference_pattern = True  # Retained patterned reference qualification
    _partial_without_right = True  # Isolate #436, diagnostic only

    def build(self):
        edge_factory = EdgeTubeReceiver if self.receiver else EdgeTubeRail
        corner_factory = CornerTubeReceiver if self.receiver else CornerTubeRail
        clamp_factory = Hub75TubeClampMaleFree if self.receiver else Hub75TubeClampFree
        center = CenterCoupler(reference_pattern=self._reference_pattern,
                               name="Coupler-Center-Top")
        center.with_appearance(SOURCE_RED)
        center.at(y=COUPLER_Y_MM,z=FRAME_HEIGHT_MM/2)
        edge = edge_factory(reference_pattern=self._reference_pattern,name="Coupler-Edge-Top")
        edge.with_appearance(SOURCE_RED)
        edge.at(y=COUPLER_Y_MM,z=FRAME_HEIGHT_MM)
        edge.copy(name="Coupler-Edge-Bottom").at(y=COUPLER_Y_MM,rotation=(0,180,0))
        for right, label, x in ((False,"Left",-PANEL_PITCH_MM),(True,"Right",PANEL_PITCH_MM)):
            if right and self._partial_without_right:
                continue
            corner=corner_factory(right=right,reference_pattern=self._reference_pattern,
                _diagnostic_body_name="Corner Right - Corner" if right else "Corner",
                name=f"Coupler-{label}-Top")
            corner.with_appearance(SOURCE_RED)
            corner.at(x=x,y=COUPLER_Y_MM,z=FRAME_HEIGHT_MM)
            corner.copy(name=f"Coupler-{label}-Bottom").at(x=-x,y=COUPLER_Y_MM,rotation=(0,180,0))
        tube=Hub75FrameTube10mm(name="Tube-Top")
        tube.with_material(ALUMINIUM)
        tube.at(y=TUBE_Y_MM,z=TUBE_TOP_Z_MM)
        tube.copy(name="Tube-Bottom").at(y=TUBE_Y_MM,z=TUBE_BOTTOM_Z_MM)
        clamp=None
        for side,z,rotation in (("Top",TUBE_TOP_Z_MM,TOP_ROTATION),
                                ("Bottom",TUBE_BOTTOM_Z_MM,BOTTOM_ROTATION)):
            for x in CLAMP_STATIONS_MM:
                label=f"Clamp-{side}-{x:+g}"
                if clamp is None:
                    clamp=clamp_factory(name=label)
                    occurrence=clamp
                else:
                    occurrence=clamp.copy(name=label)
                occurrence.at(x=x,y=TUBE_Y_MM,z=z,rotation=rotation)
