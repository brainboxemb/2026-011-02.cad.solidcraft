"""Standalone native Center Coupler."""
from models.components.hub75_frame_coupler_center.forge.component import CenterCoupler
from models.components.hub75_frame_coupler_center.forge.center_coupler import SOURCE_RED


model = CenterCoupler(reference_pattern=False, appearance=SOURCE_RED)
