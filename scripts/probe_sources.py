"""Sondagem das APIs candidatas (DATA-001, DATA-002) — Etapa 02.

Executa poucas requisições, imprime apenas resumos (nunca chaves) e grava a evidência em
`docs/data_sources/evidence/<fonte>.json`. Uso:

    python scripts/probe_sources.py football-data
    python scripts/probe_sources.py api-football
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from typing import Any

import httpx

from cruzeiro_analytics.config import PROJECT_ROOT, get_settings

EVIDENCE_DIR = PROJECT_ROOT / "docs" / "data_sources" / "evidence"
SEASONS = (2023, 2024, 2025, 2026)


PACE_SECONDS = 0.0  # ajustado por fonte para respeitar o limite do plano


def _get(
    client: httpx.Client, url: str, **params: Any
) -> tuple[int, dict[str, Any], dict[str, str]]:
    time.sleep(PACE_SECONDS)
    r = client.get(url, params=params or None)
    keep = {
        k: v for k, v in r.headers.items() if "request" in k.lower() or "ratelimit" in k.lower()
    }
    try:
        body = r.json()
    except ValueError:
        body = {"raw": r.text[:300]}
    return r.status_code, body, keep


def probe_football_data(token: str) -> dict[str, Any]:
    global PACE_SECONDS
    PACE_SECONDS = 6.5  # plano gratuito: 10 requisições/minuto
    base = "https://api.football-data.org/v4"
    out: dict[str, Any] = {"source": "football-data.org", "base": base}
    with httpx.Client(headers={"X-Auth-Token": token}, timeout=30) as c:
        status, comp, headers = _get(c, f"{base}/competitions/BSA")
        out["competition"] = {
            "http": status,
            "name": comp.get("name"),
            "plan": comp.get("plan") or comp.get("message"),
            "currentSeason": comp.get("currentSeason"),
            "seasons_available": [s.get("startDate", "")[:4] for s in comp.get("seasons", [])],
            "rate_headers": headers,
        }
        out["seasons"] = {}
        for season in SEASONS:
            status, body, headers = _get(c, f"{base}/competitions/BSA/matches", season=season)
            matches = body.get("matches", [])
            cruzeiro = [
                m
                for m in matches
                if "Cruzeiro"
                in (m["homeTeam"].get("name") or "") + (m["awayTeam"].get("name") or "")
            ]
            out["seasons"][season] = {
                "http": status,
                "message": body.get("message"),
                "matches": len(matches),
                "status_counts": dict(Counter(m.get("status") for m in matches)),
                "matchdays": sorted({m.get("matchday") for m in matches if m.get("matchday")})[-1:]
                or None,
                "cruzeiro_matches": len(cruzeiro),
                "last_finished_utc": max(
                    (m["utcDate"] for m in matches if m.get("status") == "FINISHED"), default=None
                ),
                "match_fields": sorted(matches[0].keys()) if matches else [],
                "score_fields": sorted(matches[0].get("score", {}).keys()) if matches else [],
                "referees_present": bool(matches and matches[0].get("referees")),
            }
        # Detalhe de uma partida (verifica se o plano gratuito expõe gols/escalações/estatísticas)
        finished = [
            m
            for s in (2025,)
            for m in (_get(c, f"{base}/competitions/BSA/matches", season=s)[1].get("matches", []))
            if m.get("status") == "FINISHED"
        ]
        if finished:
            status, detail, _ = _get(c, f"{base}/matches/{finished[0]['id']}")
            out["match_detail"] = {
                "http": status,
                "fields": sorted(detail.keys()),
                "has_goals": bool(detail.get("goals")),
                "has_lineup": bool(detail.get("homeTeam", {}).get("lineup")),
                "has_statistics": bool(detail.get("homeTeam", {}).get("statistics")),
                "message": detail.get("message"),
            }
        status, scorers, _ = _get(c, f"{base}/competitions/BSA/scorers", season=2025, limit=5)
        out["scorers_2025"] = {
            "http": status,
            "count": len(scorers.get("scorers", [])),
            "fields": sorted(scorers["scorers"][0].keys()) if scorers.get("scorers") else [],
            "message": scorers.get("message"),
        }
    return out


def probe_api_football(key: str) -> dict[str, Any]:
    base = "https://v3.football.api-sports.io"
    out: dict[str, Any] = {"source": "API-Football (api-sports.io)", "base": base}
    with httpx.Client(headers={"x-apisports-key": key}, timeout=30) as c:
        status, st, _ = _get(c, f"{base}/status")
        resp = st.get("response") or {}
        out["status"] = {
            "http": status,
            "errors": st.get("errors"),
            "plan": (resp.get("subscription") or {}).get("plan")
            if isinstance(resp, dict)
            else None,
            "requests": resp.get("requests") if isinstance(resp, dict) else None,
        }
        status, lg, headers = _get(c, f"{base}/leagues", id=71)
        seasons = (lg.get("response") or [{}])[0].get("seasons", []) if lg.get("response") else []
        out["league_71"] = {
            "http": status,
            "errors": lg.get("errors"),
            "name": ((lg.get("response") or [{}])[0].get("league") or {}).get("name")
            if lg.get("response")
            else None,
            "seasons": {
                s["year"]: {"current": s.get("current"), "coverage": s.get("coverage")}
                for s in seasons
                if s.get("year", 0) >= 2023
            },
            "rate_headers": headers,
        }
        out["fixtures"] = {}
        for season in SEASONS:
            status, fx, headers = _get(c, f"{base}/fixtures", league=71, season=season)
            items = fx.get("response") or []
            out["fixtures"][season] = {
                "http": status,
                "errors": fx.get("errors"),
                "results": fx.get("results"),
                "status_counts": dict(Counter(i["fixture"]["status"]["short"] for i in items)),
                "cruzeiro_matches": sum(
                    1
                    for i in items
                    if "Cruzeiro" in i["teams"]["home"]["name"] + i["teams"]["away"]["name"]
                ),
                "rate_headers": headers,
            }
    return out


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    s = get_settings()
    if which == "football-data":
        if not s.football_data_api_key:
            print("FOOTBALL_DATA_API_KEY ausente no .env")
            return 1
        result = probe_football_data(s.football_data_api_key.get_secret_value())
    elif which == "api-football":
        if not s.api_football_key:
            print("API_FOOTBALL_KEY ausente no .env")
            return 1
        result = probe_api_football(s.api_football_key.get_secret_value())
    else:
        print(__doc__)
        return 2
    result["probed_at_utc"] = datetime.now(tz=UTC).isoformat()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, indent=2, ensure_ascii=False, default=str)
    print(text)
    path = EVIDENCE_DIR / f"{which}.json"
    target = f"\\\\?\\{path}" if os.name == "nt" else str(path)  # suporta caminhos > 260
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
