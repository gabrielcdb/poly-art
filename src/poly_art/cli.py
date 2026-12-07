"""Command-line entry point."""

from __future__ import annotations

import argparse
import logging
import os
import random
import sys
from importlib import resources
from pathlib import Path
from typing import TYPE_CHECKING

from poly_art.shapes import CANVAS_SIZE

if TYPE_CHECKING:
    import pygame


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="poly-art",
        description="Generate random low-poly / shape art and save your favourite takes.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path(),
        help="directory where takes are saved (default: current directory)",
    )
    parser.add_argument(
        "--format",
        choices=("jpeg", "png", "bmp"),
        default="jpeg",
        help="image format of saved takes (default: jpeg)",
    )
    parser.add_argument(
        "--size",
        type=lambda s: tuple(int(v) for v in s.lower().split("x")),
        default=CANVAS_SIZE,
        metavar="WxH",
        help="canvas size in pixels (default: 1920x1080; the menu layout is designed for it)",
    )
    parser.add_argument("--seed", type=int, help="random seed, for reproducible art")
    parser.add_argument(
        "--max-frames",
        type=int,
        help="quit automatically after this many frames (useful for smoke tests)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="enable debug logging")
    return parser


def _enable_windows_dpi_awareness() -> None:
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):  # pragma: no cover - best effort only
            pass


def _create_window(size: tuple[int, int]) -> pygame.Surface:
    import pygame

    try:
        # SCALED keeps the logical canvas size and fits the window to smaller screens.
        return pygame.display.set_mode(size, pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:
        return pygame.display.set_mode(size)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )
    if len(args.size) != 2 or min(args.size) <= 0:
        build_parser().error("--size must look like 1920x1080")

    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame

    from poly_art.app import PolyArtApp

    _enable_windows_dpi_awareness()
    pygame.init()
    try:
        screen = _create_window(args.size)
        pygame.display.set_caption("Poly Art")
        try:
            icon_file = resources.files("poly_art") / "assets" / "icon.ico"
            with resources.as_file(icon_file) as icon_path:
                pygame.display.set_icon(pygame.image.load(str(icon_path)))
        except (pygame.error, FileNotFoundError):
            logging.getLogger(__name__).debug("Could not load window icon", exc_info=True)

        app = PolyArtApp(
            screen,
            output_dir=args.output_dir,
            image_format=args.format,
            rng=random.Random(args.seed),
        )
        app.run(max_frames=args.max_frames)
    finally:
        pygame.quit()
    return 0
