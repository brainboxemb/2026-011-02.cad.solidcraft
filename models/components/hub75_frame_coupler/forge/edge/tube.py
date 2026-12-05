"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler.forge.edge.tube_components import EdgeTubeRailDefinition


@component
class EdgeTubeRail(EdgeTubeRailDefinition):
    pass


model = EdgeTubeRail(reference_pattern=False)
