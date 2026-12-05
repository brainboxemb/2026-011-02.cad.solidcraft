"""Independent design checks; inspect native edited geometry, not Forge IR."""
from math import isclose, pi


def near(actual, expected, label, tolerance=0.0001):
    if not isclose(actual, expected, rel_tol=0, abs_tol=tolerance):
        raise AssertionError(f"{label}: {actual} != {expected}")


def brackets(state):
    return [state.part(f"{corner}-{side}")
            for corner in ("TopLeft", "TopRight", "BottomRight", "BottomLeft")
            for side in ("Front", "Rear")]


def opening(state, width, thickness):
    left, right = state.part("Left"), state.part("Right")
    near(right.minimum[0] - left.maximum[0], width, "clear opening")
    for wall in (left, right):
        near(wall.size[0], thickness, "side thickness")
    for name in ("Bottom", "Roof", "Rear"):
        near(state.part(name).size[0], width + 2 * thickness, f"{name} width")


def test_wood_thickness(model):
    state = model.edit("frame_wood_thickness_mm", 13)
    opening(state, 844, 13)
    near(state.part("Bottom").size[2], 13, "bottom thickness")
    near(state.part("Roof").size[2], 13, "roof thickness")
    near(state.part("Left").minimum[2], 13, "left sits on bottom")
    near(state.part("Right").minimum[2], 13, "right sits on bottom")
    near(state.part("Roof").maximum[2], 388, "overall height")
    for bracket in brackets(state):
        near(abs(bracket.origin[0]), 435, "bracket follows outside width")
        near(bracket.volume, 35136.38448349045, "bracket volume", 0.05)
    near(state.part("TopLeft-Front").origin[2], 388, "top bracket follows roof")
    # Shared component fixing seats follow material thickness; check two
    # oppositely oriented physical occurrences.
    holes = [{"axis": axis, "point_mm": point, "radius_mm": 2.7}
             for distance in (25, 43)
             for axis, point in (("z", [distance, 0, 0]),
                                 ("x", [0, 0, -distance]))]
    for name in ("TopLeft-Front", "BottomRight-Rear"):
        state.part(name).require_bores(holes)


def test_opening_width(model):
    state = model.edit("opening_width_mm", 854)
    opening(state, 854, 12)
    near(state.part("GlassTop").size[0], 854, "glazing strip follows opening")
    near(state.part("Window").size[0], 840, "window stock width unchanged")
    for bracket in brackets(state):
        near(abs(bracket.origin[0]), 439, "bracket follows outside width")


def test_panel_recess(model):
    state = model.edit("panel_recess_depth_mm", 27)
    for index in range(1, 6):
        panel = state.part(f"Panel-{index}")
        near(panel.minimum[1], 27, "panel front recess")
        near(panel.size[1], 14.5, "panel thickness unchanged")
        near(panel.origin[0], (index - 3) * 160, "panel pitch")
    near(state.part("Window").minimum[1], 12, "window stays fixed")


def test_cabinet_depth(model):
    state = model.edit("cabinet_depth_mm", 105)
    for name in ("Bottom", "Left", "Right"):
        near(state.part(name).size[1], 105, f"{name} depth")
    near(state.part("Rear").minimum[1], 105, "rear follows cabinet")
    near(state.part("Roof").maximum[1], 115, "roof overlaps back")
    for corner in ("TopLeft", "TopRight", "BottomRight", "BottomLeft"):
        near(state.part(f"{corner}-Rear").origin[1], 93, "rear bracket follows depth")


def test_bracket_width(model):
    state = model.edit("bracket_width_mm", 26)
    linked = {b.component for b in brackets(state)}
    if len(linked) != 1:
        raise AssertionError("Eight brackets must reuse one native definition")
    for bracket in brackets(state):
        near(bracket.size[1], 26, "bracket width")
        near(bracket.volume, 38256.53174226175, "independent bracket volume", 0.05)
    near(state.part("TopLeft-Front").origin[1], 13, "front bracket datum")
    near(state.part("TopLeft-Rear").origin[1], 87, "rear bracket datum")


def test_corner_radius(model):
    state = model.edit("corner_radius_mm", 5)
    for name, depth in (("Bottom", 100), ("Roof", 120)):
        expected = 868 * depth * 12 - 2 * depth * 5**2 * (1 - pi / 4)
        near(state.part(name).volume, expected, f"{name} rounded corners", 0.05)
    for bracket in brackets(state):
        near(bracket.volume, 35182.89299351899, "independent radius volume", 0.05)
