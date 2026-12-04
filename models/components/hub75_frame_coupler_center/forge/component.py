"""Reusable native Center Coupler component."""
from forge import component
from models.components.hub75_frame_coupler_center.forge.center_coupler import CenterCouplerGeometry


@component
class CenterCoupler(CenterCouplerGeometry):
    pass
