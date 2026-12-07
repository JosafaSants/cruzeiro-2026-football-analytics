"""Testes da Silver (ENG-004, TEST-001) sobre uma Bronze sintética. Sem rede."""

from __future__ import annotations

import json
from pathlib import Path

import polars as pl
import pytest
from fixtures.bronze_sintetica import DETALHE_ID, af_detail, build_bronze, fd_matches, put

from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.transformation.silver import SilverCheckError, build_silver


def _settings(tmp_path: Path) -> Settings:
    return Settings(_env_file=None, CFA_DATA_DIR=tmp_path)  # type: ignore[call-arg]


def _read(tmp_path: Path, table: str) -> pl.DataFrame:
    return pl.read_parquet(tmp_path / "silver" / f"{table}.parquet")


def _runs(tmp_path: Path) -> list[dict[str, object]]:
    lines = (tmp_path / "_runs.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_builds_all_tables_from_bronze(tmp_path: Path) -> None:
    build_bronze(tmp_path)
    counts = build_silver(_settings(tmp_path))

    assert counts["partidas"] == 12 and counts["clubes"] == 4
    assert counts["qualidade_alertas"] == 0
    mapa = _read(tmp_path, "clube_nome_fonte")
    assert mapa.filter(pl.col("nome_fonte") == "A FC")["clube_id"].to_list() == [1]
    assert mapa.filter(pl.col("nome_fonte") == "D EC")["clube_id"].to_list() == [4]
    af = _read(tmp_path, "af_partidas")
    assert af.filter(pl.col("af_partida_id") == DETALHE_ID)["partida_id"].item() == 202300
    est = _read(tmp_path, "af_estatisticas_clube")
    assert est.filter(pl.col("estatistica") == "Ball Possession")["valor"].item() == 55.0
    assert est.filter(pl.col("estatistica") == "expected_goals")["valor"].item() == 1.2
    jog = _read(tmp_path, "af_estatisticas_jogador").row(0, named=True)
    assert (jog["nota"], jog["passes_certos"], jog["finalizacoes"]) == (7.5, 12, None)
    assert all("_source_file" in _read(tmp_path, t).columns for t in counts)
    assert _runs(tmp_path)[-1]["status"] == "ok"


def test_rebuild_is_idempotent(tmp_path: Path) -> None:
    build_bronze(tmp_path)
    build_silver(_settings(tmp_path))
    first = _read(tmp_path, "partidas").drop("_run_id")
    build_silver(_settings(tmp_path))
    assert _read(tmp_path, "partidas").drop("_run_id").equals(first)


def test_latest_bronze_version_wins_and_divergence_becomes_alert(tmp_path: Path) -> None:
    build_bronze(tmp_path)
    placares = [(2, 0), (2, 2), (0, 1), (3, 1), (1, 1), (0, 2)]  # 1º jogo corrigido para 2 x 0
    put(tmp_path, "football_data", "matches", 2023, fd_matches(2023, placares),
        extracted="2026-02-01T00:00:00+00:00", name="b")  # fmt: skip

    build_silver(_settings(tmp_path))

    partidas = _read(tmp_path, "partidas")
    assert partidas.filter(pl.col("partida_id") == 202300)["gols_mandante"].item() == 2
    alerta = _read(tmp_path, "qualidade_alertas").row(0, named=True)
    assert (alerta["partida_id"], alerta["fonte"], alerta["verificacao"]) == (
        202300,
        "api_football",
        "placar_final",
    )
    assert (alerta["valor_football_data"], alerta["valor_fonte"]) == ("2-0", "1-0")


def test_failed_data_check_writes_nothing(tmp_path: Path) -> None:
    build_bronze(tmp_path, detail=af_detail(gol_events=2))  # 2 gols nos eventos, placar 1 x 0

    with pytest.raises(SilverCheckError, match="gols nos eventos"):
        build_silver(_settings(tmp_path))

    assert not list((tmp_path / "silver").glob("*.parquet"))
    assert _runs(tmp_path)[-1]["status"] == "falha"


def test_player_without_source_id_does_not_break_key(tmp_path: Path) -> None:
    """A API-Football usa id 0 para reservas sem cadastro (jogo real 1005694, 2023)."""
    sem_id = [
        {"player": {"id": 0, "name": "Reserva 1"},
         "statistics": [{"games": {"number": 20, "substitute": True}}]},
        {"player": {"id": 0, "name": "Reserva 2"},
         "statistics": [{"games": {"number": 30, "substitute": True}}]},
    ]  # fmt: skip
    build_bronze(tmp_path, detail=af_detail(extra_players=sem_id))

    build_silver(_settings(tmp_path))

    jog = _read(tmp_path, "af_estatisticas_jogador")
    assert jog.filter(pl.col("jogador_af_id").is_null())["numero"].to_list() == [20, 30]
