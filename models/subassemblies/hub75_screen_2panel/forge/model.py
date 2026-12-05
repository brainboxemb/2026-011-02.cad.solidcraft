"""Two upright HUB75 panels on the retained 160 mm grid."""
from forge import assembly

from models.components.hub75_panel.forge.component import Hub75Panel, RenderDetail


@assembly
class BasicHub75Screen2Panel:
    def build(self):
        Hub75Panel.instance(render_detail=RenderDetail.DETAILED).at(
            x=-80, z=160, rotation=(90, 0, 0))
        Hub75Panel.instance(render_detail=RenderDetail.DETAILED).at(
            x=80, z=160, rotation=(-90, 0, 180))


model = BasicHub75Screen2Panel()
