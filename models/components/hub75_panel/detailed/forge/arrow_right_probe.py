from forge import component
from models.components.hub75_panel.detailed.forge.materials import WHITE_INK
from models.components.hub75_panel.detailed.forge.details import ArrowRightGeometry


@component
class ArrowRight(ArrowRightGeometry):
    pass


model = ArrowRight()
model.with_material(WHITE_INK)
