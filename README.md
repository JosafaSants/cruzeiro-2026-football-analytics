# Cruzeiro 2026 — Football Analytics
### Uma temporada através dos dados.

[English version](README.en.md) · ![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue) · ![Python](https://img.shields.io/badge/python-3.11%2B-blue) · ![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **Análise independente e não oficial.** Este projeto não possui vínculo com o Cruzeiro Esporte Clube,
> com a CBF ou com os provedores de dados utilizados.

> 🚧 **Status:** Etapa 01 concluída (estrutura, ambiente e planejamento). As fontes de dados ainda estão
> em avaliação — nenhum resultado analítico é apresentado antes da validação dos dados.

## Contexto
Projeto de portfólio de ponta a ponta que analisa o desempenho do Cruzeiro no Campeonato Brasileiro
Série A 2026, comparando-o com os demais clubes da competição e com as temporadas 2023–2025.

## Objetivo
Ir além da tabela de classificação: construir uma solução reproduzível — da ingestão de dados públicos
ao dashboard em Power BI — que responda perguntas relevantes sobre a temporada com rigor de engenharia
e de estatística.

## Perguntas analíticas (preliminares)
- Em que momentos da temporada o desempenho mudou, e quanto isso custou em pontos?
- O Cruzeiro é mais eficiente ou mais produtivo do que times com campanhas semelhantes?
- Qual o peso real do mando de campo em comparação com a média da competição?
- Quantos pontos foram conquistados após sair atrás — e perdidos após sair na frente?
- Quem são os protagonistas individuais quando a produção é normalizada por 90 minutos?
- Como 2026 se compara a 2023, 2024 e 2025?

*Indicadores que as fontes não sustentarem serão marcados como indisponíveis.*

## Arquitetura (alvo)
```mermaid
flowchart LR
    A[Fontes públicas<br/>APIs / datasets] -->|Python · httpx · retry/backoff| B[(Bronze<br/>bruto + linhagem)]
    B -->|Polars · DuckDB| C[(Silver<br/>Parquet tipado e integrado)]
    C -->|SQL DuckDB| D[(Gold<br/>esquema estrela)]
    D -->|Import| E[Power BI<br/>PBIP · TMDL · DAX]
    D -.->|SQL de validação| F[Testes DAX × SQL]
```
A arquitetura definitiva será aprovada no Gate 03, após a avaliação das fontes.

## Tecnologias
| Camada | Tecnologias |
|---|---|
| Ingestão | Python 3.12, httpx, tenacity, pydantic |
| Processamento | Polars, DuckDB, Parquet |
| Modelagem | Esquema estrela, SQL |
| Visualização | Power BI (PBIP, TMDL, DAX) |
| Qualidade | pytest, ruff, mypy, GitHub Actions |

## Fontes de dados
Em avaliação (Etapa 02): football-data.org, API-Football, brasileirao-dataset, quintalinha-dados e CBF.
Resultado em `docs/data_sources/source_evaluation.md`.

## Estrutura
```
├── .github/workflows/   CI (lint, tipagem, testes)
├── data/                camadas bronze/silver/gold (não versionadas)
├── docs/                arquitetura, fontes, decisões (ADRs), dicionário, metodologia
├── src/cruzeiro_analytics/   pacote Python (ingestão, transformação, validação, analytics)
├── tests/               testes automatizados
├── main.py              ponto de entrada (CLI)
└── pyproject.toml       dependências e configuração de ferramentas
```
Diretórios como `sql/`, `powerbi/`, `notebooks/` e `portfolio/` serão criados quando tiverem conteúdo real.

## Instalação
```powershell
git clone https://github.com/<usuario>/cruzeiro-2026-football-analytics.git
cd cruzeiro-2026-football-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
```

## Execução
```powershell
python main.py check-env
```
Os comandos de ingestão e transformação serão documentados a partir do Gate 04.

## Testes
```powershell
pytest -m "not network"
ruff check .
mypy
```

## Limitações
- Cobertura e granularidade de 2026 dependem das fontes gratuitas disponíveis.
- Dados de terceiros não são redistribuídos sem licença compatível; o pipeline os regenera localmente.

## Resultados analíticos
Serão publicados após a validação dos dados (Gate 05).

## Autor
**Josafá Barbosa dos Santos** — Dados & Inteligência Artificial.

## Licença
Código autoral sob [MIT](LICENSE). Dados, marcas e imagens de terceiros seguem os termos de seus titulares.
