import random

from rhythmscope.app import App
from rhythmscope.config import Settings
from rhythmscope.input_sources import KeyAction, KeyEvent, KeySource, SpecialKey


class FakeSource(KeySource):
    def drain(self) -> list[KeyEvent]:
        return []


def make_app() -> App:
    return App(Settings(), source=FakeSource(), rng=random.Random(0))


def test_press_and_release_tracks_highlight_and_text() -> None:
    app = make_app()
    app.apply_key_event(KeyEvent(KeyAction.PRESS, label="A", char="a"))
    assert app.pressed == {"A"}
    assert app.buffer.text == "a"
    assert app.metrics.total_keys == 1
    app.apply_key_event(KeyEvent(KeyAction.RELEASE, label="A"))
    assert app.pressed == set()


def test_special_keys() -> None:
    app = make_app()
    for ch in "ab":
        app.apply_key_event(KeyEvent(KeyAction.PRESS, label=ch.upper(), char=ch))
    app.apply_key_event(KeyEvent(KeyAction.PRESS, special=SpecialKey.SPACE))
    app.apply_key_event(KeyEvent(KeyAction.PRESS, special=SpecialKey.BACKSPACE))
    app.apply_key_event(KeyEvent(KeyAction.PRESS, special=SpecialKey.ENTER))
    assert app.buffer.text == "ab\n"
    assert app.metrics.total_keys == 3  # backspace/enter don't count as typing


def test_energy_eases_towards_target_and_decays() -> None:
    app = make_app()
    for _ in range(10):
        app.apply_key_event(KeyEvent(KeyAction.PRESS, label="A", char="a"))
    app.update(1.0)
    assert app.energy == 10
    app.metrics.reset()
    app.update(1.0)
    assert app.energy == 0
