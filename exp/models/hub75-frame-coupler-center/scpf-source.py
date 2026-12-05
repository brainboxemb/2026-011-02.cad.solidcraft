"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler.forge.center.component import CenterCouplerDefinition
from models.components.hub75_frame_coupler.forge.center.center_coupler import SOURCE_RED


@component
class CenterCoupler(CenterCouplerDefinition):
    pass


model = CenterCoupler(reference_pattern=False, appearance=SOURCE_RED)
