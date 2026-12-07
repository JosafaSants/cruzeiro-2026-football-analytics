"""Testes das análises (MODEL-003) sobre uma Bronze sintética. Sem rede."""

from __future__ import annotations

from pathlib import Path

import polars as pl
import pytest
from fixtures.bronze_sintetica import build_bronze

from cruzeiro_analytics.analytics.report import REPORT_NAME, SQL_DIR, run_analytics
from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.transformation.gold import build_gold
from cruzeiro_analytics.transformation.silver import build_silver


def _settings(tmp_path: Path) -> Settings:
    return Settings(  # type: ignore[call-arg]
        _env_file=None, CFA_DATA_DIR=tmp_path, CFA_DUCKDB_PATH=tmp_path / "gold" / "c.duckdb"
    )


@pytest.fixture
def results(tmp_path: Path) -> dict[str, pl.DataFrame]:
    build_bronze(tmp_path)
    settings = _settings(tmp_path)
    build_silver(settings)
    build_gold(settings)
    return dict(run_analytics(settings))


def test_report_is_written_and_marked_internal(
    tmp_path: Path, results: dict[str, pl.DataFrame]
) -> None:
    report = (tmp_path / "analytics" / REPORT_NAME).read_text(encoding="utf-8")
    assert "INTERNO" in report and "Gate 05" in report
    assert len(results) == len(list(SQL_DIR.glob("*.sql")))


def test_season_performance(results: dict[str, pl.DataFrame]) -> None:
    # Cruzeiro Sintético em 2023: vitória 1 x 0, derrota 0 x 1, empate 1 x 1 → 2º, 4 pontos.
    row = results["01_desempenho_temporada"].row(0, named=True)
    assert (row["temporada"], row["posicao"], row["pontos"], row["pontos_1o"]) == (2023, 2, 4, 7)
    assert row["pontos_17o"] is None  # liga sintética tem só 4 clubes


def test_streaks_follow_match_order(results: dict[str, pl.DataFrame]) -> None:
    # Sequência V, D, E: 1 vitória seguida, 1 sem perder, 2 sem vencer, 1 derrota.
    row = results["05_sequencias"].row(0, named=True)
    assert (
        row["vitorias_seguidas"],
        row["jogos_sem_perder"],
        row["jogos_sem_vencer"],
        row["derrotas_seguidas"],
    ) == (1, 1, 2, 1)


def test_requires_gold(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Gold ausente"):
        run_analytics(_settings(tmp_path))
