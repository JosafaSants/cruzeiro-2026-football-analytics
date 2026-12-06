"""Gravação idempotente na Bronze: resposta crua + envelope de linhagem."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def write_raw(
    root: Path,
    source: str,
    entity: str,
    season: int,
    payload: Any,
    request: dict[str, Any],
    run_id: str,
) -> tuple[Path, bool]:
    """Grava `payload` em `root/source/entity/season=S/<hash>.json`.

    O nome é o SHA-256 do conteúdo: recarregar dados idênticos não cria arquivo novo.
    Retorna (caminho, criado).
    """
    body = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    path = root / source / entity / f"season={season}" / f"{digest[:16]}.json"
    if path.exists():
        return path, False
    path.parent.mkdir(parents=True, exist_ok=True)
    envelope = {
        "_meta": {
            "source": source,
            "entity": entity,
            "season": season,
            "request": request,
            "extracted_at_utc": datetime.now(tz=UTC).isoformat(),
            "run_id": run_id,
            "sha256": digest,
        },
        "data": payload,
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(envelope, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return path, True
