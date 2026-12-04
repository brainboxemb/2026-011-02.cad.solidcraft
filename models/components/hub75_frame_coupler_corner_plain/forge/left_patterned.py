"""left Corner with opt-in rear reference pattern."""
from forge import component
from models.components.hub75_frame_coupler_corner_plain.forge.corner_geometry import CornerGeometry

@component
class CornerCoupler(CornerGeometry):
    pass

model = CornerCoupler(right=False, reference_pattern=True)
