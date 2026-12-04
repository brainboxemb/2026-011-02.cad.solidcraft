"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler_corner_plain.forge.tube_components import CornerTubeReceiverDefinition


@component
class CornerTubeReceiver(CornerTubeReceiverDefinition):
    pass


model = CornerTubeReceiver(right=True, reference_pattern=False)
