"""Análise exploratória inicial da Bronze (DATA-010). Uso: python scripts/eda_initial.py

Achata as respostas cruas com Polars, carrega no DuckDB em memória e executa as verificações
em SQL. Grava as métricas agregadas em docs/data_quality/eda_metrics.json.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

import duckdb
import polars as pl

from cruzeiro_analytics.config import PROJECT_ROOT, get_settings

BRONZE = get_settings().layer_dir("bronze")
OUT = PROJECT_ROOT / "docs" / "data_quality" / "eda_metrics.json"


def _envelopes(source: str, entity: str) -> list[dict[str, Any]]:
    files = sorted((BRONZE / source / entity).glob("season=*/*.json"))
    return [json.loads(f.read_text(encoding="utf-8")) for f in files]


def load_football_data() -> pl.DataFrame:
    rows = []
    for env in _envelopes("football_data", "matches"):
        for m in env["data"]["matches"]:
            rows.append(
                {
                    "season": env["_meta"]["season"],
                    "match_id": m["id"],
                    "utc": m["utcDate"],
                    "status": m["status"],
                    "round": m["matchday"],
                    "home": m["homeTeam"]["name"],
                    "away": m["awayTeam"]["name"],
                    "home_id": m["homeTeam"]["id"],
                    "away_id": m["awayTeam"]["id"],
                    "ft_h": m["score"]["fullTime"]["home"],
                    "ft_a": m["score"]["fullTime"]["away"],
                    "ht_h": m["score"]["halfTime"]["home"],
                    "ht_a": m["score"]["halfTime"]["away"],
                    "winner": m["score"]["winner"],
                    "referees": len(m.get("referees") or []),
                }
            )
    return pl.DataFrame(rows)


def load_api_football() -> tuple[pl.DataFrame, pl.DataFrame]:
    rows = []
    for env in _envelopes("api_football", "fixtures"):
        for f in env["data"]["response"]:
            rows.append(
                {
                    "season": env["_meta"]["season"],
                    "match_id": f["fixture"]["id"],
                    "utc": f["fixture"]["date"],
                    "status": f["fixture"]["status"]["short"],
                    "round": f["league"]["round"],
                    "referee": f["fixture"]["referee"],
                    "venue": (f["fixture"]["venue"] or {}).get("name"),
                    "home": f["teams"]["home"]["name"],
                    "away": f["teams"]["away"]["name"],
                    "ft_h": f["goals"]["home"],
                    "ft_a": f["goals"]["away"],
                    "ht_h": f["score"]["halftime"]["home"],
                    "ht_a": f["score"]["halftime"]["away"],
                }
            )
    det = []
    for env in _envelopes("api_football", "fixture_details"):
        for f in env["data"]["response"]:
            goals = [
                e
                for e in f.get("events") or []
                if e["type"] == "Goal" and e["detail"] != "Missed Penalty"
            ]
            stat_types = sorted(
                {s["type"] for t in f.get("statistics") or [] for s in t["statistics"]}
            )
            det.append(
                {
                    "season": env["_meta"]["season"],
                    "match_id": f["fixture"]["id"],
                    "events": len(f.get("events") or []),
                    "goal_events": len(goals),
                    "goals_total": (f["goals"]["home"] or 0) + (f["goals"]["away"] or 0),
                    "lineups": len(f.get("lineups") or []),
                    "statistics_teams": len(f.get("statistics") or []),
                    "players_teams": len(f.get("players") or []),
                    "stat_types": "|".join(stat_types),
                }
            )
    return pl.DataFrame(rows), pl.DataFrame(det)


def load_openfootball() -> pl.DataFrame:
    rows = []
    for env in _envelopes("openfootball", "matches"):
        for m in env["data"]["matches"]:
            s = m.get("score") if isinstance(m.get("score"), dict) else {}  # jogo futuro: []
            ft, ht = s.get("ft") or [None, None], s.get("ht") or [None, None]
            rows.append(
                {
                    "season": env["_meta"]["season"],
                    "date": m["date"],
                    "round": m["round"],
                    "home": m["team1"],
                    "away": m["team2"],
                    "ft_h": ft[0],
                    "ft_a": ft[1],
                    "ht_h": ht[0],
                    "ht_a": ht[1],
                }
            )
    return pl.DataFrame(rows)


def name_mapping(con: duckdb.DuckDBPyConnection, join_sql: str) -> dict[str, str]:
    """Mapeia nomes de clubes entre fontes por votação majoritária em partidas pareadas."""
    votes: Counter[tuple[str, str]] = Counter()
    for a, b in con.sql(join_sql).fetchall():
        votes[(a, b)] += 1
    mapping: dict[str, str] = {}
    for (a, b), _ in votes.most_common():
        mapping.setdefault(a, b)
    return mapping


def main() -> None:
    fd = load_football_data()
    af, afd = load_api_football()
    of = load_openfootball()
    con = duckdb.connect()
    for name, df in {"fd": fd, "af": af, "afd": afd, "of": of}.items():
        con.register(name, df.to_arrow())
    q = lambda sql: con.sql(sql).fetchall()  # noqa: E731
    m: dict[str, Any] = {}

    vol = "SELECT season, COUNT(*), COUNT(DISTINCT match_id) FROM {} GROUP BY 1 ORDER BY 1"
    m["volumes"] = {
        "football_data": q(vol.format("fd")),
        "api_football": q(vol.format("af")),
        "api_football_details": q(vol.format("afd")),
        "openfootball": q("SELECT season, COUNT(*), COUNT(ft_h) FROM of GROUP BY 1 ORDER BY 1"),
    }
    m["status"] = {
        "football_data": q("SELECT season, status, COUNT(*) FROM fd GROUP BY ALL ORDER BY ALL"),
        "api_football": q("SELECT season, status, COUNT(*) FROM af GROUP BY ALL ORDER BY ALL"),
    }
    m["nulls_football_data"] = q("""
        SELECT season,
               COUNT(*) FILTER (WHERE ft_h IS NULL OR ft_a IS NULL) AS ft_nulo,
               COUNT(*) FILTER (WHERE ht_h IS NULL OR ht_a IS NULL) AS ht_nulo,
               COUNT(*) FILTER (WHERE referees = 0) AS sem_arbitro
        FROM fd GROUP BY 1 ORDER BY 1""")
    m["nulls_api_football"] = q("""
        SELECT season,
               COUNT(*) FILTER (WHERE ht_h IS NULL) AS ht_nulo,
               COUNT(*) FILTER (WHERE referee IS NULL) AS sem_arbitro,
               COUNT(*) FILTER (WHERE venue IS NULL) AS sem_estadio
        FROM af GROUP BY 1 ORDER BY 1""")
    m["score_consistency_fd"] = q("""
        SELECT season,
               COUNT(*) FILTER (WHERE winner <> CASE WHEN ft_h > ft_a THEN 'HOME_TEAM'
                                                     WHEN ft_h < ft_a THEN 'AWAY_TEAM'
                                                     ELSE 'DRAW' END) AS vencedor_incoerente,
               COUNT(*) FILTER (WHERE ht_h > ft_h OR ht_a > ft_a) AS ht_maior_que_ft
        FROM fd GROUP BY 1 ORDER BY 1""")
    m["round_integrity_fd"] = q("""
        WITH t AS (
            SELECT season, round, home AS team FROM fd UNION ALL
            SELECT season, round, away FROM fd
        )
        SELECT season, COUNT(DISTINCT team) AS clubes, COUNT(DISTINCT round) AS rodadas,
               MAX(n) AS max_jogos_clube_rodada
        FROM (SELECT season, round, team, COUNT(*) AS n FROM t GROUP BY ALL)
        GROUP BY 1 ORDER BY 1""")
    m["duplicate_fixtures_fd"] = q("""
        SELECT season, COUNT(*) FROM (
            SELECT season, home, away FROM fd GROUP BY ALL HAVING COUNT(*) > 1
        ) GROUP BY 1""")

    # Pareamento football-data x API-Football pelo horário exato do jogo (UTC).
    fd_af = """
        SELECT {a}, {b} FROM fd JOIN af
          ON fd.season = af.season
         AND CAST(fd.utc AS TIMESTAMPTZ) = CAST(af.utc AS TIMESTAMPTZ)
         AND fd.ft_h = af.ft_h AND fd.ft_a = af.ft_a"""
    mp = name_mapping(con, fd_af.format(a="fd.home", b="af.home"))
    mp_away = name_mapping(con, fd_af.format(a="fd.away", b="af.away"))
    m["team_map_fd_af"] = dict(sorted({**mp_away, **mp}.items()))
    con.register(
        "map_af",
        pl.DataFrame(
            {"fd_name": list(m["team_map_fd_af"]), "af_name": list(m["team_map_fd_af"].values())}
        ).to_arrow(),
    )
    m["reconciliation_fd_af"] = q("""
        WITH j AS (
            SELECT fd.season, fd.match_id, fd.utc AS fd_utc, af.utc AS af_utc,
                   fd.ft_h, fd.ft_a, af.ft_h AS af_ft_h, af.ft_a AS af_ft_a,
                   fd.ht_h, fd.ht_a, af.ht_h AS af_ht_h, af.ht_a AS af_ht_a
            FROM fd
            JOIN map_af mh ON mh.fd_name = fd.home
            JOIN map_af ma ON ma.fd_name = fd.away
            JOIN af ON af.season = fd.season AND af.home = mh.af_name AND af.away = ma.af_name
        )
        SELECT season, COUNT(*) AS pareadas,
               COUNT(*) FILTER (WHERE ft_h <> af_ft_h OR ft_a <> af_ft_a) AS ft_divergente,
               COUNT(*) FILTER (WHERE ht_h <> af_ht_h OR ht_a <> af_ht_a) AS ht_divergente,
               COUNT(*) FILTER (WHERE CAST(fd_utc AS TIMESTAMPTZ) <> CAST(af_utc AS TIMESTAMPTZ))
                   AS horario_divergente
        FROM j GROUP BY 1 ORDER BY 1""")

    # Pareamento football-data x openfootball pela data local e placar.
    fd_of = """
        SELECT {a}, {b} FROM fd JOIN of
          ON fd.season = of.season
         AND CAST(timezone('America/Sao_Paulo', CAST(fd.utc AS TIMESTAMPTZ)) AS DATE)
             = CAST(of.date AS DATE)
         AND fd.ft_h = of.ft_h AND fd.ft_a = of.ft_a"""
    mo = name_mapping(con, fd_of.format(a="fd.home", b="of.home"))
    mo_away = name_mapping(con, fd_of.format(a="fd.away", b="of.away"))
    m["team_map_fd_of"] = dict(sorted({**mo_away, **mo}.items()))
    con.register(
        "map_of",
        pl.DataFrame(
            {"fd_name": list(m["team_map_fd_of"]), "of_name": list(m["team_map_fd_of"].values())}
        ).to_arrow(),
    )
    m["reconciliation_fd_of"] = q("""
        WITH j AS (
            SELECT fd.season, fd.ft_h, fd.ft_a, of.ft_h AS o_ft_h, of.ft_a AS o_ft_a,
                   fd.ht_h, fd.ht_a, of.ht_h AS o_ht_h, of.ht_a AS o_ht_a
            FROM fd
            JOIN map_of mh ON mh.fd_name = fd.home
            JOIN map_of ma ON ma.fd_name = fd.away
            JOIN of ON of.season = fd.season AND of.home = mh.of_name AND of.away = ma.of_name
            WHERE of.ft_h IS NOT NULL
        )
        SELECT season, COUNT(*) AS pareadas,
               COUNT(*) FILTER (WHERE ft_h <> o_ft_h OR ft_a <> o_ft_a) AS ft_divergente,
               COUNT(*) FILTER (WHERE ht_h <> o_ht_h OR ht_a <> o_ht_a) AS ht_divergente
        FROM j GROUP BY 1 ORDER BY 1""")

    m["api_football_details_coverage"] = q("""
        SELECT season, COUNT(*) AS jogos,
               COUNT(*) FILTER (WHERE events > 0) AS com_eventos,
               COUNT(*) FILTER (WHERE lineups = 2) AS com_escalacoes,
               COUNT(*) FILTER (WHERE statistics_teams = 2) AS com_estatisticas,
               COUNT(*) FILTER (WHERE players_teams = 2) AS com_jogadores,
               COUNT(*) FILTER (WHERE goal_events <> goals_total) AS gols_eventos_divergentes
        FROM afd GROUP BY 1 ORDER BY 1""")
    m["api_football_stat_types"] = sorted(
        {t for row in q("SELECT DISTINCT stat_types FROM afd") for t in row[0].split("|") if t}
    )

    # Classificação final (pontos, vitórias, saldo, gols pró) e linha do Cruzeiro por temporada.
    m["cruzeiro_fd"] = q("""
        WITH r AS (
            SELECT season, home AS team, ft_h AS gp, ft_a AS gc FROM fd UNION ALL
            SELECT season, away, ft_a, ft_h FROM fd
        ), t AS (
            SELECT season, team, COUNT(*) AS j,
                   SUM(CASE WHEN gp > gc THEN 3 WHEN gp = gc THEN 1 ELSE 0 END) AS pts,
                   COUNT(*) FILTER (WHERE gp > gc) AS v, COUNT(*) FILTER (WHERE gp = gc) AS e,
                   COUNT(*) FILTER (WHERE gp < gc) AS d, SUM(gp) AS gp, SUM(gc) AS gc
            FROM r GROUP BY ALL
        ), p AS (
            SELECT *, RANK() OVER (PARTITION BY season ORDER BY pts DESC, v DESC,
                                   gp - gc DESC, gp DESC) AS pos
            FROM t
        )
        SELECT season, team, pos, j, pts, v, e, d, gp, gc FROM p
        WHERE team ILIKE '%Cruzeiro%' ORDER BY season""")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(m, indent=2, ensure_ascii=False, default=str)
    target = Path(f"\\\\?\\{OUT}") if os.name == "nt" else OUT  # caminhos > 260 no Windows
    target.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
