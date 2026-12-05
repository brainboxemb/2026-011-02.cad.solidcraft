"""Plain left Corner Coupler."""
from forge import component
from models.components.hub75_frame_coupler.forge.corner.corner_geometry import CornerGeometry

@component
class CornerCoupler(CornerGeometry):
    pass

model = CornerCoupler(right=False)
