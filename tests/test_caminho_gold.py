"""Filtro Git do CaminhoGold: o índice nunca guarda o caminho local (Missão 03, etapa F)."""

from __future__ import annotations

from cruzeiro_analytics.utils.caminho_gold import GENERICO, trocar

LOCAL = r"E:\fulano\proj\data\gold"
TMDL = (
    "/// Pasta da Gold.\n"
    f'expression CaminhoGold = "{LOCAL}" meta [IsParameterQuery=true]\n'
    "\tlineageTag: x\n"
)


def test_clean_replaces_local_path_with_generic() -> None:
    saida = trocar(TMDL, GENERICO)
    assert "fulano" not in saida
    assert f'CaminhoGold = "{GENERICO}" meta' in saida


def test_smudge_restores_local_path_and_keeps_rest() -> None:
    outro = r"D:\dados\gold"
    assert trocar(trocar(TMDL, GENERICO), outro) == TMDL.replace(LOCAL, outro)
