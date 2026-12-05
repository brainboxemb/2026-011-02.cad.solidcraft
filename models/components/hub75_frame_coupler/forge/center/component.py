"""Reusable native Center Coupler component."""
from forge import component
from models.components.hub75_frame_coupler.forge.center.center_coupler import CenterCouplerGeometry


class CenterCouplerDefinition(CenterCouplerGeometry):
    pass


CenterCoupler = component(name="CenterCoupler")(CenterCouplerDefinition)
