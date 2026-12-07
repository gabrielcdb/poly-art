import random

import pytest

from poly_art.settings import ArtMode, IntRange, Settings
from poly_art.shapes import Area, Circle, Polygon, Rect, generate_shape, random_polygon

AREA = Area(100, 200, 300, 400)


def _inside(point, area=AREA):
    x, y = point
    return area.left <= x <= area.right and area.top <= y <= area.bottom


def test_full_area_matches_canvas():
    assert Area.full((640, 480)) == Area(0, 0, 640, 480)


def test_random_polygon_points_inside_area():
    poly = random_polygon(7, AREA, (1, 2, 3), random.Random(0))
    assert len(poly.points) == 7
    assert all(_inside(p) for p in poly.points)
    assert poly.color == (1, 2, 3)


def test_random_polygon_needs_three_points():
    with pytest.raises(ValueError):
        random_polygon(2, AREA, (0, 0, 0), random.Random(0))


def test_poly_mode_uses_size_range_for_point_count():
    s = Settings(mode=ArtMode.POLY, size=IntRange(4, 5, 3, 1000))
    rng = random.Random(2)
    for _ in range(30):
        shape = generate_shape(s, AREA, rng)
        assert isinstance(shape, Polygon)
        assert len(shape.points) in (4, 5)


def test_circle_mode_uses_size_range_for_radius():
    s = Settings(mode=ArtMode.CIRCLE, size=IntRange(10, 20, 3, 1000))
    shape = generate_shape(s, AREA, random.Random(3))
    assert isinstance(shape, Circle)
    assert 10 <= shape.radius <= 20
    assert _inside(shape.center)


def test_rect_mode_uses_size_range_for_sides():
    s = Settings(mode=ArtMode.RECT, size=IntRange(10, 20, 3, 1000))
    shape = generate_shape(s, AREA, random.Random(4))
    assert isinstance(shape, Rect)
    assert 10 <= shape.width <= 20
    assert 10 <= shape.height <= 20
    assert _inside((shape.x, shape.y))


def test_mixed_mode_produces_all_kinds_and_uses_mixed_point_range():
    s = Settings(
        mode=ArtMode.MIXED,
        size=IntRange(50, 60, 3, 1000),
        mixed_points=IntRange(8, 9, 3, 1000),
    )
    rng = random.Random(5)
    shapes = [generate_shape(s, AREA, rng) for _ in range(200)]
    assert {type(sh) for sh in shapes} == {Polygon, Circle, Rect}
    for sh in shapes:
        if isinstance(sh, Polygon):
            assert len(sh.points) in (8, 9)


def test_generation_is_reproducible_with_seed():
    s = Settings(mode=ArtMode.MIXED)
    a = [generate_shape(s, AREA, random.Random(42)) for _ in range(3)]
    b = [generate_shape(s, AREA, random.Random(42)) for _ in range(3)]
    assert a == b
