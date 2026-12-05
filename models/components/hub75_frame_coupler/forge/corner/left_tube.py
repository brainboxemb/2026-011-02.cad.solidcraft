"""Standalone tube-interface Corner Coupler."""
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.corner.tube_components import CornerTubeRail

model = CornerTubeRail(right=False, reference_pattern=False).with_appearance(SOURCE_RED)
