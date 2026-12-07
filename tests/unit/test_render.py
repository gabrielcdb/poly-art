import pygame
import pytest

from poly_art.render import draw_shape
from poly_art.shapes import Circle, Polygon, Rect


@pytest.fixture
def surface():
    return pygame.Surface((50, 50))


def test_draw_polygon(surface):
    draw_shape(surface, Polygon(((0, 0), (49, 0), (0, 49)), (255, 0, 0)))
    assert surface.get_at((2, 2))[:3] == (255, 0, 0)


def test_draw_circle(surface):
    draw_shape(surface, Circle((25, 25), 10, (0, 255, 0)))
    assert surface.get_at((25, 25))[:3] == (0, 255, 0)
    assert surface.get_at((0, 0))[:3] == (0, 0, 0)


def test_draw_rect(surface):
    draw_shape(surface, Rect(10, 10, 5, 5, (0, 0, 255)))
    assert surface.get_at((12, 12))[:3] == (0, 0, 255)
    assert surface.get_at((16, 16))[:3] == (0, 0, 0)


def test_unknown_shape(surface):
    with pytest.raises(TypeError):
        draw_shape(surface, object())
