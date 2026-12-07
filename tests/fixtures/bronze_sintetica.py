"""DADOS SINTÉTICOS — Bronze mínima para os testes da Silver. Não representa jogos reais.

Liga de 4 clubes fictícios, 3 rodadas, repetida nas temporadas 2023 (pareada com a
API-Football) e 2025 (pareada com o openfootball).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# (rodada, mandante, visitante, gols_mandante, gols_visitante)
JOGOS = [(1, 1, 2, 1, 0), (1, 3, 4, 2, 2), (2, 1, 3, 0, 1),
         (2, 2, 4, 3, 1), (3, 1, 4, 1, 1), (3, 2, 3, 0, 2)]  # fmt: skip
LETRA = {1: "A", 2: "B", 3: "C", 4: "D"}
NOME = {
    1: "Cruzeiro Sintético",
    2: "Clube B",
    3: "Clube C",
    4: "Clube D",
}  # 1 Cruzeiro: regra da Gold
DETALHE_ID = 9001  # jogo da API-Football com detalhes (Clube A 1 x 0 Clube B, 2023)


def put(
    root: Path,
    source: str,
    entity: str,
    season: int,
    data: Any,
    request: dict[str, Any] | None = None,
    extracted: str = "2026-01-01T00:00:00+00:00",
    name: str = "a",
) -> None:
    path = root / "bronze" / source / entity / f"season={season}" / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {"season": season, "request": request or {}, "extracted_at_utc": extracted}
    path.write_text(json.dumps({"_meta": meta, "data": data}), encoding="utf-8")


def _utc(season: int, i: int) -> str:
    return f"{season}-05-{i + 1:02d}T22:00:00Z"


def fd_matches(season: int, placares: list[tuple[int, int]] | None = None) -> dict[str, Any]:
    matches = []
    for i, (rodada, h, a, gh, ga) in enumerate(JOGOS):
        gh, ga = placares[i] if placares else (gh, ga)
        winner = "HOME_TEAM" if gh > ga else "AWAY_TEAM" if gh < ga else "DRAW"
        matches.append(
            {
                "id": season * 100 + i,
                "utcDate": _utc(season, i),
                "status": "FINISHED",
                "matchday": rodada,
                "stage": "REGULAR_SEASON",
                "lastUpdated": "2026-01-01T00:00:00Z",
                "homeTeam": {"id": h, "name": NOME[h], "shortName": LETRA[h],
                             "tla": LETRA[h] * 3},
                "awayTeam": {"id": a, "name": NOME[a], "shortName": LETRA[a],
                             "tla": LETRA[a] * 3},
                "score": {"winner": winner, "fullTime": {"home": gh, "away": ga},
                          "halfTime": {"home": 0, "away": 0}},
            }
        )  # fmt: skip
    return {"matches": matches}


def fd_scorers() -> dict[str, Any]:
    player = {"id": 7, "name": "Jogador Sintético", "nationality": "Brazil",
              "dateOfBirth": "2000-01-01"}  # fmt: skip
    return {"scorers": [{"player": player, "team": {"id": 1}, "playedMatches": 3, "goals": 2,
                         "assists": 0, "penalties": 0}]}  # fmt: skip


def af_fixtures() -> dict[str, Any]:
    response = []
    for i, (rodada, h, a, gh, ga) in enumerate(JOGOS):
        response.append(
            {
                "fixture": {"id": DETALHE_ID + i, "date": _utc(2023, i), "referee": "Árbitro X",
                            "venue": {"name": "Estádio Y", "city": "Cidade Z"},
                            "status": {"short": "FT"}},
                "league": {"round": f"Regular Season - {rodada}"},
                "teams": {"home": {"id": 100 + h, "name": f"{LETRA[h]} FC"},
                          "away": {"id": 100 + a, "name": f"{LETRA[a]} FC"}},
                "goals": {"home": gh, "away": ga},
                "score": {"halftime": {"home": 0, "away": 0}},
            }
        )  # fmt: skip
    return {"response": response}


def _player(pid: int, name: str, number: int) -> dict[str, Any]:
    games = {"minutes": 90, "number": number, "position": "F", "rating": "7.5",
             "captain": False, "substitute": False}  # fmt: skip
    return {"player": {"id": pid, "name": name},
            "statistics": [{"games": games, "passes": {"accuracy": "12"}}]}  # fmt: skip


def af_detail(gol_events: int = 1, extra_players: list[dict[str, Any]] | None = None) -> Any:
    goal = {"time": {"elapsed": 10, "extra": None}, "team": {"id": 101},
            "player": {"id": 9, "name": "Atacante A"}, "assist": {"id": None, "name": None},
            "type": "Goal", "detail": "Normal Goal", "comments": None}  # fmt: skip
    lineup = {"team": {"id": 101}, "coach": {"name": "Técnico A"}, "formation": "4-4-2",
              "startXI": [{"player": {"id": 9, "name": "Atacante A", "number": 9, "pos": "F",
                                      "grid": "1:1"}}],
              "substitutes": []}  # fmt: skip
    stats = [
        {"type": "Ball Possession", "value": "55%"},
        {"type": "expected_goals", "value": "1.20"},
        {"type": "Red Cards", "value": None},
    ]
    players = [_player(9, "Atacante A", 9), *(extra_players or [])]
    return {
        "response": [
            {
                "fixture": {"id": DETALHE_ID},
                "goals": {"home": 1, "away": 0},
                "events": [goal] * gol_events,
                "lineups": [lineup],
                "statistics": [{"team": {"id": 101}, "statistics": stats}],
                "players": [{"team": {"id": 101}, "players": players}],
            }
        ]
    }  # fmt: skip


def of_matches(season: int) -> dict[str, Any]:
    return {
        "matches": [
            {"date": f"{season}-05-{i + 1:02d}", "round": f"Matchday {rodada}",
             "team1": f"{LETRA[h]} EC", "team2": f"{LETRA[a]} EC",
             "score": {"ft": [gh, ga], "ht": [0, 0]}}
            for i, (rodada, h, a, gh, ga) in enumerate(JOGOS)
        ]
    }  # fmt: skip


def build_bronze(root: Path, detail: Any | None = None) -> None:
    """Grava a Bronze sintética completa em `root/bronze`."""
    for season in (2023, 2025):
        put(root, "football_data", "matches", season, fd_matches(season))
        put(root, "football_data", "scorers", season, fd_scorers())
    put(root, "api_football", "fixtures", 2023, af_fixtures())
    put(root, "api_football", "fixture_details", 2023, detail or af_detail(), {"id": DETALHE_ID})
    put(root, "openfootball", "matches", 2025, of_matches(2025))
