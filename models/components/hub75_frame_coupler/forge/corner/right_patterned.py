"""right Corner with opt-in rear reference pattern."""
from forge import component
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.corner.corner_geometry import CornerGeometry

@component
class CornerCoupler(CornerGeometry):
    pass

model = CornerCoupler(right=True, reference_pattern=True)
model.with_appearance(SOURCE_RED)
