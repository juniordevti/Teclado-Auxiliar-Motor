"""Typing-speed metrics over a sliding time window. Pure logic, no pygame dependency."""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable, Sequence

from rhythmscope.config import SPEED_TIERS, SpeedTier

CHARS_PER_WORD = 5  # standard WPM convention


def classify_speed(kps: float, tiers: Sequence[SpeedTier] = SPEED_TIERS) -> SpeedTier:
    """Return the first tier whose upper bound contains ``kps``."""
    for tier in tiers:
        if kps <= tier.max_kps:
            return tier
    return tiers[-1]


class TypingMetrics:
    """Tracks keystrokes and derives keys/second, WPM, peak and total.

    ``clock`` is injectable so the class can be tested deterministically.
    """

    def __init__(
        self,
        window_s: float = 2.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if window_s <= 0:
            raise ValueError("window_s deve ser maior que zero")
        self._window_s = window_s
        self._clock = clock
        self._stamps: deque[float] = deque()
        self.total_keys = 0
        self.peak_kps = 0.0

    def _now(self, now: float | None) -> float:
        return self._clock() if now is None else now

    def _prune(self, now: float) -> None:
        cutoff = now - self._window_s
        while self._stamps and self._stamps[0] <= cutoff:
            self._stamps.popleft()

    def record(self, now: float | None = None) -> None:
        now = self._now(now)
        self._stamps.append(now)
        self.total_keys += 1
        self._prune(now)
        self.peak_kps = max(self.peak_kps, len(self._stamps) / self._window_s)

    def keys_in_window(self, now: float | None = None) -> int:
        self._prune(self._now(now))
        return len(self._stamps)

    def keys_per_second(self, now: float | None = None) -> float:
        return self.keys_in_window(now) / self._window_s

    def wpm(self, now: float | None = None) -> float:
        return self.keys_per_second(now) * 60 / CHARS_PER_WORD

    def tier(self, now: float | None = None) -> SpeedTier:
        return classify_speed(self.keys_per_second(now))

    def reset(self) -> None:
        self._stamps.clear()
        self.total_keys = 0
        self.peak_kps = 0.0
