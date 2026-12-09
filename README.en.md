# Cruzeiro 2026 — Football Analytics
### A season through data.

[Versão em português](README.md) · [![CI](https://github.com/JosafaSants/cruzeiro-2026-football-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/JosafaSants/cruzeiro-2026-football-analytics/actions/workflows/ci.yml) · ![Python](https://img.shields.io/badge/python-3.11%2B-blue) · ![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **Independent, unofficial analysis.** This project is not affiliated with Cruzeiro Esporte Clube,
> the Brazilian Football Confederation (CBF) or any data provider.

> 🚧 **Status (2026-12-09):** the Bronze → Silver → Gold pipelines are complete and tested (Gate 04).
> The dimensional model is under validation (Gate 05). In Power BI (Gate 06), the semantic model exists; measures and pages do not yet.
> No sports results are published before the data is validated and the source licenses are confirmed.

## Context and goal
An end-to-end portfolio project on Cruzeiro's performance in the 2026 Brazilian Série A.
Cruzeiro is compared with the other clubs in the competition and with the 2023 to 2025 seasons.

The goal is to go beyond the league table with a reproducible solution, from public data ingestion to a Power BI dashboard, built with engineering and statistical rigor.

## Analytical questions
- When did performance shift during the season, and how many points was that worth?
- How large is the home advantage compared with the league average?
- What happens after the half-time score: how many points were recovered, and how many were dropped?
- How do attack and defense compare with the other clubs?
- How does 2026 compare with 2023, 2024 and 2025?

The analyses are descriptive: they compare and associate, without claiming causes. Metrics without a source are shown as **unavailable**, never as zero.

## Architecture
```mermaid
flowchart LR
    FD[football-data.org<br/>matches 2023–2026] & AF[API-Football<br/>Cruzeiro matches 2023–2024] & OF[openfootball<br/>validation 2025–2026]
    FD & AF & OF -->|main.py ingest<br/>httpx · tenacity · quota| B[(Bronze<br/>raw JSON + lineage)]
    B -->|main.py silver<br/>Polars| S[(Silver<br/>typed Parquet)]
    S -->|main.py gold<br/>DuckDB SQL| G[(Gold<br/>star schema)]
    G -->|main.py analytics| R[Analysis report]
    G -.->|Import · Gate 06 in progress| PBI[Power BI<br/>PBIP · TMDL · DAX]
```
- **Bronze** is incremental and idempotent: one file per request, with a lineage envelope.
- **Silver** and **Gold** are fully rebuilt on every run and are written only if every data test passes.
- Details (in Portuguese):
  - architecture in [`docs/architecture/overview.md`](docs/architecture/overview.md);
  - Gold data dictionary in [`docs/data_dictionary/gold.md`](docs/data_dictionary/gold.md);
  - standings rule in [`docs/business_rules/classificacao.md`](docs/business_rules/classificacao.md).

## Implemented technologies
| Layer | Technologies |
|---|---|
| Ingestion | Python 3.12, httpx, tenacity (retry/backoff), pydantic-settings |
| Processing | Polars, DuckDB, Parquet (pyarrow) |
| Modeling | Star schema in DuckDB SQL (5 dimensions, 5 facts) |
| Quality | pytest (code and data tests), ruff, mypy `--strict`, GitHub Actions (Python 3.11 and 3.12) |
| Visualization | Power BI (PBIP, TMDL): semantic model in [`powerbi/`](powerbi/README.md); DAX measures and pages **in development** |

## Sources and coverage
| Source | Use | Seasons | License |
|---|---|---|---|
| [football-data.org](https://www.football-data.org) | Matches: full-time and half-time score, round, date, home/away | 2023–2026 (380 matches each) | Own terms; attribution required; redistribution not confirmed |
| [API-Football](https://www.api-football.com) (free plan) | Events, lineups, statistics and xG for Cruzeiro matches | 2023–2024 (the free plan blocks 2025–2026) | Terms not confirmed |
| [openfootball](https://github.com/openfootball/football.json) | Score cross-validation | 2025 (380 with full-time score) and 2026 (277 with full-time score) | CC0 |
| CBF | Manual check of the final table, not stored | — | Reproduction prohibited |

**Current Gold coverage:** 1,520 matches (4 × 380), 29 clubs, standings for 152 rounds × 20 clubs.
API-Football detail covers 22 of Cruzeiro's 76 matches in 2023–2024. The rest is loading, limited by the free quota.

Football data provided by the Football-Data.org API.

## Limitations
- **2026 is available only at match level.** Shots, possession, xG, cards, lineups and minutes for 2025–2026 are **unavailable**: no free source has clear terms (ADR 0003).
- **xG and advanced statistics** exist only for 2023–2024, for Cruzeiro matches, and only partially: 22 of 38 matches in 2023 and none in 2024.
- **Tiebreaks by cards or draw have no source.** Clubs still tied after head-to-head share a position.
- **Round-by-round standings** accumulate by round number, so rescheduled matches count in their original round. The final table does not change.
- **Licenses:** third-party data is neither versioned nor redistributed. To reproduce the project, run the pipeline with your own access to the sources. See [ADR 0002](docs/decisions/0002-licenciamento.md).

## Installation
Prerequisites: Git and Python 3.11 or later (tested with 3.12). Commands for PowerShell on Windows:
```powershell
git clone https://github.com/JosafaSants/cruzeiro-2026-football-analytics.git
cd cruzeiro-2026-football-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
```
Fill in the free keys `FOOTBALL_DATA_API_KEY` and `API_FOOTBALL_KEY` in `.env`. Git ignores this file.

## Reproducing the pipeline
```powershell
python main.py check-env
python main.py ingest --source football-data --season 2023 2024 2025 2026
python main.py ingest --source openfootball --season 2025 2026
python main.py ingest --source api-football --season 2023 2024 --max-requests 20
python main.py silver
python main.py gold
python main.py analytics
```
- The free API-Football plan allows 100 requests per day. Ingestion stops at the cap (`--max-requests`) and resumes where it stopped on the next run.
- Data is written to `data/`, outside Git.

## Tests
```powershell
pytest -m "not network"
ruff check .
ruff format --check .
mypy
```
Tests run on a synthetic Bronze layer (`tests/fixtures/`), with no network and no keys. Besides the code tests, every Silver and Gold run executes data tests: keys, nulls, relationships, scores and standings arithmetic.

## Structure
```
├── .github/workflows/        CI (lint, typing, tests)
├── data/                     bronze/silver/gold layers (not versioned)
├── docs/                     architecture, sources, ADRs, dictionary, business rules, quality, methodology
├── sql/gold/, sql/analytics/ DuckDB SQL for Gold and the analyses
├── src/cruzeiro_analytics/   Python package (ingestion, transformation, validation, analytics)
├── tests/                    automated tests
└── main.py                   CLI: check-env · ingest · silver · gold · analytics
```

## Next steps
1. Close Gate 05: manual check against the CBF and approval of the dimensional model.
2. Gate 06: Power BI project (PBIP/TMDL) with six pages: Overview, Campaign Evolution, Attack and Defense, Opponents and Home/Away, Historical Comparison and Comeback Ability.
3. DAX measures validated against independent SQL queries.
4. Finish loading API-Football data for 2023–2024 (players and xG).

## Author
**Josafá Barbosa dos Santos**: Data & Artificial Intelligence.

## License
Original code under [MIT](LICENSE). **The MIT license does not apply to third-party data**, which follows its owners' terms. No trademarks or crests are used.
