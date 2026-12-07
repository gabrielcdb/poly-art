from poly_art.storage import next_take_path


def test_first_take_is_zero(tmp_path):
    assert next_take_path(tmp_path) == tmp_path / "take0.jpeg"


def test_skips_existing_takes(tmp_path):
    (tmp_path / "take0.png").touch()
    (tmp_path / "take1.png").touch()
    assert next_take_path(tmp_path, ".png") == tmp_path / "take2.png"


def test_other_extensions_do_not_collide(tmp_path):
    (tmp_path / "take0.png").touch()
    assert next_take_path(tmp_path, "jpeg") == tmp_path / "take0.jpeg"
