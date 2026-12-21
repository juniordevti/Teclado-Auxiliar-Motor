import pytest

from rhythmscope.text_buffer import TextBuffer


def test_insert_and_backspace() -> None:
    buf = TextBuffer()
    buf.insert("abc")
    buf.backspace()
    assert buf.text == "ab"


def test_backspace_on_empty_is_noop() -> None:
    buf = TextBuffer()
    buf.backspace()
    assert buf.text == ""


def test_current_line_after_newline() -> None:
    buf = TextBuffer()
    buf.insert("hello")
    buf.newline()
    buf.insert("world")
    assert buf.current_line == "world"
    buf.newline()
    assert buf.current_line == ""


def test_bounded_length_keeps_most_recent() -> None:
    buf = TextBuffer(max_length=5)
    buf.insert("abcdefgh")
    assert buf.text == "defgh"
    assert len(buf) == 5


def test_invalid_max_length() -> None:
    with pytest.raises(ValueError):
        TextBuffer(max_length=0)
