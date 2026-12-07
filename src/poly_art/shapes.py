"""Random shape generation (pure logic, no pygame)."""

from __future__ import annotations

import random
from dataclasses import dataclass

from poly_art.settings import ArtMode, Color, Settings

Point = tuple[int, int]

CANVAS_SIZE = (1920, 1080)


@dataclass(frozen=True)
class Area:
    """Inclusive rectangular area in which random points are picked."""

    left: int
    top: int
    right: int
    bottom: int

    @classmethod
    def full(cls, size: tuple[int, int] = CANVAS_SIZE) -> Area:
        return cls(0, 0, size[0], size[1])

    def random_point(self, rng: random.Random) -> Point:
        return (rng.randint(self.left, self.right), rng.randint(self.top, self.bottom))


@dataclass(frozen=True)
class Polygon:
    points: tuple[Point, ...]
    color: Color


@dataclass(frozen=True)
class Circle:
    center: Point
    radius: int
    color: Color


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    width: int
    height: int
    color: Color


Shape = Polygon | Circle | Rect

BASIC_MODES = (ArtMode.POLY, ArtMode.CIRCLE, ArtMode.RECT)


def random_polygon(n: int, area: Area, color: Color, rng: random.Random) -> Polygon:
    if n < 3:
        raise ValueError("a polygon needs at least 3 points")
    return Polygon(tuple(area.random_point(rng) for _ in range(n)), color)


def generate_shape(settings: Settings, area: Area, rng: random.Random) -> Shape:
    """Generate one random shape according to the settings' mode and ranges."""
    mode = settings.mode
    points_range = settings.size
    if mode is ArtMode.MIXED:
        mode = rng.choice(BASIC_MODES)
        points_range = settings.mixed_points
    color = settings.random_color(rng)
    if mode is ArtMode.POLY:
        return random_polygon(points_range.pick(rng), area, color, rng)
    if mode is ArtMode.CIRCLE:
        return Circle(area.random_point(rng), settings.size.pick(rng), color)
    x, y = area.random_point(rng)
    return Rect(x, y, settings.size.pick(rng), settings.size.pick(rng), color)
