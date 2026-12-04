"""Reusable native Edge tube-interface components."""
from forge import component
from models.components.hub75_frame_coupler_edge_plain.forge.edge_geometry import EdgeGeometry
from models.components.hub75_frame_coupler_edge_plain.forge.tube_interfaces import edge_tube_interface


class EdgeTubeRailDefinition(EdgeGeometry):
    def _tube_interface(self, body):
        return edge_tube_interface(
            body, receiver=False, fit_mm=0.2, prefix=self._feature_prefix,
            base_depth_mm=self.base_depth_mm, reference_pattern=self.reference_pattern,
        )


class EdgeTubeReceiverDefinition(EdgeGeometry):
    dovetail_fit_mm = 0.2

    def _tube_interface(self, body):
        return edge_tube_interface(
            body, receiver=True, fit_mm=self.dovetail_fit_mm, prefix=self._feature_prefix,
            base_depth_mm=self.base_depth_mm, reference_pattern=self.reference_pattern,
        )


EdgeTubeRail = component(name="EdgeTubeRail")(EdgeTubeRailDefinition)
EdgeTubeReceiver = component(name="EdgeTubeReceiver")(EdgeTubeReceiverDefinition)
