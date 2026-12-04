"""Center Coupler without rear reference pattern."""

from forge import component

from models.components.hub75_frame_coupler_center.forge.center_coupler import (
    CenterCouplerGeometry,
    SOURCE_RED,
)


@component
class CenterCoupler(CenterCouplerGeometry):
    pass


model = CenterCoupler(reference_pattern=False, appearance=SOURCE_RED)
