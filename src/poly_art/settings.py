"""User-adjustable generation settings (pure logic, no pygame)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Literal

Color = tuple[int, int, int]
End = Literal["low", "high"]

MIN_FPS = 5
MAX_FPS = 100
FPS_STEP = 5


class ArtMode(Enum):
    """The kind of art being generated."""

    POLY = "poly"
    CIRCLE = "circle"
    RECT = "rect"
    MIXED = "mixed"

    @property
    def title(self) -> str:
        return {
            ArtMode.POLY: "Poly Art",
            ArtMode.CIRCLE: "Circle Art",
            ArtMode.RECT: "Rect Art",
            ArtMode.MIXED: "Mixed Art",
        }[self]

    @property
    def size_label(self) -> str:
        """Label of the main numeric range for this mode."""
        return {
            ArtMode.POLY: "Points number: ",
            ArtMode.CIRCLE: "Circle size: ",
            ArtMode.RECT: "Side size: ",
            ArtMode.MIXED: "Side/circle size: ",
        }[self]

    def next(self) -> ArtMode:
        """The next mode in the carousel (stops at the last one)."""
        modes = list(ArtMode)
        return modes[min(modes.index(self) + 1, len(modes) - 1)]

    def previous(self) -> ArtMode:
        """The previous mode in the carousel (stops at the first one)."""
        modes = list(ArtMode)
        return modes[max(modes.index(self) - 1, 0)]


@dataclass
class IntRange:
    """An inclusive ``[low, high]`` range with ``minimum <= low < high <= maximum``."""

    low: int
    high: int
    minimum: int
    maximum: int

    def __post_init__(self) -> None:
        if not (self.minimum <= self.low < self.high <= self.maximum):
            raise ValueError(
                f"invalid range {self.low}..{self.high} within {self.minimum}..{self.maximum}"
            )

    def adjust(self, end: End, delta: int) -> bool:
        """Move one end of the range by ``delta``.

        The change is refused (and ``False`` returned) if it would leave the allowed
        bounds or make the range empty (low must stay strictly below high).
        """
        low, high = self.low, self.high
        if end == "low":
            low += delta
        else:
            high += delta
        if not (self.minimum <= low < high <= self.maximum):
            return False
        self.low, self.high = low, high
        return True

    def pick(self, rng: random.Random) -> int:
        return rng.randint(self.low, self.high)

    def __str__(self) -> str:
        return f"{self.low} , {self.high}"


def _color_range() -> IntRange:
    return IntRange(0, 255, 0, 255)


@dataclass
class Settings:
    """Everything the menu lets the user tune."""

    mode: ArtMode = ArtMode.POLY
    red: IntRange = field(default_factory=_color_range)
    green: IntRange = field(default_factory=_color_range)
    blue: IntRange = field(default_factory=_color_range)
    # Number of polygon points, circle radius or rectangle side, depending on mode.
    size: IntRange = field(default_factory=lambda: IntRange(3, 6, 3, 1000))
    # Number of polygon points in mixed mode (size is then used for circles/rects).
    mixed_points: IntRange = field(default_factory=lambda: IntRange(3, 6, 3, 1000))
    fps: int = 5

    def random_color(self, rng: random.Random) -> Color:
        return (self.red.pick(rng), self.green.pick(rng), self.blue.pick(rng))

    def change_speed(self, delta: int) -> bool:
        """Change the drawing speed (shapes per second) by ``delta``, clamped to limits."""
        new = self.fps + delta
        if not MIN_FPS <= new <= MAX_FPS:
            return False
        self.fps = new
        return True

    def range(self, name: str) -> IntRange:
        value = getattr(self, name)
        if not isinstance(value, IntRange):
            raise KeyError(name)
        return value
