"""Drawing of generated shapes onto pygame surfaces."""

from __future__ import annotations

import pygame

from poly_art.shapes import Circle, Polygon, Rect, Shape


def draw_shape(surface: pygame.Surface, shape: Shape) -> None:
    match shape:
        case Polygon(points=points, color=color):
            pygame.draw.polygon(surface, color, points)
        case Circle(center=center, radius=radius, color=color):
            pygame.draw.circle(surface, color, center, radius)
        case Rect(x=x, y=y, width=w, height=h, color=color):
            pygame.draw.rect(surface, color, pygame.Rect(x, y, w, h))
        case _:
            raise TypeError(f"unknown shape: {shape!r}")
