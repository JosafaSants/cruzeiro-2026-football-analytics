# Cruzeiro 2026 — Football Analytics
### A season through data.

[Versão em português](README.md) · ![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue) · ![Python](https://img.shields.io/badge/python-3.11%2B-blue) · ![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **Independent, unofficial analysis.** This project is not affiliated with Cruzeiro Esporte Clube,
> the Brazilian Football Confederation (CBF) or any data provider.

> 🚧 **Status:** Stage 01 complete (structure, environment and planning). Data sources are still being
> evaluated — no analytical results are shown before the data is validated.

## Context
An end-to-end portfolio project analyzing Cruzeiro's performance in the 2026 Brazilian Série A,
benchmarked against every other club in the competition and against the 2023–2025 seasons.

## Goal
Go beyond the league table: build a reproducible solution — from public data ingestion to a Power BI
dashboard — that answers meaningful questions about the season with engineering and statistical rigor.

## Analytical questions (preliminary)
- When did performance shift during the season, and how many points did it cost?
- Is Cruzeiro more efficient or more productive than teams with similar campaigns?
- How large is the home advantage compared with the league average?
- How many points were won after conceding first — and dropped after scoring first?
- Who stands out individually once output is normalized per 90 minutes?
- How does 2026 compare with 2023, 2024 and 2025?

*Metrics not supported by the sources will be flagged as unavailable.*

## Architecture (target)
```mermaid
flowchart LR
    A[Public sources<br/>APIs / datasets] -->|Python · httpx · retry/backoff| B[(Bronze<br/>raw + lineage)]
    B -->|Polars · DuckDB| C[(Silver<br/>typed, integrated Parquet)]
    C -->|DuckDB SQL| D[(Gold<br/>star schema)]
    D -->|Import| E[Power BI<br/>PBIP · TMDL · DAX]
    D -.->|validation SQL| F[DAX × SQL tests]
```
The final architecture will be approved at Gate 03, after the source evaluation.

## Tech stack
| Layer | Technologies |
|---|---|
| Ingestion | Python 3.12, httpx, tenacity, pydantic |
| Processing | Polars, DuckDB, Parquet |
| Modeling | Star schema, SQL |
| Visualization | Power BI (PBIP, TMDL, DAX) |
| Quality | pytest, ruff, mypy, GitHub Actions |

## Data sources
Under evaluation (Stage 02): football-data.org, API-Football, brasileirao-dataset, quintalinha-dados and CBF.
Findings in `docs/data_sources/source_evaluation.md`.

## Installation
```powershell
git clone https://github.com/<user>/cruzeiro-2026-football-analytics.git
cd cruzeiro-2026-football-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
```

## Usage
```powershell
python main.py check-env
```
Ingestion and transformation commands will be documented from Gate 04 onwards.

## Tests
```powershell
pytest -m "not network"
ruff check .
mypy
```

## Limitations
- 2026 coverage and granularity depend on the free sources available.
- Third-party data is not redistributed without a compatible license; the pipeline regenerates it locally.

## Results
To be published after data validation (Gate 05).

## Author
**Josafá Barbosa dos Santos** — Data & Artificial Intelligence.

## License
Original code under [MIT](LICENSE). Third-party data, trademarks and images remain subject to their owners' terms.
