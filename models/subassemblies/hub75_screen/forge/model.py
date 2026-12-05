"""Five upright HUB75 panels on the retained 160 mm grid."""
from forge import assembly

from models.components.hub75_panel.forge.component import Hub75Panel, RenderDetail


@assembly
class BasicHub75Screen:
    def build(self):
        for index in range(5):
            rotation = (90, 0, 0) if index % 2 == 0 else (-90, 0, 180)
            Hub75Panel.instance(render_detail=RenderDetail.DETAILED).at(
                x=(index - 2) * 160, z=160, rotation=rotation)


model = BasicHub75Screen()
