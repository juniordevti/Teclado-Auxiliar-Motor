"""All drawing code. The renderer is stateless with respect to the simulation: it receives
a :class:`FrameState` snapshot every frame and only caches fonts and layout."""

from __future__ import annotations

from collections.abc import Set as AbstractSet
from dataclasses import dataclass

import pygame

from rhythmscope.config import KEYBOARD_LAYOUT, Settings, SpeedTier

KEY_SIZE = 70
KEY_MARGIN = 10
GLOW_PAD = 10


@dataclass(frozen=True, slots=True)
class FrameState:
    energy: float
    kps: float
    wpm: float
    peak_kps: float
    total_keys: int
    tier: SpeedTier
    pressed: AbstractSet[str]
    current_line: str
    cursor_visible: bool
    fps: float


@dataclass(frozen=True, slots=True)
class Layout:
    """Screen geometry derived from the window size, so the UI adapts to resizes."""

    width: int
    height: int
    wave_center: tuple[int, int]
    wave_max_radius: int
    input_rect: pygame.Rect
    score_rect: pygame.Rect
    key_rects: dict[str, pygame.Rect]

    @classmethod
    def compute(cls, width: int, height: int) -> Layout:
        margin_x = max(40, int(width * 0.13))
        input_rect = pygame.Rect(margin_x, int(height * 0.376), width - 2 * margin_x, 90)
        wave_center = (width // 2, int(height * 0.26))
        keyboard_top = int(height * 0.59)

        key_rects: dict[str, pygame.Rect] = {}
        step = KEY_SIZE + KEY_MARGIN
        for row_index, row in enumerate(KEYBOARD_LAYOUT):
            start_x = (width - len(row) * step) // 2
            y = keyboard_top + row_index * step
            for col_index, key in enumerate(row):
                key_rects[key] = pygame.Rect(start_x + col_index * step, y, KEY_SIZE, KEY_SIZE)

        return cls(
            width=width,
            height=height,
            wave_center=wave_center,
            wave_max_radius=max(80, input_rect.top - 30),
            input_rect=input_rect,
            score_rect=pygame.Rect(width - 380, 30, 340, 205),
            key_rects=key_rects,
        )


class Renderer:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._theme = settings.theme
        # Fonts are created once: SysFont is expensive and was previously called every frame.
        self._font = pygame.font.SysFont("Arial", 24)
        self._key_font = pygame.font.SysFont("Arial", 20, bold=True)
        self._input_font = pygame.font.SysFont("Consolas", 34, bold=True)
        self._signature_font = pygame.font.SysFont("Consolas", 22, bold=True)
        self._level_font = pygame.font.SysFont("Arial", 34, bold=True)
        self._key_labels = {
            key: self._key_font.render(key, True, self._theme.text_primary)
            for row in KEYBOARD_LAYOUT
            for key in row
        }
        self._key_glow = self._make_glow(
            (KEY_SIZE + 2 * GLOW_PAD, KEY_SIZE + 2 * GLOW_PAD), (*self._theme.accent, 80), 18
        )
        self._layout: Layout | None = None
        self._input_glow: pygame.Surface | None = None
        self._score_glows: dict[tuple[int, int, int], pygame.Surface] = {}

    @staticmethod
    def _make_glow(
        size: tuple[int, int], rgba: tuple[int, int, int, int], radius: int = 0
    ) -> pygame.Surface:
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surface, rgba, surface.get_rect(), border_radius=radius)
        return surface

    def _ensure_layout(self, size: tuple[int, int]) -> Layout:
        if self._layout is None or (self._layout.width, self._layout.height) != size:
            self._layout = Layout.compute(*size)
            rect = self._layout.input_rect
            self._input_glow = self._make_glow(
                (rect.width + 40, rect.height + 40), (*self._theme.accent, 50)
            )
        return self._layout

    # ------------------------------------------------------------------ frame

    def draw_background(self, screen: pygame.Surface, energy: float) -> None:
        r, g, b = self._theme.background
        screen.fill((r, g, min(255, b + int(min(100, energy * 2)))))

    def draw_foreground(self, screen: pygame.Surface, state: FrameState) -> None:
        layout = self._ensure_layout(screen.get_size())
        self._draw_waves(screen, layout, state.energy)
        self._draw_input(screen, layout, state)
        self._draw_hud(screen, state)
        self._draw_keyboard(screen, layout, state.pressed)
        self._draw_scoreboard(screen, layout, state)

    # -------------------------------------------------------------- sections

    def _draw_waves(self, screen: pygame.Surface, layout: Layout, energy: float) -> None:
        radius = min(layout.wave_max_radius, int(60 + energy * 5))
        pygame.draw.circle(screen, self._theme.wave_inner, layout.wave_center, radius, 3)
        pygame.draw.circle(screen, self._theme.wave_outer, layout.wave_center, radius + 30, 2)

    def _draw_input(self, screen: pygame.Surface, layout: Layout, state: FrameState) -> None:
        rect = layout.input_rect
        theme = self._theme
        assert self._input_glow is not None
        screen.blit(self._input_glow, (rect.x - 20, rect.y - 20))
        pygame.draw.rect(screen, (0, 0, 0), rect)
        pygame.draw.rect(screen, theme.accent, rect, 3)

        text = self._fit_tail(state.current_line, rect.width - 60)
        surface = self._input_font.render(text, True, theme.accent_text)
        screen.blit(surface, (rect.x + 20, rect.y + 25))

        if state.cursor_visible:
            cursor_x = rect.x + 25 + surface.get_width()
            pygame.draw.rect(screen, theme.accent_text, (cursor_x, rect.y + 20, 4, 45))

    def _fit_tail(self, text: str, max_width: int) -> str:
        """Return the longest suffix of ``text`` that fits in ``max_width`` pixels."""
        text = text[-200:]
        while text and self._input_font.size(text)[0] > max_width:
            text = text[1:]
        return text

    def _draw_hud(self, screen: pygame.Surface, state: FrameState) -> None:
        theme = self._theme
        screen.blit(
            self._signature_font.render(self._settings.signature, True, theme.accent_text),
            (40, 30),
        )
        screen.blit(
            self._font.render(f"Energia: {state.energy:.0f}", True, theme.text_muted), (40, 70)
        )
        screen.blit(
            self._font.render("Digite no teclado físico  •  ESC para sair", True, theme.text_hint),
            (40, 110),
        )
        if self._settings.show_fps:
            screen.blit(
                self._font.render(f"FPS: {state.fps:.0f}", True, theme.text_hint), (40, 150)
            )

    def _draw_keyboard(
        self, screen: pygame.Surface, layout: Layout, pressed: AbstractSet[str]
    ) -> None:
        theme = self._theme
        for key, rect in layout.key_rects.items():
            active = key in pressed
            if active:
                screen.blit(self._key_glow, (rect.x - GLOW_PAD, rect.y - GLOW_PAD))
            pygame.draw.rect(
                screen, theme.accent if active else theme.key_idle, rect, border_radius=12
            )
            pygame.draw.rect(screen, theme.key_border, rect, 2, border_radius=12)
            label = self._key_labels[key]
            screen.blit(label, label.get_rect(center=rect.center))

    def _draw_scoreboard(self, screen: pygame.Surface, layout: Layout, state: FrameState) -> None:
        rect = layout.score_rect
        theme = self._theme
        color = state.tier.color

        glow = self._score_glows.get(color)
        if glow is None or glow.get_size() != (rect.width + 30, rect.height + 30):
            glow = self._make_glow((rect.width + 30, rect.height + 30), (*color, 50))
            self._score_glows[color] = glow
        pygame.draw.rect(screen, theme.panel, rect)
        screen.blit(glow, (rect.x - 15, rect.y - 15))
        pygame.draw.rect(screen, color, rect, 3)

        x = rect.x + 20
        screen.blit(self._font.render("Typing Speed", True, theme.text_primary), (x, rect.y + 15))
        screen.blit(self._level_font.render(state.tier.label, True, color), (x, rect.y + 55))
        lines = (
            f"Teclas/s: {state.kps:.1f}   WPM: {state.wpm:.0f}",
            f"Pico: {state.peak_kps:.1f}/s",
            f"Total: {state.total_keys}",
        )
        for i, line in enumerate(lines):
            screen.blit(self._font.render(line, True, theme.text_muted), (x, rect.y + 105 + i * 27))
