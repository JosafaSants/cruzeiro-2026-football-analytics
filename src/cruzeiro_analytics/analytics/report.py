"""Executa as consultas de sql/analytics sobre a Gold e grava um relatório local em Markdown.

O relatório fica em data/analytics/ (fora do Git): resultados só são publicados após o Gate 05.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb
import polars as pl

from cruzeiro_analytics.config import PROJECT_ROOT, Settings
from cruzeiro_analytics.transformation.silver import record_run

SQL_DIR = PROJECT_ROOT / "sql" / "analytics"
REPORT_NAME = "relatorio_analises.md"


def _header(sql: str) -> tuple[str, list[str]]:
    """Título e notas: as linhas `-- ` do início do arquivo."""
    lines = []
    for line in sql.splitlines():
        if not line.startswith("--"):
            break
        lines.append(line.removeprefix("--").strip())
    title = lines[0].removeprefix("Título:").strip() if lines else ""
    return title, lines[1:]


def _markdown(df: pl.DataFrame) -> str:
    def cell(v: Any) -> str:
        return "—" if v is None else str(v)

    rows = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * df.width]
    rows += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.iter_rows()]
    return "\n".join(rows)


def run_analytics(settings: Settings) -> dict[str, pl.DataFrame]:
    """Roda cada consulta, grava o relatório e devolve {arquivo: resultado}."""
    db_path = settings.resolve(settings.duckdb_path)
    if not db_path.exists():
        raise FileNotFoundError(f"Gold ausente em {db_path}: rode `python main.py gold`.")
    entry: dict[str, Any] = {
        "run_id": uuid.uuid4().hex,
        "etapa": "analytics",
        "inicio_utc": datetime.now(tz=UTC).isoformat(),
    }
    results: dict[str, pl.DataFrame] = {}
    sections = [
        "# Relatório de análises — INTERNO",
        "",
        "> Não publicar antes do Gate 05. Resultados descritivos: comparações e associações, "
        "não causas. Gerado por `python main.py analytics` em "
        f"{entry['inicio_utc'][:19]} UTC.",
    ]
    with duckdb.connect(str(db_path), read_only=True) as con:
        for script in sorted(SQL_DIR.glob("*.sql")):
            sql = script.read_text(encoding="utf-8")
            df = con.sql(sql).pl()
            results[script.stem] = df
            title, notes = _header(sql)
            sections += ["", f"## {title}", "", f"`sql/analytics/{script.name}`", ""]
            sections += [f"- {n}" for n in notes] + ([""] if notes else [])
            sections.append(_markdown(df))
    out_dir = settings.resolve(settings.data_dir) / "analytics"
    out_dir.mkdir(parents=True, exist_ok=True)
    report: Path = out_dir / REPORT_NAME
    report.write_text("\n".join(sections) + "\n", encoding="utf-8")
    entry.update(
        status="ok",
        fim_utc=datetime.now(tz=UTC).isoformat(),
        tabelas={k: v.height for k, v in results.items()},
    )
    record_run(settings, entry)
    return results
