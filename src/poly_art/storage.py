"""Where saved takes go."""

from __future__ import annotations

from pathlib import Path


def next_take_path(directory: Path, extension: str = "jpeg", prefix: str = "take") -> Path:
    """Return the first ``<prefix><n>.<extension>`` in ``directory`` that does not exist yet."""
    extension = extension.lstrip(".")
    n = 0
    while (path := directory / f"{prefix}{n}.{extension}").exists():
        n += 1
    return path
