"""Filtro Git do parâmetro CaminhoGold do modelo Power BI (expressions.tmdl).

clean (ao commitar): troca o caminho local pelo genérico; o índice nunca guarda o caminho do autor.
smudge (no checkout): troca o genérico pelo caminho de `git config cfa.caminhogold`, se houver.
Configuração em powerbi/README.md.
"""

from __future__ import annotations

import re
import subprocess
import sys

GENERICO = r"C:\caminho\para\cruzeiro-2026-football-analytics\data\gold"
_PADRAO = re.compile(r'^(expression CaminhoGold = ")[^"]*(")', re.MULTILINE)


def trocar(texto: str, caminho: str) -> str:
    """Troca o valor do parâmetro CaminhoGold por `caminho`, sem alterar o resto do texto."""
    return _PADRAO.sub(lambda m: m[1] + caminho + m[2], texto)


def _caminho_local() -> str:
    out = subprocess.run(
        ["git", "config", "--get", "cfa.caminhogold"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or GENERICO


def main(argv: list[str]) -> None:
    modo = argv[1] if len(argv) > 1 else ""
    if modo not in ("clean", "smudge"):
        raise SystemExit("uso: python -m cruzeiro_analytics.utils.caminho_gold clean|smudge")
    texto = sys.stdin.buffer.read().decode("utf-8")
    caminho = GENERICO if modo == "clean" else _caminho_local()
    sys.stdout.buffer.write(trocar(texto, caminho).encode("utf-8"))


if __name__ == "__main__":
    main(sys.argv)
