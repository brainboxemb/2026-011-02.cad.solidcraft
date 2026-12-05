"""Fixed Medium Free display diagnostic; not full frame or Installed."""
from forge import assembly
from models.subassemblies.hub75_display_frame_2panel.forge.display_partial_geometry import DisplayPartialGeometry


@assembly
class Hub75DisplayPartial(DisplayPartialGeometry):
    receiver=False


model=Hub75DisplayPartial()
