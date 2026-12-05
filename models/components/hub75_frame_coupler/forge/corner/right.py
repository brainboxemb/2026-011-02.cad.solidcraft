"""Plain right Corner Coupler."""
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.corner.corner_geometry import CornerCoupler

model = CornerCoupler(right=True).with_appearance(SOURCE_RED)
