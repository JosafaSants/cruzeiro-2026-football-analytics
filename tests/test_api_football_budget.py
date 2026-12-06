"""Teto de requisições e retomada da API-Football (cota gratuita de 100/dia). Sem rede."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pydantic import SecretStr

from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.ingestion import sources

TEAMS = ["Cruzeiro", "Palmeiras", "Bahia"]


class FakeClient:
    calls: list[dict[str, Any]] = []

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        FakeClient.calls.append(params or {})
        if "id" in (params or {}):
            return {"errors": [], "response": [{"fixture": {"id": params["id"]}}]}
        fixtures = [  # 6 jogos, 4 com o Cruzeiro (ids 0, 2, 3, 5)
            {
                "fixture": {"id": i},
                "teams": {"home": {"name": TEAMS[i % 3]}, "away": {"name": TEAMS[(i + 1) % 3]}},
            }
            for i in range(6)
        ]
        return {"errors": [], "response": fixtures}

    def close(self) -> None:
        pass


@pytest.fixture
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setattr(sources, "ApiClient", FakeClient)
    FakeClient.calls = []
    s = Settings(_env_file=None, CFA_DATA_DIR=tmp_path, API_FOOTBALL_KEY=SecretStr("x"))
    return s


def test_stops_at_max_requests(settings: Settings) -> None:
    written = sources.ingest_api_football(settings, 2023, max_requests=3)
    assert len(written) == 3  # 1 lista + 2 detalhes
    assert len(FakeClient.calls) == 3


def test_resume_skips_downloaded_and_cached_list(settings: Settings) -> None:
    sources.ingest_api_football(settings, 2023, max_requests=3)
    FakeClient.calls = []
    written = sources.ingest_api_football(settings, 2023, max_requests=20)
    assert [c.get("id") for c in FakeClient.calls] == [3, 5]  # só os 2 jogos restantes
    assert len(written) == 2
