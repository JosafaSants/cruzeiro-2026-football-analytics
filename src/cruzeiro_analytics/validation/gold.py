"""Testes de dados da Gold (TEST-001). Cada consulta conta as linhas que violam a regra."""

from __future__ import annotations

import duckdb

KEYS: dict[str, list[str]] = {
    "dim_temporada": ["temporada"],
    "dim_rodada": ["rodada_id"],
    "dim_calendario": ["data"],
    "dim_clube": ["clube_id"],
    "dim_jogador": ["jogador_af_id"],
    "fato_partidas": ["partida_id"],
    "fato_desempenho_clube": ["partida_id", "clube_id"],
    "fato_classificacao": ["rodada_id", "clube_id"],
    "fato_eventos": ["af_partida_id", "sequencia"],
    "fato_desempenho_jogador": ["af_partida_id", "clube_id", "numero"],
}

# (fato, coluna, dimensão, chave). Valores nulos são tratados à parte, em RULES.
RELATIONSHIPS = [
    *[(f, "rodada_id", "dim_rodada", "rodada_id")
      for f in ("fato_partidas", "fato_desempenho_clube", "fato_classificacao", "fato_eventos",
                "fato_desempenho_jogador")],
    *[(f, "data", "dim_calendario", "data")
      for f in ("fato_partidas", "fato_desempenho_clube", "fato_eventos",
                "fato_desempenho_jogador")],
    ("fato_partidas", "mandante_id", "dim_clube", "clube_id"),
    ("fato_partidas", "visitante_id", "dim_clube", "clube_id"),
    ("fato_desempenho_clube", "clube_id", "dim_clube", "clube_id"),
    ("fato_desempenho_clube", "adversario_id", "dim_clube", "clube_id"),
    ("fato_classificacao", "clube_id", "dim_clube", "clube_id"),
    ("fato_eventos", "clube_id", "dim_clube", "clube_id"),
    ("fato_eventos", "jogador_af_id", "dim_jogador", "jogador_af_id"),
    ("fato_desempenho_jogador", "clube_id", "dim_clube", "clube_id"),
    ("fato_desempenho_jogador", "jogador_af_id", "dim_jogador", "jogador_af_id"),
]  # fmt: skip

RULES: dict[str, str] = {
    "dim_clube: deve haver exatamente 1 Cruzeiro": """
        SELECT COUNT(*) FILTER (WHERE eh_cruzeiro) <> 1 FROM dim_clube""",
    "fato_desempenho_clube: partida encerrada sem 2 linhas": """
        SELECT COUNT(*) FROM fato_partidas AS p
        LEFT JOIN (SELECT partida_id, COUNT(*) AS n FROM fato_desempenho_clube GROUP BY 1) AS d
            USING (partida_id)
        WHERE p.status = 'FINISHED' AND COALESCE(d.n, 0) <> 2""",
    "fato_eventos/fato_desempenho_jogador: clube sem mapeamento": """
        SELECT (SELECT COUNT(*) FROM fato_eventos WHERE clube_id IS NULL)
             + (SELECT COUNT(*) FROM fato_desempenho_jogador WHERE clube_id IS NULL)""",
    "fato_classificacao: rodada sem todos os clubes da temporada": """
        WITH clubes AS (
            SELECT temporada, COUNT(DISTINCT clube_id) AS n
            FROM fato_desempenho_clube GROUP BY 1
        )
        SELECT COUNT(*) FROM (
            SELECT c.rodada_id, c.temporada, COUNT(*) AS n
            FROM fato_classificacao AS c GROUP BY 1, 2
        ) AS r JOIN clubes USING (temporada)
        WHERE r.n <> clubes.n""",
    "fato_classificacao: contas incoerentes (pontos, jogos, saldo, posição)": """
        SELECT COUNT(*) FROM fato_classificacao
        WHERE pontos <> 3 * vitorias + empates
           OR jogos <> vitorias + empates + derrotas
           OR saldo <> gols_pro - gols_contra
           OR jogos > rodada
           OR posicao NOT BETWEEN 1 AND 20""",
    "fato_classificacao: soma do saldo da rodada diferente de zero": """
        SELECT COUNT(*) FROM (
            SELECT rodada_id FROM fato_classificacao GROUP BY 1 HAVING SUM(saldo) <> 0
        )""",
    "fato_classificacao: pontos da última rodada diferentes da soma das partidas": """
        WITH ultima AS (
            SELECT temporada, clube_id, pontos FROM fato_classificacao
            QUALIFY rodada = MAX(rodada) OVER (PARTITION BY temporada)
        ),
        partidas AS (
            SELECT temporada, clube_id, SUM(pontos) AS pontos
            FROM fato_desempenho_clube GROUP BY 1, 2
        )
        SELECT COUNT(*) FROM ultima FULL JOIN partidas USING (temporada, clube_id)
        WHERE ultima.pontos IS DISTINCT FROM partidas.pontos""",
}


def _count(con: duckdb.DuckDBPyConnection, sql: str) -> int:
    row = con.execute(sql).fetchone()
    return int(row[0]) if row else 0


def check_gold(con: duckdb.DuckDBPyConnection) -> list[str]:
    out = []
    for table, cols in KEYS.items():
        key = ", ".join(cols)
        nulls = _count(
            con, f"SELECT COUNT(*) FROM {table} WHERE ({' OR '.join(f'{c} IS NULL' for c in cols)})"
        )
        dups = _count(con, f"SELECT COUNT(*) - COUNT(DISTINCT ({key})) FROM {table}")
        if nulls or dups:
            out.append(f"{table}: chave ({key}) com {nulls} nulo(s) e {dups} duplicada(s)")
    for fact, col, dim, pk in RELATIONSHIPS:
        n = _count(
            con,
            f"SELECT COUNT(DISTINCT f.{col}) FROM {fact} AS f "
            f"ANTI JOIN {dim} AS d ON d.{pk} = f.{col} WHERE f.{col} IS NOT NULL",
        )
        if n:
            out.append(f"{fact}.{col}: {n} valor(es) sem correspondente em {dim}.{pk}")
    for rule, sql in RULES.items():
        if n := _count(con, sql):
            out.append(f"{rule} ({n})")
    return out
