"""Complete fixed-Medium native display diagnostic."""
from forge import component
from models.subassemblies.hub75_display_frame_2panel.forge.display_partial_geometry import DisplayPartialGeometry


@component
class Hub75DisplayFull(DisplayPartialGeometry):
    receiver=False
    _partial_without_right=False


model=Hub75DisplayFull()
