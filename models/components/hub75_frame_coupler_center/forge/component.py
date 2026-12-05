"""Reusable native Center Coupler component."""
from forge import component
from models.components.hub75_frame_coupler_center.forge.center_coupler import CenterCouplerGeometry


class CenterCouplerDefinition(CenterCouplerGeometry):
    pass


CenterCoupler = component(name="CenterCoupler")(CenterCouplerDefinition)
