"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler_corner_plain.forge.tube_components import CornerTubeRailDefinition


@component
class CornerTubeRail(CornerTubeRailDefinition):
    pass


model = CornerTubeRail(right=False, reference_pattern=False)
