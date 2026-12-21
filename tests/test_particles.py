import random

import pygame

from rhythmscope.particles import ParticleSystem


def make_system(max_particles: int = 100) -> ParticleSystem:
    return ParticleSystem((800, 600), max_particles, random.Random(42))


def test_emit_respects_cap() -> None:
    ps = make_system(max_particles=50)
    ps.emit(80, intensity=10)
    assert len(ps) == 50


def test_particles_expire_over_time() -> None:
    ps = make_system()
    ps.emit(20, intensity=5)
    ps.update(0.5)
    assert len(ps) > 0
    ps.update(2.0)  # life decays 240/s from 255
    assert len(ps) == 0


def test_update_is_frame_rate_independent() -> None:
    a, b = make_system(), make_system()
    a.emit(10, 5)
    b.emit(10, 5)
    for _ in range(60):
        a.update(1 / 60)
    for _ in range(30):
        b.update(1 / 30)
    assert len(a) == len(b)


def test_draw_on_surface() -> None:
    ps = make_system()
    ps.emit(10, intensity=50)
    surface = pygame.Surface((800, 600))
    ps.draw(surface)  # must not raise, even with intensity-driven colours
