"""Testes de dados da Silver (TEST-001). Cada função devolve as falhas; lista vazia = aprovado."""

from __future__ import annotations

import polars as pl

KEYS: dict[str, list[str]] = {
    "partidas": ["partida_id"],
    "clubes": ["clube_id"],
    "clube_nome_fonte": ["temporada", "fonte", "nome_fonte"],
    "artilharia": ["temporada", "jogador_id"],
    "af_partidas": ["af_partida_id"],
    "af_eventos": ["af_partida_id", "sequencia"],
    "af_escalacoes": ["af_partida_id", "clube_af_id", "numero"],
    "af_estatisticas_clube": ["af_partida_id", "clube_af_id", "estatistica"],
    # Número da camisa: a API-Football às vezes não traz o id do jogador (id 0 → nulo).
    "af_estatisticas_jogador": ["af_partida_id", "clube_af_id", "numero"],
}

# Eventos de gol que contam no placar (pênalti perdido vem com type "Goal").
GOL = (pl.col("tipo") == "Goal") & (pl.col("detalhe") != "Missed Penalty")


def _keys(t: dict[str, pl.DataFrame]) -> list[str]:
    out = []
    for name, cols in KEYS.items():
        df = t[name]
        nulls = df.select(pl.any_horizontal(pl.col(cols).is_null()).sum()).item()
        dups = df.height - df.unique(cols).height
        if nulls or dups:
            out.append(f"{name}: chave {cols} com {nulls} nulo(s) e {dups} duplicada(s)")
    return out


def _partidas(t: dict[str, pl.DataFrame]) -> list[str]:
    p, out = t["partidas"], []
    fin = p.filter(pl.col("status") == "FINISHED")
    placar = ["gols_mandante", "gols_visitante", "gols_mandante_intervalo",
              "gols_visitante_intervalo"]  # fmt: skip
    if n := fin.filter(pl.any_horizontal(pl.col(placar).is_null())).height:
        out.append(f"partidas: {n} encerrada(s) sem placar")
    esperado = (
        pl.when(pl.col("gols_mandante") > pl.col("gols_visitante"))
        .then(pl.lit("HOME_TEAM"))
        .when(pl.col("gols_mandante") < pl.col("gols_visitante"))
        .then(pl.lit("AWAY_TEAM"))
        .otherwise(pl.lit("DRAW"))
    )
    if n := fin.filter(pl.col("vencedor") != esperado).height:
        out.append(f"partidas: {n} com vencedor incoerente com o placar")
    maior = (pl.col("gols_mandante_intervalo") > pl.col("gols_mandante")) | (
        pl.col("gols_visitante_intervalo") > pl.col("gols_visitante")
    )
    if n := p.filter(maior).height:
        out.append(f"partidas: {n} com placar do intervalo maior que o final")
    por_clube = pl.concat(
        [
            p.select("temporada", "rodada", pl.col("mandante_id").alias("clube_id")),
            p.select("temporada", "rodada", pl.col("visitante_id").alias("clube_id")),
        ]
    )
    if n := por_clube.group_by(pl.all()).len().filter(pl.col("len") > 1).height:
        out.append(f"partidas: {n} caso(s) de clube com mais de 1 jogo na mesma rodada")
    return out


def _orphans(child: pl.DataFrame, col: str, parent: pl.DataFrame, pcol: str) -> int:
    keys = child.select(pl.col(col).alias(pcol)).drop_nulls().unique()
    return keys.join(parent.select(pcol), on=pcol, how="anti").height


def _relationships(t: dict[str, pl.DataFrame]) -> list[str]:
    out = []
    rels = [
        ("partidas", "mandante_id", "clubes", "clube_id"),
        ("partidas", "visitante_id", "clubes", "clube_id"),
        ("artilharia", "clube_id", "clubes", "clube_id"),
        ("clube_nome_fonte", "clube_id", "clubes", "clube_id"),
        ("af_partidas", "partida_id", "partidas", "partida_id"),
        *[
            (d, "af_partida_id", "af_partidas", "af_partida_id")
            for d in ("af_eventos", "af_escalacoes", "af_estatisticas_clube",
                      "af_estatisticas_jogador")
        ],
    ]  # fmt: skip
    for child, col, parent, pcol in rels:
        if n := _orphans(t[child], col, t[parent], pcol):
            out.append(f"{child}.{col}: {n} valor(es) sem correspondente em {parent}.{pcol}")
    if n := t["af_partidas"].filter(pl.col("partida_id").is_null()).height:
        out.append(f"af_partidas: {n} jogo(s) sem par no football-data.org")
    return out


def _mapping(t: dict[str, pl.DataFrame]) -> list[str]:
    """Cada temporada de cada fonte: todos os clubes mapeados, um nome por clube."""
    out = []
    clubes = pl.concat(
        [
            t["partidas"].select("temporada", pl.col("mandante_id").alias("clube_id")),
            t["partidas"].select("temporada", pl.col("visitante_id").alias("clube_id")),
        ]
    ).unique()
    esperado = clubes.group_by("temporada").len("clubes")
    resumo = (
        t["clube_nome_fonte"]
        .group_by("fonte", "temporada")
        .agg(pl.col("nome_fonte").n_unique().alias("nomes"), pl.col("clube_id").n_unique())
        .join(esperado, on="temporada", how="left")
    )
    for r in resumo.iter_rows(named=True):
        if not r["nomes"] == r["clube_id"] == r["clubes"]:
            out.append(
                f"clube_nome_fonte {r['fonte']} {r['temporada']}: {r['nomes']} nome(s) para "
                f"{r['clube_id']} clube(s); esperado {r['clubes']} um para um"
            )
    return out


def _goals_match_score(t: dict[str, pl.DataFrame]) -> list[str]:
    gols = t["af_eventos"].filter(GOL).group_by("af_partida_id").len("gols_eventos")
    detalhados = t["af_eventos"].select("af_partida_id").unique()
    n = (
        t["af_partidas"]
        .join(detalhados, on="af_partida_id")
        .join(gols, on="af_partida_id", how="left")
        .filter(
            pl.col("gols_eventos").fill_null(0)
            != pl.col("gols_mandante") + pl.col("gols_visitante")
        )
        .height
    )
    return [f"af_eventos: {n} jogo(s) com gols nos eventos diferentes do placar"] if n else []


def check_silver(tables: dict[str, pl.DataFrame]) -> list[str]:
    return [
        *_keys(tables),
        *_partidas(tables),
        *_relationships(tables),
        *_mapping(tables),
        *_goals_match_score(tables),
    ]
