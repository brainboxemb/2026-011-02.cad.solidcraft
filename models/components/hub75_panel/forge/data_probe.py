from forge import component
from models.components.hub75_panel.forge.details import DataConnectorGeometry


@component
class DataConnector(DataConnectorGeometry):
    pass


model = DataConnector()
