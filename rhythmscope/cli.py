"""Command-line entry point."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence

from rhythmscope import __version__
from rhythmscope.config import Settings

logger = logging.getLogger("rhythmscope")


def build_parser() -> argparse.ArgumentParser:
    defaults = Settings()
    parser = argparse.ArgumentParser(
        prog="rhythmscope",
        description="Visualizador de teclado em tempo real com efeitos neon.",
    )
    parser.add_argument("--width", type=int, default=defaults.width, help="largura da janela")
    parser.add_argument("--height", type=int, default=defaults.height, help="altura da janela")
    parser.add_argument("--fps", type=int, default=defaults.fps, help="limite de quadros/s")
    parser.add_argument("--fullscreen", action="store_true", help="abrir em tela cheia")
    parser.add_argument(
        "--capture",
        choices=("global", "window"),
        default=defaults.capture,
        help="global: captura em todo o sistema (padrão); window: só com a janela em foco",
    )
    parser.add_argument("--show-fps", action="store_true", help="exibir contador de FPS")
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        help="nível de log",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def parse_settings(argv: Sequence[str] | None = None) -> tuple[Settings, str]:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        settings = Settings(
            width=args.width,
            height=args.height,
            fps=args.fps,
            fullscreen=args.fullscreen,
            capture=args.capture,
            show_fps=args.show_fps,
        )
    except ValueError as exc:
        parser.error(str(exc))
    return settings, args.log_level


def main(argv: Sequence[str] | None = None) -> int:
    settings, log_level = parse_settings(argv)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    )
    # Imported here so `--help`/`--version` work without initialising pygame.
    from rhythmscope.app import App

    try:
        return App(settings).run()
    except KeyboardInterrupt:
        return 130
    except Exception:
        logger.exception("Erro fatal")
        return 1


if __name__ == "__main__":
    sys.exit(main())
