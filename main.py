"""Ponto de entrada do projeto Cruzeiro 2026 — Football Analytics.

Uso:
    python main.py check-env      # diagnóstico do ambiente local
    python main.py ingest ...     # fontes → Bronze
    python main.py silver         # Bronze → Silver (Parquet) + testes de dados
    python main.py gold           # Silver → Gold (esquema estrela) + testes de dados
    python main.py analytics      # Gold → relatório local de análises (data/analytics)
"""

from __future__ import annotations

import argparse
import sys

from cruzeiro_analytics.analytics.report import REPORT_NAME, run_analytics
from cruzeiro_analytics.config import get_settings
from cruzeiro_analytics.ingestion.sources import INGESTORS, ingest_api_football
from cruzeiro_analytics.transformation.gold import GoldCheckError, build_gold
from cruzeiro_analytics.transformation.silver import SilverCheckError, build_silver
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
    ingest = sub.add_parser("ingest", help="Extrai uma fonte para a camada Bronze.")
    ingest.add_argument("--source", required=True, choices=sorted(INGESTORS))
    ingest.add_argument("--season", required=True, type=int, nargs="+")
    ingest.add_argument(
        "--max-requests", type=int, default=20, help="Teto de requisições (só api-football)."
    )
    sub.add_parser("silver", help="Reconstrói a Silver a partir da Bronze e roda os testes.")
    sub.add_parser("gold", help="Reconstrói a Gold a partir da Silver e roda os testes.")
    sub.add_parser("analytics", help="Roda as análises sobre a Gold e grava o relatório local.")
    args = parser.parse_args(argv)

    configure_logging(get_settings().log_level)
    if args.command == "check-env":
        return cmd_check_env()
    if args.command in ("silver", "gold"):
        build = build_silver if args.command == "silver" else build_gold
        try:
            counts = build(get_settings())
        except (SilverCheckError, GoldCheckError) as exc:
            print(exc)
            return 1
        for name, rows in counts.items():
            print(f"{name:<25} {rows:>7} linha(s)")
        return 0
    if args.command == "analytics":
        results = run_analytics(get_settings())
        print(f"{len(results)} análise(s) em data/analytics/{REPORT_NAME} (interno até o Gate 05)")
        return 0
    if args.command == "ingest":
        budget = args.max_requests
        for season in args.season:
            if args.source == "api-football":
                files = ingest_api_football(get_settings(), season, max_requests=budget)
                budget -= len(files)
            else:
                files = INGESTORS[args.source](get_settings(), season)
            print(f"{args.source} {season}: {len(files)} arquivo(s) na Bronze")
            if budget <= 0:
                print("Teto de requisições atingido; rode de novo para continuar.")
                break
        return 0
    parser.error(f"Comando desconhecido: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
