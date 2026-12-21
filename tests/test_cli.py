import pytest

from rhythmscope.cli import parse_settings


def test_defaults() -> None:
    settings, level = parse_settings([])
    assert (settings.width, settings.height, settings.capture) == (1400, 850, "global")
    assert level == "INFO"


def test_custom_args() -> None:
    settings, _ = parse_settings(
        ["--width", "1024", "--height", "768", "--capture", "window", "--show-fps"]
    )
    assert (settings.width, settings.capture, settings.show_fps) == (1024, "window", True)


def test_rejects_invalid_resolution() -> None:
    with pytest.raises(SystemExit):
        parse_settings(["--width", "100"])
