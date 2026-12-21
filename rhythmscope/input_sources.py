"""Keyboard input sources.

Both sources translate raw events into :class:`KeyEvent` objects that the main loop
consumes via :meth:`KeySource.drain`. The global source runs pynput on its own thread,
so events cross threads through a thread-safe queue and the render loop never touches
state owned by another thread.

Privacy: key contents are never logged or persisted.
"""

from __future__ import annotations

import logging
import queue
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, ClassVar

import pygame

logger = logging.getLogger(__name__)


class KeyAction(Enum):
    PRESS = auto()
    RELEASE = auto()


class SpecialKey(Enum):
    BACKSPACE = auto()
    SPACE = auto()
    ENTER = auto()


@dataclass(frozen=True, slots=True)
class KeyEvent:
    action: KeyAction
    label: str | None = None  # upper-case key label used to highlight the virtual keyboard
    char: str | None = None  # printable text produced by the key (press only)
    special: SpecialKey | None = None


class KeySource(ABC):
    """Common interface for keyboard input providers."""

    def start(self) -> None:  # noqa: B027 - optional hook
        """Begin capturing input."""

    def stop(self) -> None:  # noqa: B027 - optional hook
        """Release any resources."""

    def feed(self, event: pygame.event.Event) -> None:  # noqa: B027 - optional hook
        """Receive a pygame event from the main loop (ignored by sources that don't need it)."""

    @abstractmethod
    def drain(self) -> list[KeyEvent]:
        """Return and clear all events received since the last call."""


class _QueuedSource(KeySource):
    def __init__(self) -> None:
        self._queue: queue.SimpleQueue[KeyEvent] = queue.SimpleQueue()

    def _put(self, event: KeyEvent | None) -> None:
        if event is not None:
            self._queue.put(event)

    def drain(self) -> list[KeyEvent]:
        events: list[KeyEvent] = []
        while True:
            try:
                events.append(self._queue.get_nowait())
            except queue.Empty:
                return events


class GlobalKeySource(_QueuedSource):
    """System-wide capture via pynput: works even when the window isn't focused."""

    def __init__(self) -> None:
        super().__init__()
        self._listener: Any = None
        self._specials: dict[Any, SpecialKey] = {}

    def start(self) -> None:
        # Imported lazily: pynput needs a display/OS hook at import time on some platforms.
        from pynput import keyboard

        self._specials = {
            keyboard.Key.backspace: SpecialKey.BACKSPACE,
            keyboard.Key.space: SpecialKey.SPACE,
            keyboard.Key.enter: SpecialKey.ENTER,
        }
        self._listener = keyboard.Listener(
            on_press=lambda key: self._safe_put(key, KeyAction.PRESS),
            on_release=lambda key: self._safe_put(key, KeyAction.RELEASE),
        )
        self._listener.daemon = True
        self._listener.start()
        logger.info("Captura global de teclado iniciada")

    def stop(self) -> None:
        if self._listener is not None:
            self._listener.stop()
            self._listener = None
            logger.info("Captura global de teclado encerrada")

    def _safe_put(self, key: Any, action: KeyAction) -> None:
        # An exception escaping a pynput callback silently kills the listener thread.
        try:
            self._put(self.translate(key, action))
        except Exception:
            logger.exception("Falha ao processar evento de teclado")

    def translate(self, key: Any, action: KeyAction) -> KeyEvent | None:
        char = getattr(key, "char", None)
        if char:
            return KeyEvent(
                action,
                label=char.upper(),
                char=char if action is KeyAction.PRESS and char.isprintable() else None,
            )
        special = self._specials.get(key)
        if special is not None:
            return KeyEvent(action, special=special)
        return None


class WindowKeySource(_QueuedSource):
    """Captures only while the visualizer window has focus (no global hook)."""

    _SPECIALS: ClassVar[dict[int, SpecialKey]] = {
        pygame.K_BACKSPACE: SpecialKey.BACKSPACE,
        pygame.K_SPACE: SpecialKey.SPACE,
        pygame.K_RETURN: SpecialKey.ENTER,
        pygame.K_KP_ENTER: SpecialKey.ENTER,
    }

    def feed(self, event: pygame.event.Event) -> None:
        if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return
        action = KeyAction.PRESS if event.type == pygame.KEYDOWN else KeyAction.RELEASE
        special = self._SPECIALS.get(event.key)
        if special is not None:
            self._put(KeyEvent(action, special=special))
            return
        name = pygame.key.name(event.key)
        label = name.upper() if len(name) == 1 else None
        char = None
        if action is KeyAction.PRESS:
            unicode = getattr(event, "unicode", "")
            char = unicode if unicode and unicode.isprintable() else None
        if label or char:
            self._put(KeyEvent(action, label=label, char=char))


def create_source(mode: str) -> KeySource:
    if mode == "global":
        return GlobalKeySource()
    if mode == "window":
        return WindowKeySource()
    raise ValueError(f"Modo de captura desconhecido: {mode!r}")
