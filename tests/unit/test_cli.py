import pytest

from poly_art.cli import build_parser


def test_defaults():
    args = build_parser().parse_args([])
    assert args.size == (1920, 1080)
    assert args.format == "jpeg"
    assert args.seed is None
    assert args.max_frames is None


def test_size_parsing():
    assert build_parser().parse_args(["--size", "800x600"]).size == (800, 600)


def test_bad_size_is_rejected():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--size", "big"])
