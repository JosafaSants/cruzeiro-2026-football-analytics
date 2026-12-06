"""Extração por fonte (ADR 0003). Cada função grava respostas cruas na Bronze."""

from __future__ import annotations

import json
import uuid
from typing import Any

from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.ingestion.bronze import write_raw
from cruzeiro_analytics.ingestion.http import ApiClient
from cruzeiro_analytics.utils.logging import get_logger

log = get_logger(__name__)

API_FOOTBALL_LEAGUE = 71  # Brasileirão Série A
API_FOOTBALL_SEASONS = (2023, 2024)  # plano gratuito: até 2024 (ADR 0003)
DETAIL_TEAM = "Cruzeiro"  # detalhes só dos jogos do Cruzeiro: plano gratuito = 1 jogo/requisição


def _secret(value: Any, name: str) -> str:
    if value is None:
        raise RuntimeError(f"{name} ausente no .env")
    return str(value.get_secret_value())


def ingest_football_data(settings: Settings, season: int) -> list[str]:
    client = ApiClient(
        "https://api.football-data.org/v4",
        {"X-Auth-Token": _secret(settings.football_data_api_key, "FOOTBALL_DATA_API_KEY")},
        requests_per_minute=9,
        max_retries=settings.http_max_retries,
    )
    run_id, root, written = uuid.uuid4().hex, settings.layer_dir("bronze"), []
    try:
        for entity, path, params in (
            ("matches", "/competitions/BSA/matches", {"season": season}),
            ("scorers", "/competitions/BSA/scorers", {"season": season, "limit": 100}),
        ):
            data = client.get(path, params)
            req = {"path": path, "params": params}
            file, _ = write_raw(root, "football_data", entity, season, data, req, run_id)
            written.append(str(file))
    finally:
        client.close()
    return written


def _api_football_get(client: ApiClient, path: str, params: dict[str, Any]) -> Any:
    data = client.get(path, params)
    if data.get("errors"):  # a API devolve erros com HTTP 200
        raise RuntimeError(f"API-Football {path} {params}: {data['errors']}")
    return data


def ingest_api_football(settings: Settings, season: int, max_requests: int = 20) -> list[str]:
    """Cada arquivo gravado corresponde a 1 requisição; para ao atingir `max_requests`."""
    if season not in API_FOOTBALL_SEASONS:
        raise ValueError(f"Temporada {season} fora do plano gratuito {API_FOOTBALL_SEASONS}")
    client = ApiClient(
        "https://v3.football.api-sports.io",
        {"x-apisports-key": _secret(settings.api_football_key, "API_FOOTBALL_KEY")},
        requests_per_minute=9,
        max_retries=settings.http_max_retries,
    )
    run_id, root, written = uuid.uuid4().hex, settings.layer_dir("bronze"), []
    try:
        params: dict[str, Any] = {"league": API_FOOTBALL_LEAGUE, "season": season}
        cached = sorted((root / "api_football" / "fixtures" / f"season={season}").glob("*.json"))
        if cached:  # lista de jogos já baixada: não gasta cota
            fixtures = json.loads(cached[-1].read_text(encoding="utf-8"))["data"]
        else:
            fixtures = _api_football_get(client, "/fixtures", params)
            file, _ = write_raw(root, "api_football", "fixtures", season, fixtures, params, run_id)
            written.append(str(file))
        ids = sorted(
            f["fixture"]["id"]
            for f in fixtures["response"]
            if DETAIL_TEAM in f["teams"]["home"]["name"] + f["teams"]["away"]["name"]
        )
        done_dir = root / "api_football" / "fixture_details" / f"season={season}"
        done = {
            json.loads(f.read_text(encoding="utf-8"))["_meta"]["request"]["id"]
            for f in done_dir.glob("*.json")
        }
        for fixture_id in ids:
            if fixture_id in done:  # retomada: não gasta cota com jogo já baixado
                continue
            if len(written) >= max_requests:
                break
            p = {"id": fixture_id}
            detail = _api_football_get(client, "/fixtures", p)
            file, _ = write_raw(root, "api_football", "fixture_details", season, detail, p, run_id)
            written.append(str(file))
    finally:
        client.close()
    return written


def ingest_openfootball(settings: Settings, season: int) -> list[str]:
    client = ApiClient(
        "https://raw.githubusercontent.com/openfootball/football.json/master",
        {},
        requests_per_minute=30,
        max_retries=settings.http_max_retries,
    )
    try:
        path = f"/{season}/br.1.json"
        data = client.get(path)
    finally:
        client.close()
    file, _ = write_raw(
        settings.layer_dir("bronze"),
        "openfootball",
        "matches",
        season,
        data,
        {"path": path},
        uuid.uuid4().hex,
    )
    return [str(file)]


INGESTORS = {
    "football-data": ingest_football_data,
    "api-football": ingest_api_football,
    "openfootball": ingest_openfootball,
}
