"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler_center.forge.component import CenterCouplerDefinition
from models.components.hub75_frame_coupler_center.forge.center_coupler import SOURCE_RED


@component
class CenterCoupler(CenterCouplerDefinition):
    pass


model = CenterCoupler(reference_pattern=False, appearance=SOURCE_RED)
