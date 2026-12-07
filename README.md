# Poly Art

[![CI](https://github.com/gabrielcdb/poly-art/actions/workflows/ci.yml/badge.svg)](https://github.com/gabrielcdb/poly-art/actions/workflows/ci.yml)

A small generative-art toy built with [pygame-ce](https://pyga.me/): it keeps stacking random
polygons, circles and rectangles on a 1920x1080 canvas, using colour and size ranges you pick in a
menu, and saves the takes you like as images.

| Mixed art | Poly art (blue palette) |
| --- | --- |
| ![Mixed art](docs/mixed-art.png) | ![Poly art](docs/poly-art.png) |

![Settings menu](docs/menu.png)

## Features

- Four modes: **Poly** (random polygons), **Circle**, **Rect** and **Mixed** (a random mix of all three).
- Per-channel colour ranges (red / green / blue min and max) to steer the palette.
- Size range: number of polygon points, circle radius or rectangle side, depending on the mode.
  Mixed mode has a separate polygon-points range.
- Live preview of the current settings in the corner of the menu.
- Adjustable speed (5 to 100 shapes per second); press-and-hold the `+`/`-` buttons to auto-repeat.
- Pause at any time and save the canvas as `take0.jpeg`, `take1.jpeg`, ... (never overwrites).
- The window scales down to fit smaller screens while the art is always saved at full resolution.

## Install

Requires Python 3.10+.

```bash
git clone https://github.com/gabrielcdb/poly-art.git
cd poly-art
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e .
```

## Usage

```bash
poly-art                       # or: python -m poly_art
poly-art -o my_takes --format png --seed 42
```

| Option | Description |
| --- | --- |
| `-o, --output-dir DIR` | Where takes are saved (default: current directory, created if missing). |
| `--format {jpeg,png,bmp}` | Image format of saved takes (default: `jpeg`). |
| `--size WxH` | Canvas size (default `1920x1080`; the menu layout is designed for it). |
| `--seed N` | Random seed for reproducible art. |
| `--max-frames N` | Quit after N frames (used for headless smoke tests). |
| `-v, --verbose` | Debug logging. |

### Controls

| Where | Input | Action |
| --- | --- | --- |
| Menu | Click `<-` / `->` | Switch mode (Poly, Circle, Rect, Mixed) |
| Menu | Click / hold `+` `-` | Adjust a range end or the speed |
| Menu | `Space` | Start a new canvas |
| Drawing | `Space` | Pause / resume (the canvas is kept) |
| Drawing / paused | `Return` | Save the current canvas |
| Drawing / paused | `Escape` | Back to the menu |
| Anywhere | Close the window | Quit |

## Project structure

```
src/poly_art/
  settings.py   # ArtMode, IntRange and Settings: the tunable parameters (pure Python)
  shapes.py     # Shape dataclasses and random generation (pure Python)
  storage.py    # next free take0/take1/... file name
  render.py     # draws a shape on a pygame Surface
  app.py        # PolyArtApp: menu / drawing / paused state machine, buttons, saving
  cli.py        # argparse entry point, window creation
  assets/icon.ico
tests/
  unit/         # settings, shape generation, storage, rendering, CLI parsing
  integration/  # drives the real app headlessly (SDL dummy driver) and runs the entry point
```

Generation logic has no pygame dependency, so it is tested in isolation; the app exposes
`handle_event` / `update` / `draw` / `step(now, events)` so tests can feed it synthetic events and
timestamps instead of a real window.

## Testing

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check .
pytest
```

Tests set `SDL_VIDEODRIVER=dummy`, so no display is needed (CI runs on Ubuntu with Python 3.11-3.13).

## Building a standalone executable (optional)

The original version was shipped as a frozen Windows executable. You can build one with
[PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Poly Art" --paths src --icon src/poly_art/assets/icon.ico ^
    --add-data "src/poly_art/assets;poly_art/assets" src/poly_art/__main__.py
```

(Use `\` instead of `^` and `:` instead of `;` in `--add-data` on macOS/Linux.) The executable is
written to `dist/`.

## License

[MIT](LICENSE)
