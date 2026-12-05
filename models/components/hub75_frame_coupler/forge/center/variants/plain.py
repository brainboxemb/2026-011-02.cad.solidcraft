"""Standalone Center Coupler."""
from models.components.hub75_frame_coupler.forge.center.component import CenterCoupler
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED

model = CenterCoupler(reference_pattern=False).with_appearance(SOURCE_RED)
