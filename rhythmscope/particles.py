"""Frame-rate independent particle system."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from rhythmscope.config import Color

# Tuned against the original 60 FPS per-frame values so the look is unchanged.
_REFERENCE_FPS = 60
LIFE_MAX = 255.0
LIFE_DECAY_PER_S = 4 * _REFERENCE_FPS
SHRINK_PER_REFERENCE_FRAME = 0.985
MIN_SIZE = 0.5


@dataclass(slots=True)
class Particle:
    x: float
    y: float
    vx: float  # px/s
    vy: float  # px/s
    color: Color
    size: float
    life: float = LIFE_MAX

    @property
    def alive(self) -> bool:
        return self.life > 0 and self.size > MIN_SIZE


class ParticleSystem:
    """Owns, updates and draws particles, capped at ``max_particles`` (oldest dropped first)."""

    def __init__(
        self,
        bounds: tuple[int, int],
        max_particles: int = 1500,
        rng: random.Random | None = None,
    ) -> None:
        self._bounds = bounds
        self._max = max_particles
        self._rng = rng or random.Random()
        self._particles: list[Particle] = []
        self._layer: pygame.Surface | None = None

    def __len__(self) -> int:
        return len(self._particles)

    def resize(self, bounds: tuple[int, int]) -> None:
        self._bounds = bounds
        self._layer = None

    def emit(self, amount: int, intensity: float) -> None:
        rng = self._rng
        width, height = self._bounds
        red = min(255, int(intensity * 8))
        for _ in range(amount):
            angle = rng.uniform(0, math.tau)
            speed = rng.uniform(1, 6 + intensity / 10) * _REFERENCE_FPS
            self._particles.append(
                Particle(
                    x=rng.uniform(0, width),
                    y=rng.uniform(0, height),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed,
                    color=(red, rng.randint(120, 255), 255),
                    size=float(rng.randint(3, 10)),
                )
            )
        overflow = len(self._particles) - self._max
        if overflow > 0:
            del self._particles[:overflow]

    def update(self, dt: float) -> None:
        shrink = SHRINK_PER_REFERENCE_FRAME ** (dt * _REFERENCE_FPS)
        decay = LIFE_DECAY_PER_S * dt
        for p in self._particles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= decay
            p.size *= shrink
        self._particles = [p for p in self._particles if p.alive]

    def draw(self, target: pygame.Surface) -> None:
        if not self._particles:
            return
        # One shared alpha layer instead of allocating a Surface per particle per frame.
        if self._layer is None or self._layer.get_size() != target.get_size():
            self._layer = pygame.Surface(target.get_size(), pygame.SRCALPHA)
        layer = self._layer
        layer.fill((0, 0, 0, 0))
        for p in self._particles:
            pygame.draw.circle(
                layer,
                (*p.color, int(p.life)),
                (int(p.x), int(p.y)),
                max(1, int(p.size)),
            )
        target.blit(layer, (0, 0))
