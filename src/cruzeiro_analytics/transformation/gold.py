"""Camada Gold (MODEL-001, MODEL-002): Silver → esquema estrela em Parquet e em cruzeiro.duckdb.

Executa os SQL de sql/gold, em ordem, num DuckDB temporário. Os testes de dados rodam antes da
gravação; se algum falhar, a Gold anterior continua valendo.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

import duckdb

from cruzeiro_analytics.config import PROJECT_ROOT, Settings
from cruzeiro_analytics.transformation.silver import record_run
from cruzeiro_analytics.utils.logging import get_logger
from cruzeiro_analytics.validation.gold import KEYS, check_gold

log = get_logger(__name__)

SQL_DIR = PROJECT_ROOT / "sql" / "gold"
GOLD_TABLES = tuple(KEYS)


class GoldCheckError(RuntimeError):
    """Algum teste de dados da Gold falhou; nada foi gravado."""


def _literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def build_gold(settings: Settings) -> dict[str, int]:
    """Reconstrói a Gold a partir da Silver, roda os testes e grava. Retorna linhas por tabela."""
    run_id = uuid.uuid4().hex
    entry: dict[str, Any] = {
        "run_id": run_id,
        "etapa": "gold",
        "inicio_utc": datetime.now(tz=UTC).isoformat(),
    }
    silver, gold = settings.layer_dir("silver"), settings.layer_dir("gold")
    db_path = settings.resolve(settings.duckdb_path)
    tmp_db = db_path.with_name(db_path.name + ".tmp")
    try:
        sources = sorted(silver.glob("*.parquet"))
        if not sources:
            raise FileNotFoundError(f"Silver vazia em {silver}: rode `python main.py silver`.")
        entry["arquivos_lidos"] = [f.name for f in sources]
        gold.mkdir(parents=True, exist_ok=True)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_db.unlink(missing_ok=True)
        con = duckdb.connect(str(tmp_db))
        try:
            con.execute("CREATE SCHEMA silver")
            for f in sources:
                con.execute(
                    f"CREATE VIEW silver.{f.stem} AS "
                    f"SELECT * FROM read_parquet({_literal(f.as_posix())})"
                )
            for script in sorted(SQL_DIR.glob("*.sql")):
                con.execute(script.read_text(encoding="utf-8"))
            counts: dict[str, int] = {}
            for t in GOLD_TABLES:
                row = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()
                counts[t] = int(row[0]) if row else 0
            entry["tabelas"] = counts
            falhas = check_gold(con)
            if falhas:
                raise GoldCheckError("Testes de dados falharam: " + " | ".join(falhas))
            for t in GOLD_TABLES:
                tmp = gold / f"{t}.parquet.tmp"
                con.execute(f"COPY {t} TO {_literal(tmp.as_posix())} (FORMAT parquet)")
            con.execute("DROP SCHEMA silver CASCADE")  # o .duckdb não guarda caminhos locais
        finally:
            con.close()
        for t in GOLD_TABLES:
            (gold / f"{t}.parquet.tmp").replace(gold / f"{t}.parquet")
        tmp_db.replace(db_path)
    except Exception as exc:
        tmp_db.unlink(missing_ok=True)
        for leftover in gold.glob("*.parquet.tmp"):
            leftover.unlink()
        entry.update(status="falha", erro=str(exc), fim_utc=datetime.now(tz=UTC).isoformat())
        record_run(settings, entry)
        log.error("gold falhou", extra={"run_id": run_id, "erro": str(exc)})
        raise
    entry.update(status="ok", fim_utc=datetime.now(tz=UTC).isoformat())
    record_run(settings, entry)
    log.info("gold concluída", extra={"run_id": run_id, "tabelas": counts})
    return counts
