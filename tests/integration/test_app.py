"""Drive the real pygame app headlessly (SDL dummy video driver)."""

import random

import pygame
import pytest

from poly_art.app import HOLD_DELAY, PolyArtApp, State
from poly_art.settings import ArtMode

pytestmark = pytest.mark.integration


@pytest.fixture
def app(tmp_path):
    pygame.init()
    screen = pygame.display.set_mode((1920, 1080))
    yield PolyArtApp(screen, output_dir=tmp_path / "takes", rng=random.Random(0))
    pygame.quit()


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k)


def click(pos, down=True):
    kind = pygame.MOUSEBUTTONDOWN if down else pygame.MOUSEBUTTONUP
    return pygame.event.Event(kind, button=1, pos=pos)


def button(app, label, index=0):
    return [b for b in app.visible_buttons() if b.label == label][index]


def non_black_pixels(surface):
    return pygame.transform.average_color(surface)[:3] != (0, 0, 0)


def test_menu_renders_preview(app):
    app.step(now=0.0, events=[])
    assert app.state is State.MENU
    assert app.preview is not None
    assert non_black_pixels(app.screen)


def test_clicking_buttons_changes_settings(app):
    red_low_plus = app.visible_buttons()[0]
    app.step(now=0.0, events=[click(red_low_plus.rect.center), click((0, 0), down=False)])
    assert app.settings.red.low == 1


def test_holding_a_button_repeats(app):
    red_low_plus = app.visible_buttons()[0]
    app.step(now=0.0, events=[click(red_low_plus.rect.center)])
    app.step(now=HOLD_DELAY / 2, events=[])
    assert app.settings.red.low == 1
    for i in range(5):
        app.step(now=HOLD_DELAY + 0.1 + i / 60, events=[])
    assert app.settings.red.low == 6
    app.step(now=2.0, events=[click((0, 0), down=False)])
    app.step(now=2.1, events=[])
    assert app.settings.red.low == 6


def test_speed_buttons(app):
    app.step(now=0.0, events=[click(button(app, "+", -1).rect.center)])
    assert app.settings.fps == 10


def test_mode_arrows_and_mixed_only_buttons(app):
    count = len(app.visible_buttons())
    right = button(app, "->")
    for i in range(3):
        app.step(now=float(i), events=[click(right.rect.center), click((0, 0), down=False)])
    assert app.settings.mode is ArtMode.MIXED
    assert len(app.visible_buttons()) == count + 4
    app.step(now=5.0, events=[click(button(app, "<-").rect.center)])
    assert app.settings.mode is ArtMode.RECT


def test_drawing_accumulates_shapes(app):
    app.step(now=0.0, events=[key(pygame.K_SPACE)])
    assert app.state is State.DRAWING
    for i in range(20):
        app.step(now=0.1 * i, events=[])
    assert non_black_pixels(app.canvas)


def test_pause_and_resume_keep_the_canvas(app):
    app.step(now=0.0, events=[key(pygame.K_SPACE)])
    for i in range(10):
        app.step(now=0.1 * i, events=[])
    snapshot = app.canvas.copy()
    app.step(now=2.0, events=[key(pygame.K_SPACE)])
    assert app.state is State.PAUSED
    app.step(now=2.1, events=[])
    app.handle_event(key(pygame.K_SPACE), now=2.2)
    assert app.state is State.DRAWING
    # Resuming must not wipe the art drawn so far.
    assert pygame.image.tobytes(app.canvas, "RGB") == pygame.image.tobytes(snapshot, "RGB")


def test_saving_writes_numbered_images_without_banner(app):
    app.step(now=0.0, events=[key(pygame.K_SPACE)])
    for i in range(10):
        app.step(now=0.1 * i, events=[])
    app.step(now=2.0, events=[key(pygame.K_SPACE), key(pygame.K_RETURN)])
    app.step(now=2.1, events=[key(pygame.K_RETURN)])
    files = sorted(p.name for p in app.output_dir.iterdir())
    assert files == ["take0.jpeg", "take1.jpeg"]
    loaded = pygame.image.load(str(app.output_dir / "take0.jpeg"))
    assert loaded.get_size() == (1920, 1080)


def test_saved_png_matches_canvas_and_banner_is_overlay_only(app):
    app.image_format = "png"
    app.step(now=0.0, events=[key(pygame.K_SPACE)])
    for i in range(10):
        app.step(now=0.1 * i, events=[])
    app.step(now=2.0, events=[key(pygame.K_SPACE), key(pygame.K_RETURN)])
    saved = pygame.image.load(str(app.last_saved))
    assert pygame.image.tobytes(saved, "RGB") == pygame.image.tobytes(app.canvas, "RGB")
    # While the banner is visible the screen differs from the canvas, afterwards it does not.
    assert pygame.image.tobytes(app.screen, "RGB") != pygame.image.tobytes(app.canvas, "RGB")
    app.step(now=10.0, events=[])
    assert pygame.image.tobytes(app.screen, "RGB") == pygame.image.tobytes(app.canvas, "RGB")


def test_escape_returns_to_menu_and_restart_clears(app):
    app.step(now=0.0, events=[key(pygame.K_SPACE)])
    for i in range(10):
        app.step(now=0.1 * i, events=[])
    app.step(now=2.0, events=[key(pygame.K_ESCAPE)])
    assert app.state is State.MENU
    app.handle_event(key(pygame.K_SPACE), now=3.0)
    assert app.state is State.DRAWING
    assert pygame.transform.average_color(app.canvas)[:3] == (0, 0, 0)


def test_quit_event_stops_the_loop(app):
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    app.run(max_frames=100)
    assert not app.running


def test_run_stops_after_max_frames(app):
    app.run(max_frames=3)
    assert app.running
