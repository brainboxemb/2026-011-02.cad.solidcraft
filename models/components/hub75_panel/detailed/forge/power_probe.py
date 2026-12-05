from forge import component
from models.components.hub75_panel.detailed.forge.details import PowerConnectorGeometry


@component
class PowerConnector(PowerConnectorGeometry):
    pass


model = PowerConnector()
