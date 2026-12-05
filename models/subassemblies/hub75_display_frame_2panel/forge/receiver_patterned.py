"""Fixed-Medium receiver frame with retained markings and Free clamps."""
from forge import assembly
from models.subassemblies.hub75_display_frame_2panel.forge.tube_display import TubeDisplayGeometry


@assembly
class Hub75TubeDisplay(TubeDisplayGeometry):
    _receiver = True
    _reference_pattern = True


model = Hub75TubeDisplay()
