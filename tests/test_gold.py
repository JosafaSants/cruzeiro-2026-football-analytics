"""Testes da Gold (MODEL-001, MODEL-002, TEST-001) sobre uma Bronze sintética. Sem rede."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest
from fixtures.bronze_sintetica import build_bronze, fd_matches, put

from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.transformation import gold
from cruzeiro_analytics.transformation.gold import GOLD_TABLES, GoldCheckError, build_gold
from cruzeiro_analytics.transformation.silver import build_silver


def _settings(tmp_path: Path) -> Settings:
    return Settings(  # type: ignore[call-arg]
        _env_file=None, CFA_DATA_DIR=tmp_path, CFA_DUCKDB_PATH=tmp_path / "gold" / "c.duckdb"
    )


def _tabela(tmp_path: Path, temporada: int, rodada: int) -> list[tuple[int, int, bool]]:
    """(clube_id, posicao, desempate_indisponivel) da rodada, lidos do Parquet da Gold."""
    sql = f"""
        SELECT clube_id, posicao, desempate_indisponivel
        FROM '{(tmp_path / "gold" / "fato_classificacao.parquet").as_posix()}'
        WHERE temporada = {temporada} AND rodada = {rodada}
        ORDER BY posicao, clube_id"""
    return [tuple(r) for r in duckdb.sql(sql).fetchall()]


@pytest.fixture
def silver(tmp_path: Path) -> Settings:
    build_bronze(tmp_path)
    # Temporada 2024 só no football-data.org: 1 e 3 empatam em tudo, e 3 venceu o confronto.
    placares = [(2, 0), (2, 0), (0, 1), (0, 0), (1, 0), (1, 0)]
    put(tmp_path, "football_data", "matches", 2024, fd_matches(2024, placares))
    settings = _settings(tmp_path)
    build_silver(settings)
    return settings


def test_builds_star_schema_and_final_table(tmp_path: Path, silver: Settings) -> None:
    counts = build_gold(silver)

    assert counts["dim_temporada"] == 3 and counts["dim_clube"] == 4
    assert counts["fato_desempenho_clube"] == 2 * counts["fato_partidas"] == 36
    assert counts["dim_calendario"] == 365 + 366 + 365  # 2023 a 2025, contínuo
    with duckdb.connect(str(silver.resolve(silver.duckdb_path)), read_only=True) as con:
        tabelas = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
        assert tabelas == set(GOLD_TABLES)  # sem as views da Silver
    # Clube 3: 7 pts · clube 1: 4 · clube 2: 3 · clube 4: 2.
    assert _tabela(tmp_path, 2023, 3) == [(3, 1, False), (1, 2, False), (2, 3, False),
                                          (4, 4, False)]  # fmt: skip


def test_round_has_turn(tmp_path: Path, silver: Settings) -> None:
    build_gold(silver)
    arquivo = (tmp_path / "gold" / "dim_rodada.parquet").as_posix()
    sql = f"SELECT DISTINCT rodada, turno FROM '{arquivo}'"
    # Série A: turno 1 = rodadas 1 a 19; a Bronze sintética só tem as rodadas 1 a 3.
    assert sorted(duckdb.sql(sql).fetchall()) == [(1, 1), (2, 1), (3, 1)]


def test_performance_has_halftime_situation(tmp_path: Path, silver: Settings) -> None:
    build_gold(silver)
    arquivo = (tmp_path / "gold" / "fato_desempenho_clube.parquet").as_posix()
    sql = f"SELECT DISTINCT situacao_intervalo FROM '{arquivo}'"
    # A Bronze sintética tem 0 x 0 no intervalo em todos os jogos.
    assert duckdb.sql(sql).fetchall() == [("Empatando",)]


def test_performance_has_display_order(tmp_path: Path, silver: Settings) -> None:
    build_gold(silver)
    arquivo = (tmp_path / "gold" / "fato_desempenho_clube.parquet").as_posix()
    sql = (f"SELECT DISTINCT resultado, resultado_nome, resultado_ordem, situacao_intervalo_ordem "
           f"FROM '{arquivo}'")
    # Ordem lógica para o relatório: Vitória/Empate/Derrota e Vencendo/Empatando/Perdendo.
    linhas = set(duckdb.sql(sql).fetchall())
    assert {(r, n, o) for r, n, o, _ in linhas} <= {("V", "Vitória", 1), ("E", "Empate", 2),
                                                    ("D", "Derrota", 3)}  # fmt: skip
    assert {s for *_, s in linhas} == {2}  # Bronze sintética: todos empatando no intervalo


def test_head_to_head_breaks_tie_between_two_clubs(tmp_path: Path, silver: Settings) -> None:
    build_gold(silver)
    # Clubes 1 e 3: 6 pts, 2 vitórias, saldo 2, 3 gols pró; o 3 venceu o confronto direto.
    assert _tabela(tmp_path, 2024, 3)[:2] == [(3, 1, False), (1, 2, False)]


def test_tie_without_source_shares_position(tmp_path: Path, silver: Settings) -> None:
    build_gold(silver)
    # Rodada 1 de 2023: 3 e 4 empatam 2 x 2 entre si; só cartões ou sorteio decidiriam.
    assert _tabela(tmp_path, 2023, 1) == [(1, 1, False), (3, 2, True), (4, 2, True),
                                          (2, 4, False)]  # fmt: skip


def test_failed_check_keeps_previous_gold(
    tmp_path: Path, silver: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    build_gold(silver)
    before = (tmp_path / "gold" / "fato_partidas.parquet").stat().st_mtime_ns
    monkeypatch.setattr(gold, "check_gold", lambda con: ["regra sintética violada"])

    with pytest.raises(GoldCheckError, match="regra sintética"):
        build_gold(silver)

    assert (tmp_path / "gold" / "fato_partidas.parquet").stat().st_mtime_ns == before
    assert not list((tmp_path / "gold").glob("*.tmp"))
    runs = (tmp_path / "_runs.jsonl").read_text(encoding="utf-8").splitlines()
    assert json.loads(runs[-1])["status"] == "falha"


def test_requires_silver(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Silver vazia"):
        build_gold(_settings(tmp_path))
