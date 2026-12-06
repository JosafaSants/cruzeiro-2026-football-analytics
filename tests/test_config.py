"""Testes de configuração e logging (SETUP-001). Sem rede e sem segredos."""

from __future__ import annotations

import json
import logging

import pytest

from cruzeiro_analytics.config import MEDALLION_LAYERS, PROJECT_ROOT, Settings
from cruzeiro_analytics.utils.logging import JsonFormatter


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ("CFA_ENV", "CFA_LOG_LEVEL", "CFA_DATA_DIR", "FOOTBALL_DATA_API_KEY"):
        monkeypatch.delenv(var, raising=False)


def test_defaults(clean_env: None) -> None:
    s = Settings(_env_file=None)
    assert s.env == "dev"
    assert s.http_max_requests_per_minute >= 1
    assert s.football_data_api_key is None


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CFA_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("CFA_HTTP_MAX_RETRIES", "2")
    s = Settings(_env_file=None)
    assert s.log_level == "DEBUG"
    assert s.http_max_retries == 2


def test_secret_is_masked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FOOTBALL_DATA_API_KEY", "token-de-teste-sintetico")
    s = Settings(_env_file=None)
    assert "token-de-teste-sintetico" not in repr(s)
    assert s.football_data_api_key is not None


@pytest.mark.parametrize("layer", MEDALLION_LAYERS)
def test_layer_dir_is_under_project(clean_env: None, layer: str) -> None:
    path = Settings(_env_file=None).layer_dir(layer)
    assert path == PROJECT_ROOT / "data" / layer


def test_layer_dir_rejects_unknown_layer(clean_env: None) -> None:
    with pytest.raises(ValueError):
        Settings(_env_file=None).layer_dir("platinum")


def test_json_formatter_includes_extra_fields() -> None:
    record = logging.LogRecord("cfa.test", logging.INFO, __file__, 1, "carga %s", ("ok",), None)
    record.source = "fixture"
    payload = json.loads(JsonFormatter().format(record))
    assert payload["msg"] == "carga ok"
    assert payload["level"] == "INFO"
    assert payload["source"] == "fixture"
