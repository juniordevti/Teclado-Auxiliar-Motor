import math

import pytest

from rhythmscope.config import SPEED_TIERS
from rhythmscope.metrics import TypingMetrics, classify_speed


@pytest.mark.parametrize(
    ("kps", "label"),
    [
        (0, "LENTO"),
        (2.5, "LENTO"),
        (2.6, "NORMAL"),
        (7.5, "NORMAL"),
        (15, "RÁPIDO"),
        (25, "INSANO"),
        (25.1, "GODLIKE"),
        (math.inf, "GODLIKE"),
    ],
)
def test_classify_speed_boundaries(kps: float, label: str) -> None:
    assert classify_speed(kps).label == label


def test_tiers_are_sorted() -> None:
    bounds = [t.max_kps for t in SPEED_TIERS]
    assert bounds == sorted(bounds)


def test_keys_per_second_over_window() -> None:
    m = TypingMetrics(window_s=2.0, clock=lambda: 0.0)
    for t in (0.0, 0.5, 1.0, 1.5):
        m.record(now=t)
    assert m.keys_in_window(now=1.5) == 4
    assert m.keys_per_second(now=1.5) == pytest.approx(2.0)
    assert m.wpm(now=1.5) == pytest.approx(24.0)


def test_metrics_decay_without_new_keys() -> None:
    m = TypingMetrics(window_s=2.0)
    m.record(now=10.0)
    m.record(now=10.1)
    assert m.keys_in_window(now=11.0) == 2
    assert m.keys_in_window(now=12.5) == 0
    assert m.tier(now=12.5).label == "LENTO"


def test_peak_and_total_persist() -> None:
    m = TypingMetrics(window_s=1.0)
    for i in range(10):
        m.record(now=i * 0.05)
    assert m.peak_kps == pytest.approx(10.0)
    assert m.keys_per_second(now=100) == 0
    assert m.peak_kps == pytest.approx(10.0)
    assert m.total_keys == 10
    m.reset()
    assert (m.total_keys, m.peak_kps) == (0, 0.0)


def test_uses_injected_clock() -> None:
    now = [5.0]
    m = TypingMetrics(window_s=1.0, clock=lambda: now[0])
    m.record()
    now[0] = 6.5
    assert m.keys_in_window() == 0


def test_invalid_window() -> None:
    with pytest.raises(ValueError):
        TypingMetrics(window_s=0)
