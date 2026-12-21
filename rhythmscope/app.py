"""Application lifecycle and main loop: input -> update -> render."""

from __future__ import annotations

import logging
import random
import time

import pygame

from rhythmscope.config import Settings
from rhythmscope.input_sources import KeyAction, KeyEvent, KeySource, SpecialKey, create_source
from rhythmscope.metrics import TypingMetrics
from rhythmscope.particles import ParticleSystem
from rhythmscope.renderer import FrameState, Renderer
from rhythmscope.text_buffer import TextBuffer

logger = logging.getLogger(__name__)

ENERGY_SMOOTHING = 8.0  # per second; higher = snappier response
MAX_FRAME_DT = 0.1  # clamp to avoid huge jumps after window drags / stalls


class App:
    def __init__(
        self,
        settings: Settings,
        source: KeySource | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.settings = settings
        self._source = source or create_source(settings.capture)
        self._rng = rng or random.Random()
        self.metrics = TypingMetrics(window_s=settings.metrics_window_s)
        self.buffer = TextBuffer(max_length=settings.max_text_length)
        self.pressed: set[str] = set()
        self.energy = 0.0
        self._particles: ParticleSystem | None = None
        self._running = False

    # ------------------------------------------------------------ lifecycle

    def run(self) -> int:
        pygame.init()
        try:
            screen = self._create_window()
            self._particles = ParticleSystem(
                screen.get_size(), self.settings.max_particles, self._rng
            )
            renderer = Renderer(self.settings)
            self._source.start()
            self._loop(screen, renderer)
        finally:
            self._source.stop()
            pygame.quit()
        return 0

    def _create_window(self) -> pygame.Surface:
        flags = pygame.FULLSCREEN if self.settings.fullscreen else pygame.RESIZABLE
        size = (0, 0) if self.settings.fullscreen else (self.settings.width, self.settings.height)
        screen = pygame.display.set_mode(size, flags)
        pygame.display.set_caption(self.settings.window_title)
        logger.info("Janela criada: %sx%s", *screen.get_size())
        return screen

    def _loop(self, screen: pygame.Surface, renderer: Renderer) -> None:
        assert self._particles is not None
        clock = pygame.time.Clock()
        self._running = True
        while self._running:
            dt = min(clock.tick(self.settings.fps) / 1000, MAX_FRAME_DT)
            self._handle_pygame_events()
            # The display surface is replaced when a resizable window changes size.
            screen = pygame.display.get_surface() or screen
            for event in self._source.drain():
                self.apply_key_event(event)
            self.update(dt)

            renderer.draw_background(screen, self.energy)
            self._particles.draw(screen)
            renderer.draw_foreground(screen, self._snapshot(clock.get_fps()))
            pygame.display.flip()

    def _handle_pygame_events(self) -> None:
        assert self._particles is not None
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                self._running = False
            elif event.type == pygame.WINDOWSIZECHANGED:
                self._particles.resize((event.x, event.y))
            elif event.type == pygame.WINDOWFOCUSLOST and self.settings.capture == "window":
                self.pressed.clear()  # releases won't arrive while unfocused
            self._source.feed(event)

    # -------------------------------------------------------- simulation

    def apply_key_event(self, event: KeyEvent) -> None:
        if event.action is KeyAction.RELEASE:
            if event.label:
                self.pressed.discard(event.label)
            return

        if event.label:
            self.pressed.add(event.label)

        if event.char:
            self.buffer.insert(event.char)
            self._register_keystroke()
        elif event.special is SpecialKey.SPACE:
            self.buffer.insert(" ")
            self._register_keystroke()
        elif event.special is SpecialKey.BACKSPACE:
            self.buffer.backspace()
        elif event.special is SpecialKey.ENTER:
            self.buffer.newline()

    def _register_keystroke(self) -> None:
        self.metrics.record()
        if self._particles is not None:
            self._particles.emit(self._rng.randint(8, 20), self.metrics.keys_in_window())

    def update(self, dt: float) -> None:
        # Energy eases towards the live key count so it also decays when typing stops.
        target = float(self.metrics.keys_in_window())
        self.energy += (target - self.energy) * min(1.0, dt * ENERGY_SMOOTHING)
        if self._particles is not None:
            self._particles.update(dt)

    def _snapshot(self, fps: float) -> FrameState:
        now = time.monotonic()
        kps = self.metrics.keys_per_second(now)
        return FrameState(
            energy=self.energy,
            kps=kps,
            wpm=self.metrics.wpm(now),
            peak_kps=self.metrics.peak_kps,
            total_keys=self.metrics.total_keys,
            tier=self.metrics.tier(now),
            pressed=frozenset(self.pressed),
            current_line=self.buffer.current_line,
            cursor_visible=int(now * 2) % 2 == 0,
            fps=fps,
        )
