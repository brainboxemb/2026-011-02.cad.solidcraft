"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.corner.tube_components import CornerTubeReceiverDefinition


@component
class CornerTubeReceiver(CornerTubeReceiverDefinition):
    pass


model = CornerTubeReceiver(right=False, reference_pattern=False)
model.with_appearance(SOURCE_RED)
