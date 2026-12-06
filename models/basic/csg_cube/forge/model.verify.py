"""Check uniform CSG scaling from the independent 50 mm volume oracle."""
from math import isclose


def check_scale(body, size):
    half = size / 2
    for actual, expected in ((body.minimum, -half), (body.maximum, half)):
        assert all(isclose(v, expected, rel_tol=0, abs_tol=0.0001)
                   for v in actual)
    expected_volume = 36621.8354519 * (size / 50) ** 3
    assert isclose(body.volume, expected_volume, rel_tol=0, abs_tol=1)


def test_scale_up(model):
    check_scale(model.edit("size_mm", 60), 60)


def test_scale_down(model):
    check_scale(model.edit("size_mm", 40), 40)
