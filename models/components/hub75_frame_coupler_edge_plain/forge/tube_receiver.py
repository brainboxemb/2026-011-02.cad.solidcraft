"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler_edge_plain.forge.tube_components import EdgeTubeReceiverDefinition


@component
class EdgeTubeReceiver(EdgeTubeReceiverDefinition):
    pass


model = EdgeTubeReceiver(reference_pattern=False)
