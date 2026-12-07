"""Run the real entry point headlessly."""

import os
import subprocess
import sys

import pytest

pytestmark = pytest.mark.integration


def _env():
    env = dict(os.environ)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    return env


@pytest.mark.parametrize(
    "args", [["-m", "poly_art"], ["-c", "from poly_art.cli import main; main()"]]
)
def test_entry_point_starts_and_exits(args, tmp_path):
    result = subprocess.run(
        [sys.executable, *args, "--max-frames", "5", "--seed", "1", "-o", str(tmp_path)],
        env=_env(),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr


def test_help():
    result = subprocess.run(
        [sys.executable, "-m", "poly_art", "--help"],
        env=_env(),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0
    assert "--output-dir" in result.stdout
