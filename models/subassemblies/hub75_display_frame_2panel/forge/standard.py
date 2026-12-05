"""Original fixed-Medium two-panel display without tube hardware."""
from forge import assembly
from models.subassemblies.hub75_display_frame_2panel.forge.display_frame import DisplayFrameGeometry


@assembly
class Hub75StandardDisplay(DisplayFrameGeometry):
    _tube_supported = False


model = Hub75StandardDisplay()
