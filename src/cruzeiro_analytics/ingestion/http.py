"""Cliente HTTP com espaçamento entre chamadas e retentativas com backoff exponencial."""

from __future__ import annotations

import time
from typing import Any

import httpx
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from cruzeiro_analytics.utils.logging import get_logger

log = get_logger(__name__)

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in RETRYABLE_STATUS
    return isinstance(exc, httpx.TransportError)


class ApiClient:
    """Respeita `requests_per_minute` e repete chamadas em 429/5xx/falhas de rede."""

    def __init__(
        self,
        base_url: str,
        headers: dict[str, str],
        requests_per_minute: int,
        max_retries: int = 5,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._client = httpx.Client(
            base_url=base_url, headers=headers, timeout=timeout, transport=transport
        )
        self._interval = 60.0 / requests_per_minute
        self._last_call = 0.0
        self._get = retry(
            retry=retry_if_exception(_is_retryable),
            wait=wait_exponential(multiplier=self._interval, max=120),
            stop=stop_after_attempt(max_retries + 1),
            reraise=True,
        )(self._get_once)

    def _get_once(self, path: str, params: dict[str, Any] | None) -> Any:
        wait = self._interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        self._last_call = time.monotonic()
        r = self._client.get(path, params=params)
        log.info("http_get", extra={"path": path, "params": params, "status": r.status_code})
        r.raise_for_status()
        return r.json()

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._get(path, params)

    def close(self) -> None:
        self._client.close()
