import pygame

from rhythmscope.input_sources import KeyAction, SpecialKey, WindowKeySource


def test_window_source_translates_pygame_events() -> None:
    src = WindowKeySource()
    src.feed(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="a"))
    src.feed(pygame.event.Event(pygame.KEYUP, key=pygame.K_a))
    src.feed(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE, unicode="\b"))
    src.feed(pygame.event.Event(pygame.MOUSEMOTION))
    events = src.drain()
    assert [(e.action, e.label, e.char, e.special) for e in events] == [
        (KeyAction.PRESS, "A", "a", None),
        (KeyAction.RELEASE, "A", None, None),
        (KeyAction.PRESS, None, None, SpecialKey.BACKSPACE),
    ]
    assert src.drain() == []
