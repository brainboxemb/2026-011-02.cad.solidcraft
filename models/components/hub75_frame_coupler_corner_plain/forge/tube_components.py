"""Reusable native Corner tube-interface components."""
from forge import component
from models.components.hub75_frame_coupler_corner_plain.forge.corner_geometry import CornerGeometry
from models.components.hub75_frame_coupler_edge_plain.forge.tube_interfaces import corner_tube_interface


class CornerTubeRailDefinition(CornerGeometry):
    def _tube_interface(self, body):
        return corner_tube_interface(
            body, receiver=False, fit_mm=0.2, prefix=self._feature_prefix,
        )


class CornerTubeReceiverDefinition(CornerGeometry):
    dovetail_fit_mm = 0.2

    def _tube_interface(self, body):
        return corner_tube_interface(
            body, receiver=True, fit_mm=self.dovetail_fit_mm, prefix=self._feature_prefix,
        )


CornerTubeRail = component(name="CornerTubeRail")(CornerTubeRailDefinition)
CornerTubeReceiver = component(name="CornerTubeReceiver")(CornerTubeReceiverDefinition)
