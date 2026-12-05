from forge import component
from models.components.hub75_panel.detailed.forge.materials import WHITE_INK
from models.components.hub75_panel.detailed.forge.details import ArrowDownGeometry


@component
class ArrowDown(ArrowDownGeometry):
    pass


model = ArrowDown()
model.with_material(WHITE_INK)
