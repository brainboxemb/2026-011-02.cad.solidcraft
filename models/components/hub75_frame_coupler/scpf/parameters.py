"""Shared parameter values and retained-source configuration for HUB75 couplers.

This module owns reusable values and source-feature mappings. It deliberately
contains no CAD construction logic.
"""

from models.components.hub75_frame_coupler.scpf.parametric_source import (
    source_circle_centers,
    source_parameters,
    source_profiles,
)

SOURCE_RED = "#B80D0A"

# Final active tube-interface geometry from the retained SolidCraft assembly.
#
# The source authors these features on the top Edge/Corner occurrences at
# world Z=320. This owner is normalized around that datum, so the authored
# sketch offsets 321.8 / 322 / 323.55 become local Z=1.8 / 2 / 3.55.
TUBE_AXIS_Y = -6.0
TUBE_AXIS_Z = 10.0
TUBE_CLEARANCE_DIAMETER = 10.5
TUBE_CLEARANCE_LENGTH = 364.0

EDGE_RAIL_CENTERS = (-20.0, 20.0)
CORNER_LEFT_RAIL_CENTER = 7.0
CORNER_RIGHT_RAIL_CENTER = -7.0

RAIL_REAR_Y = -16.0
RAIL_NECK_Y = -14.75
RAIL_FLANK_Y = -13.75
RAIL_FRONT_Y = -13.35
RAIL_HALF_TOP = 2.45
RAIL_HALF_FLANK = 3.3

RAIL_PLANE_Z = 2.0
RAIL_HEIGHT = 14.75
RAIL_ENTRY_CHAMFER = 0.18
RAIL_ENTRY_CHAMFER_SECONDARY = 0.65

CLAMP_FOOT_CLEARANCE_Z = 1.8
CLAMP_FOOT_CLEARANCE_DEPTH = 3.0
CLAMP_FOOT_CLEARANCE_WIDTH = 12.5
CLAMP_FOOT_CLEARANCE_Y_REAR = -15.05
EDGE_CLAMP_FOOT_CLEARANCE_Y_FRONT = -11.4
CORNER_CLAMP_FOOT_CLEARANCE_Y_FRONT = -8.4

CLAMP_BOW_CLEARANCE_Z = 3.55
CLAMP_BOW_CLEARANCE_DEPTH = 0.45
CLAMP_BOW_CLEARANCE_WIDTH = 12.4
CLAMP_BOW_CLEARANCE_Y_REAR = -9.1
CLAMP_BOW_CLEARANCE_Y_FRONT = -8.4

# Alternate female receiver interface from the newly supplied total-model source.
DOVE_FIT = 0.2
RECEIVER_SUPPORT_Z = 1.2
RECEIVER_SUPPORT_HEIGHT = 15.55
RECEIVER_SUPPORT_WIDTH = 16.0
RECEIVER_SUPPORT_Y_REAR = TUBE_AXIS_Y - 11.0
RECEIVER_SUPPORT_Y_FRONT = TUBE_AXIS_Y - 6.95

RECEIVER_GROOVE_Z = 1.8
RECEIVER_GROOVE_DEPTH = 18.7
RECEIVER_HEAD_HALF = 6.0 + DOVE_FIT
RECEIVER_NECK_HALF = 5.4 + DOVE_FIT
RECEIVER_REAR_Y = TUBE_AXIS_Y - 9.1
RECEIVER_REAR_LAND_Y = TUBE_AXIS_Y - 8.05
RECEIVER_FLANK_REAR_Y = TUBE_AXIS_Y - 7.45
RECEIVER_FLANK_FRONT_Y = TUBE_AXIS_Y - 7.05
RECEIVER_FRONT_LAND_Y = TUBE_AXIS_Y - 6.45
RECEIVER_FRONT_Y = TUBE_AXIS_Y + 6.0


_SOURCE_FEATURES = {
    "center": {
        "base": 65,
        "guide": 67,
        "seam": 79,
        "seam_tip": 80,
        "marks": 145,
        "holes": 153,
    },
    "edge": {
        "base": 87,
        "relief": 100,
        "relief_end": 101,
        "seam": 139,
        "seam_tip": 140,
        "guide_end": 137,
        "marks": 147,
        "holes": 156,
    },
    "corner_left": {
        "base": 92,
        "relief": 104,
        "relief_end": 105,
        "marks": 149,
        "holes": 159,
    },
    "corner_right": {
        "base": 96,
        "relief": 108,
        "relief_end": 109,
        "marks": 151,
        "holes": 162,
    },
}

_CONFIGURED_PARAMETERS = ("mid_size", "mid_wall", "mid_base", "mid_guide")
_PANEL_PIN_FEATURE = "panel_pin_pass_through"


def _parameters(owner):
    """Resolve the retained source graph from the shared configured inputs."""
    return source_parameters(
        mid_size=owner.mid_size,
        mid_wall=owner.mid_wall,
        mid_base=owner.mid_base,
        mid_guide=owner.mid_guide,
    )


def _source_profile(profile_key, role, p):
    return source_profiles(
        _SOURCE_FEATURES[profile_key][role],
        frame=profile_key,
        values=p,
    )


def _source_centers(profile_key, p):
    return source_circle_centers(
        _SOURCE_FEATURES[profile_key]["holes"],
        frame=profile_key,
        values=p,
    )


def _component_parameters():
    return {
        "mid_size": 80.0,
        "mid_wall": 4.0,
        "mid_base": 3.0,
        "mid_guide": 6.0,
    }


class _ConfiguredCouplerRoot:
    """Shared root model for one configured reusable coupler occurrence."""

    suppress_panel_pin = False

    mid_size = 80.0
    mid_wall = 4.0
    mid_base = 3.0
    mid_guide = 6.0

    def build(self):
        child = self.component_type(
            mid_size=self.mid_size,
            mid_wall=self.mid_wall,
            mid_base=self.mid_base,
            mid_guide=self.mid_guide,
        )
        columns = [
            self.mid_size,
            self.mid_wall,
            self.mid_base,
            self.mid_guide,
        ]
        rows = {
            "Small": ["60 mm", "2 mm", "2 mm", "4 mm"],
            "Medium": ["80 mm", "4 mm", "3 mm", "6 mm"],
            "Large": ["100 mm", "6 mm", "4 mm", "10 mm"],
        }
        if self.suppress_panel_pin:
            columns.append(child.feature(_PANEL_PIN_FEATURE))
            rows["Small"].append(True)
            rows["Medium"].append(True)
            rows["Large"].append(False)

        child.configure(
            active="Medium",
            columns=tuple(columns),
            rows={name: tuple(values) for name, values in rows.items()},
        )
        return child
