"""Static configuration: runtime settings, colour theme, keyboard layout and speed tiers."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Literal

Color = tuple[int, int, int]
CaptureMode = Literal["global", "window"]


@dataclass(frozen=True, slots=True)
class SpeedTier:
    """A typing-speed classification. ``max_kps`` is the inclusive upper bound in keys/second."""

    label: str
    max_kps: float
    color: Color


SPEED_TIERS: tuple[SpeedTier, ...] = (
    SpeedTier("LENTO", 2.5, (100, 255, 100)),
    SpeedTier("NORMAL", 7.5, (255, 255, 100)),
    SpeedTier("RÁPIDO", 15.0, (255, 170, 0)),
    SpeedTier("INSANO", 25.0, (255, 80, 80)),
    SpeedTier("GODLIKE", math.inf, (255, 0, 255)),
)

KEYBOARD_LAYOUT: tuple[tuple[str, ...], ...] = (
    ("Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"),
    ("A", "S", "D", "F", "G", "H", "J", "K", "L"),
    ("Z", "X", "C", "V", "B", "N", "M"),
)


@dataclass(frozen=True, slots=True)
class Theme:
    background: Color = (5, 5, 20)
    accent: Color = (0, 200, 255)
    accent_text: Color = (0, 220, 255)
    wave_inner: Color = (50, 150, 255)
    wave_outer: Color = (180, 50, 255)
    key_idle: Color = (40, 40, 60)
    key_border: Color = (120, 120, 160)
    text_primary: Color = (255, 255, 255)
    text_muted: Color = (180, 220, 255)
    text_hint: Color = (120, 180, 255)
    panel: Color = (10, 10, 20)


MIN_WIDTH, MIN_HEIGHT = 800, 600


@dataclass(frozen=True, slots=True)
class Settings:
    """Everything that can be tuned without touching code."""

    width: int = 1400
    height: int = 850
    fps: int = 60
    fullscreen: bool = False
    capture: CaptureMode = "global"
    show_fps: bool = False
    window_title: str = "RhythmScope Keyboard Visualizer"
    signature: str = "ŇỮĆŁΞΔŘΔ¡̳Ň - Junior TI"
    metrics_window_s: float = 2.0
    max_particles: int = 1500
    max_text_length: int = 2000
    theme: Theme = field(default_factory=Theme)

    def __post_init__(self) -> None:
        if self.width < MIN_WIDTH or self.height < MIN_HEIGHT:
            raise ValueError(f"Resolução mínima é {MIN_WIDTH}x{MIN_HEIGHT}")
        if self.fps <= 0:
            raise ValueError("fps deve ser maior que zero")
        if self.metrics_window_s <= 0:
            raise ValueError("metrics_window_s deve ser maior que zero")
        if self.max_particles < 0 or self.max_text_length <= 0:
            raise ValueError("Limites de partículas/texto inválidos")
        if self.capture not in ("global", "window"):
            raise ValueError(f"Modo de captura inválido: {self.capture!r}")
