"""Testes da ingestão (ENG-002, ENG-003). Sem rede: transporte HTTP simulado."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from cruzeiro_analytics.ingestion.bronze import write_raw
from cruzeiro_analytics.ingestion.http import ApiClient


def _client(handler: httpx.MockTransport, retries: int = 3) -> ApiClient:
    return ApiClient(
        "https://x.test", {}, requests_per_minute=60_000, max_retries=retries, transport=handler
    )


def test_retries_on_429_then_succeeds() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(429) if calls["n"] < 3 else httpx.Response(200, json={"ok": 1})

    assert _client(httpx.MockTransport(handler)).get("/a") == {"ok": 1}
    assert calls["n"] == 3


def test_does_not_retry_on_401() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(401)

    with pytest.raises(httpx.HTTPStatusError):
        _client(httpx.MockTransport(handler)).get("/a")
    assert calls["n"] == 1


def test_gives_up_after_max_retries() -> None:
    transport = httpx.MockTransport(lambda r: httpx.Response(503))
    with pytest.raises(httpx.HTTPStatusError):
        _client(transport, retries=2).get("/a")


def test_write_raw_is_idempotent_and_keeps_lineage(tmp_path: Path) -> None:
    payload = {"matches": [{"id": 1}]}
    p1, created1 = write_raw(tmp_path, "src", "matches", 2026, payload, {"q": 1}, "run-a")
    p2, created2 = write_raw(tmp_path, "src", "matches", 2026, payload, {"q": 1}, "run-b")
    assert (created1, created2) == (True, False)
    assert p1 == p2
    assert len(list(tmp_path.rglob("*.json"))) == 1
    envelope = json.loads(p1.read_text(encoding="utf-8"))
    assert envelope["data"] == payload
    assert envelope["_meta"]["run_id"] == "run-a"
    assert envelope["_meta"]["source"] == "src"


def test_write_raw_new_content_creates_new_file(tmp_path: Path) -> None:
    write_raw(tmp_path, "src", "matches", 2026, {"v": 1}, {}, "r")
    write_raw(tmp_path, "src", "matches", 2026, {"v": 2}, {}, "r")
    assert len(list(tmp_path.rglob("*.json"))) == 2
