import random

import pytest

from poly_art.settings import MAX_FPS, MIN_FPS, ArtMode, IntRange, Settings


def test_range_rejects_invalid_construction():
    with pytest.raises(ValueError):
        IntRange(5, 5, 0, 10)
    with pytest.raises(ValueError):
        IntRange(-1, 5, 0, 10)


def test_range_adjust_within_bounds():
    r = IntRange(0, 255, 0, 255)
    assert r.adjust("low", 1)
    assert (r.low, r.high) == (1, 255)
    assert r.adjust("high", -10)
    assert r.high == 245


@pytest.mark.parametrize(
    ("end", "delta"),
    [("low", -1), ("high", 1)],
)
def test_range_adjust_refuses_leaving_bounds(end, delta):
    r = IntRange(0, 255, 0, 255)
    assert not r.adjust(end, delta)
    assert (r.low, r.high) == (0, 255)


def test_range_low_never_reaches_high():
    r = IntRange(3, 5, 3, 1000)
    assert r.adjust("low", 1)
    assert not r.adjust("low", 1)
    assert not r.adjust("high", -1)
    assert (r.low, r.high) == (4, 5)


def test_range_pick_is_inclusive():
    r = IntRange(3, 4, 3, 10)
    rng = random.Random(0)
    assert {r.pick(rng) for _ in range(100)} == {3, 4}


def test_range_str():
    assert str(IntRange(3, 6, 3, 10)) == "3 , 6"


def test_mode_carousel_clamps_at_ends():
    assert ArtMode.POLY.previous() is ArtMode.POLY
    assert ArtMode.POLY.next() is ArtMode.CIRCLE
    assert ArtMode.MIXED.next() is ArtMode.MIXED
    assert ArtMode.MIXED.previous() is ArtMode.RECT


def test_mode_labels_are_english():
    assert ArtMode.CIRCLE.title == "Circle Art"
    assert all(m.size_label.endswith(": ") for m in ArtMode)


def test_default_settings_match_original():
    s = Settings()
    assert s.mode is ArtMode.POLY
    assert (s.red.low, s.red.high) == (0, 255)
    assert (s.size.low, s.size.high) == (3, 6)
    assert s.fps == MIN_FPS


def test_change_speed_is_clamped():
    s = Settings()
    assert not s.change_speed(-5)
    while s.change_speed(5):
        pass
    assert s.fps == MAX_FPS


def test_random_color_respects_ranges():
    s = Settings(red=IntRange(10, 11, 0, 255), green=IntRange(0, 1, 0, 255))
    rng = random.Random(1)
    for _ in range(50):
        r, g, b = s.random_color(rng)
        assert r in (10, 11)
        assert g in (0, 1)
        assert 0 <= b <= 255


def test_range_lookup_by_name():
    s = Settings()
    assert s.range("blue") is s.blue
    with pytest.raises(KeyError):
        s.range("fps")
