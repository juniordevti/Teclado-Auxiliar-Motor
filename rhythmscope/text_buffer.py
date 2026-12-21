"""Bounded text buffer for the on-screen input box."""

from __future__ import annotations


class TextBuffer:
    """Holds typed text, discarding the oldest characters once ``max_length`` is exceeded."""

    def __init__(self, max_length: int = 2000) -> None:
        if max_length <= 0:
            raise ValueError("max_length deve ser maior que zero")
        self._max_length = max_length
        self._text = ""

    @property
    def text(self) -> str:
        return self._text

    @property
    def current_line(self) -> str:
        """The text after the last line break: what the single-line input box shows."""
        return self._text.rpartition("\n")[2]

    def insert(self, chars: str) -> None:
        self._text = (self._text + chars)[-self._max_length :]

    def newline(self) -> None:
        self.insert("\n")

    def backspace(self) -> None:
        self._text = self._text[:-1]

    def clear(self) -> None:
        self._text = ""

    def __len__(self) -> int:
        return len(self._text)
