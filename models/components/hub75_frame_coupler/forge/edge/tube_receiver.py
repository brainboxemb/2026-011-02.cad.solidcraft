"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.tube_components import EdgeTubeReceiverDefinition


@component
class EdgeTubeReceiver(EdgeTubeReceiverDefinition):
    pass


model = EdgeTubeReceiver(reference_pattern=False)
model.with_appearance(SOURCE_RED)
