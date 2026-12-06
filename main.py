"""Ponto de entrada do projeto Cruzeiro 2026 — Football Analytics.

Uso:
    python main.py check-env      # diagnóstico do ambiente local

Os comandos de pipeline (ingest, transform, build-gold) serão adicionados a partir do Gate 04.
"""

from __future__ import annotations

import argparse
import sys

from cruzeiro_analytics.config import get_settings
from cruzeiro_analytics.utils.environment import run_checks
from cruzeiro_analytics.utils.logging import configure_logging


def cmd_check_env() -> int:
    settings = get_settings()
    checks = run_checks(settings)
    width = max(len(c.name) for c in checks)
    for c in checks:
        print(f"[{'OK ' if c.ok else 'FALHA'}] {c.name:<{width}}  {c.detail}")
    failed = [c for c in checks if not c.ok]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} verificações aprovadas.")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cruzeiro-analytics", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-env", help="Verifica ferramentas, bibliotecas e diretórios.")
    args = parser.parse_args(argv)

    configure_logging(get_settings().log_level)
    if args.command == "check-env":
        return cmd_check_env()
    parser.error(f"Comando desconhecido: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
