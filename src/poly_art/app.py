"""The interactive pygame application: settings menu, drawing and saving."""

from __future__ import annotations

import logging
import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

import pygame

from poly_art.render import draw_shape
from poly_art.settings import FPS_STEP, ArtMode, Color, End, Settings
from poly_art.shapes import Area, Shape, generate_shape
from poly_art.storage import next_take_path

log = logging.getLogger(__name__)

WHITE: Color = (255, 255, 255)
BLACK: Color = (0, 0, 0)
GREEN: Color = (0, 255, 0)

MENU_FPS = 60
PAUSED_FPS = 30
PREVIEW_INTERVAL = 1.0  # seconds between two menu preview shapes
HOLD_DELAY = 0.5  # seconds a +/- button must be held before it auto-repeats
SAVED_BANNER_DURATION = 1.5  # seconds

# Offsets (from the instructions block) of the setting rows, as in the original layout.
ROW_RED, ROW_GREEN, ROW_BLUE, ROW_SIZE, ROW_MIXED = 100, 200, 300, 400, 460


class State(Enum):
    MENU = auto()
    DRAWING = auto()
    PAUSED = auto()


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    action: Callable[[], object]
    repeatable: bool = True
    mixed_only: bool = False


class PolyArtApp:
    """Owns the state machine; ``run`` drives it with real events, tests can drive it directly."""

    def __init__(
        self,
        screen: pygame.Surface,
        *,
        output_dir: Path = Path(),
        image_format: str = "jpeg",
        settings: Settings | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.canvas = pygame.Surface((self.width, self.height))
        self.output_dir = output_dir
        self.image_format = image_format
        self.settings = settings or Settings()
        self.rng = rng or random.Random()
        self.state = State.MENU
        self.running = True

        self.preview_area = Area(self.width - 420, self.height - 580, self.width, self.height)
        self.preview: Shape | None = None
        self._last_preview = -float("inf")
        self._held: tuple[Button, float] | None = None
        self._saved_until = -float("inf")
        self.last_saved: Path | None = None

        self._title_font = pygame.font.Font(None, 200)
        self._font = pygame.font.Font(None, 90)
        self._small_font = pygame.font.Font(None, 40)
        self._texts = {
            "start": self._font.render("Press space to start and pause the art", True, WHITE),
            "menu": self._font.render("Press escape to go back to the menu", True, WHITE),
            "save": self._font.render("Press return to save your take", True, WHITE),
            "red": self._font.render("Red random value: ", True, WHITE),
            "green": self._font.render("Green random value: ", True, WHITE),
            "blue": self._font.render("Blue random value: ", True, WHITE),
            "mixed": self._font.render("Points number: ", True, WHITE),
            "speed": self._font.render("Speed", True, WHITE),
        }
        self._saved_banner = self._title_font.render("SAVED", True, GREEN)
        self.buttons: list[Button] = []
        self._build_layout()

    # ------------------------------------------------------------------ layout
    @property
    def _block_origin(self) -> tuple[int, int]:
        start = self._texts["start"]
        return (
            int(self.width / 2 - start.get_width() / 2),
            int(self.height / 2 - start.get_height() / 2),
        )

    def _build_layout(self) -> None:
        """Create the menu buttons (positions follow the original 1920x1080 layout)."""
        x0, y0 = self._block_origin
        low_x = x0 + self._texts["red"].get_width() + 100
        high_x = low_x + 370
        buttons: list[Button] = []

        def range_buttons(name: str, row: int, mixed_only: bool = False) -> None:
            for x, end in ((low_x, "low"), (high_x, "high")):
                for dy, label, delta in ((0, "+", 1), (30, "-", -1)):
                    buttons.append(
                        Button(
                            pygame.Rect(x, y0 + row + dy, 20, 20),
                            label,
                            self._range_action(name, end, delta),
                            mixed_only=mixed_only,
                        )
                    )

        range_buttons("red", ROW_RED)
        range_buttons("green", ROW_GREEN)
        range_buttons("blue", ROW_BLUE)
        range_buttons("size", ROW_SIZE)
        range_buttons("mixed_points", ROW_MIXED, mixed_only=True)

        speed_y = int(self.height * 5 / 6)
        buttons.append(
            Button(
                pygame.Rect(5, speed_y, 20, 20), "+", lambda: self.settings.change_speed(FPS_STEP)
            )
        )
        buttons.append(
            Button(
                pygame.Rect(5, speed_y + 30, 20, 20),
                "-",
                lambda: self.settings.change_speed(-FPS_STEP),
            )
        )

        # Mode carousel arrows, placed around the widest possible title.
        title_w = self._title_font.size("Mixed Art")[0]
        cx = self.width // 2
        buttons.append(
            Button(
                pygame.Rect(cx + title_w // 2 + 70, 120, 50, 25),
                "->",
                lambda: self.set_mode(self.settings.mode.next()),
                repeatable=False,
            )
        )
        buttons.append(
            Button(
                pygame.Rect(cx - title_w // 2 - 120, 120, 50, 25),
                "<-",
                lambda: self.set_mode(self.settings.mode.previous()),
                repeatable=False,
            )
        )
        self.buttons = buttons

    def _range_action(self, name: str, end: End, delta: int) -> Callable[[], bool]:
        return lambda: self.settings.range(name).adjust(end, delta)

    def visible_buttons(self) -> list[Button]:
        mixed = self.settings.mode is ArtMode.MIXED
        return [b for b in self.buttons if mixed or not b.mixed_only]

    # ------------------------------------------------------------------ actions
    def set_mode(self, mode: ArtMode) -> None:
        self.settings.mode = mode
        self._last_preview = -float("inf")  # show a shape of the new kind right away

    def start(self) -> None:
        self.canvas.fill(BLACK)
        self.state = State.DRAWING

    def save_take(self, now: float | None = None) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = next_take_path(self.output_dir, self.image_format)
        pygame.image.save(self.canvas, str(path))
        self.last_saved = path
        self._saved_until = (time.monotonic() if now is None else now) + SAVED_BANNER_DURATION
        log.info("Saved %s", path)
        return path

    # ------------------------------------------------------------------ events
    def handle_event(self, event: pygame.event.Event, now: float) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.state is State.MENU:
            self._handle_menu_event(event, now)
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_SPACE:
            self.state = State.PAUSED if self.state is State.DRAWING else State.DRAWING
        elif event.key == pygame.K_ESCAPE:
            self.state = State.MENU
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.save_take(now)

    def _handle_menu_event(self, event: pygame.event.Event, now: float) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self._held = None
            self.start()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.visible_buttons():
                if button.rect.collidepoint(event.pos):
                    button.action()
                    if button.repeatable:
                        self._held = (button, now)
                    break
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._held = None

    # ------------------------------------------------------------------ frames
    @property
    def frame_rate(self) -> int:
        return {
            State.MENU: MENU_FPS,
            State.DRAWING: self.settings.fps,
            State.PAUSED: PAUSED_FPS,
        }[self.state]

    def update(self, now: float) -> None:
        if self.state is State.MENU:
            if self._held and now - self._held[1] > HOLD_DELAY:
                self._held[0].action()
            if now - self._last_preview > PREVIEW_INTERVAL:
                self._last_preview = now
                self.preview = generate_shape(self.settings, self.preview_area, self.rng)
        elif self.state is State.DRAWING:
            shape = generate_shape(self.settings, Area.full((self.width, self.height)), self.rng)
            draw_shape(self.canvas, shape)

    def draw(self, now: float) -> None:
        if self.state is State.MENU:
            self._draw_menu()
        else:
            self.screen.blit(self.canvas, (0, 0))
        if now < self._saved_until:
            banner = self._saved_banner
            self.screen.blit(
                banner,
                (
                    self.width // 2 - banner.get_width() // 2,
                    self.height // 2 - banner.get_height() // 2,
                ),
            )

    def _draw_menu(self) -> None:
        screen, s, t = self.screen, self.settings, self._texts
        screen.fill(BLACK)
        if self.preview is not None:
            draw_shape(screen, self.preview)
        r, g, b = self.preview.color if self.preview is not None else WHITE

        x0, y0 = self._block_origin
        value_x = x0 + t["red"].get_width() + 150
        screen.blit(t["start"], (x0, y0 - 200))
        screen.blit(t["menu"], (x0, y0 - 100))
        screen.blit(t["save"], (x0, y0))
        rows = [
            (t["red"], str(s.red), (r, 0, 0), ROW_RED),
            (t["green"], str(s.green), (0, g, 0), ROW_GREEN),
            (t["blue"], str(s.blue), (0, 0, b), ROW_BLUE),
            (self._font.render(s.mode.size_label, True, WHITE), str(s.size), WHITE, ROW_SIZE),
        ]
        if s.mode is ArtMode.MIXED:
            rows.append((t["mixed"], str(s.mixed_points), WHITE, ROW_MIXED))
        for label, value, color, row in rows:
            screen.blit(label, (x0, y0 + row))
            screen.blit(self._font.render(value, True, color), (value_x, y0 + row))

        title = self._title_font.render(s.mode.title, True, WHITE)
        screen.blit(title, (self.width // 2 - title.get_width() // 2, 100))
        speed_y = int(self.height * 5 / 6)
        screen.blit(t["speed"], (50, speed_y))
        screen.blit(
            self._font.render(str(s.fps), True, WHITE),
            (50 + t["speed"].get_width() + 10, speed_y),
        )

        for button in self.visible_buttons():
            pygame.draw.rect(screen, WHITE, button.rect)
            glyph = self._small_font.render(button.label, True, BLACK)
            screen.blit(glyph, glyph.get_rect(center=button.rect.center))

    def step(
        self, now: float | None = None, events: list[pygame.event.Event] | None = None
    ) -> None:
        """Process one frame: events, simulation and drawing (without flipping)."""
        now = time.monotonic() if now is None else now
        for event in pygame.event.get() if events is None else events:
            self.handle_event(event, now)
            if not self.running:
                return
        self.update(now)
        self.draw(now)

    def run(self, max_frames: int | None = None) -> None:
        """Main loop. ``max_frames`` stops after that many frames (useful for smoke tests)."""
        clock = pygame.time.Clock()
        frames = 0
        while self.running and (max_frames is None or frames < max_frames):
            self.step()
            if not self.running:
                break
            pygame.display.flip()
            clock.tick(self.frame_rate)
            frames += 1
