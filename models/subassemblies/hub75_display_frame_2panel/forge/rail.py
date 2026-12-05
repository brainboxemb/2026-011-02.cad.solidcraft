"""Fixed-Medium rail frame with plain couplers and Free clamps."""
from forge import assembly
from models.subassemblies.hub75_display_frame_2panel.forge.display_frame import DisplayFrameGeometry


@assembly
class Hub75TubeDisplay(DisplayFrameGeometry):
    _receiver = False
    _reference_pattern = False


model = Hub75TubeDisplay()
