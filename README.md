# Cruzeiro 2026 — Football Analytics
### Uma temporada através dos dados.

[English version](README.en.md) · [![CI](https://github.com/JosafaSants/cruzeiro-2026-football-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/JosafaSants/cruzeiro-2026-football-analytics/actions/workflows/ci.yml) · ![Python](https://img.shields.io/badge/python-3.11%2B-blue) · ![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **Análise independente e não oficial.** Este projeto não tem vínculo com o Cruzeiro Esporte Clube,
> com a CBF nem com os provedores de dados utilizados.

> 🚧 **Status (2026-12-09):** pipelines Bronze → Silver → Gold concluídos e testados (Gate 04).
> A modelagem dimensional está em validação (Gate 05). No Power BI (Gate 06), o modelo semântico já existe; as medidas e as páginas, ainda não.
> Nenhum resultado esportivo é publicado antes da validação e da confirmação das licenças das fontes.

## Contexto e objetivo
Projeto de portfólio de ponta a ponta sobre o desempenho do Cruzeiro no Campeonato Brasileiro Série A de 2026.
O Cruzeiro é comparado com os demais clubes da competição e com as temporadas de 2023 a 2025.

O objetivo é ir além da tabela de classificação, com uma solução reproduzível que vai da ingestão de dados públicos ao dashboard em Power BI, feita com rigor de engenharia e de estatística.

## Perguntas analíticas
- Em que momentos da temporada o desempenho mudou, e quanto isso valeu em pontos?
- Qual o peso do mando de campo, comparado com a média da competição?
- O que acontece a partir do placar do intervalo: quantos pontos foram recuperados e quantos foram desperdiçados?
- Como se comparam o ataque e a defesa com os dos demais clubes?
- Como 2026 se compara a 2023, 2024 e 2025?

As análises são descritivas: comparam e associam, sem afirmar causas. Os indicadores sem fonte aparecem como **indisponíveis**, nunca como zero.

## Arquitetura
```mermaid
flowchart LR
    FD[football-data.org<br/>partidas 2023–2026] & AF[API-Football<br/>jogos do Cruzeiro 2023–2024] & OF[openfootball<br/>validação 2025–2026]
    FD & AF & OF -->|main.py ingest<br/>httpx · tenacity · cota| B[(Bronze<br/>JSON cru + linhagem)]
    B -->|main.py silver<br/>Polars| S[(Silver<br/>Parquet tipado)]
    S -->|main.py gold<br/>SQL DuckDB| G[(Gold<br/>esquema estrela)]
    G -->|main.py analytics| R[Relatório de análises]
    G -.->|Import · Gate 06 em andamento| PBI[Power BI<br/>PBIP · TMDL · DAX]
```
- **Bronze** é incremental e idempotente: guarda um arquivo por requisição, com envelope de linhagem.
- **Silver** e **Gold** são reconstruídas por completo a cada execução e só são gravadas se todos os testes de dados passarem.
- Detalhes:
  - arquitetura em [`docs/architecture/overview.md`](docs/architecture/overview.md);
  - dicionário da Gold em [`docs/data_dictionary/gold.md`](docs/data_dictionary/gold.md);
  - regra de classificação em [`docs/business_rules/classificacao.md`](docs/business_rules/classificacao.md).

## Tecnologias implementadas
| Camada | Tecnologias |
|---|---|
| Ingestão | Python 3.12, httpx, tenacity (retry/backoff), pydantic-settings |
| Processamento | Polars, DuckDB, Parquet (pyarrow) |
| Modelagem | Esquema estrela em SQL DuckDB (5 dimensões, 5 fatos) |
| Qualidade | pytest (testes de código e de dados), ruff, mypy `--strict`, GitHub Actions (Python 3.11 e 3.12) |
| Visualização | Power BI (PBIP, TMDL): modelo semântico em [`powerbi/`](powerbi/README.md); medidas DAX e páginas **em desenvolvimento** |

## Fontes e cobertura
| Fonte | Uso | Temporadas | Licença |
|---|---|---|---|
| [football-data.org](https://www.football-data.org) | Partidas: placar final e do intervalo, rodada, data, mando | 2023–2026 (380 jogos cada) | Termos próprios; exige atribuição; redistribuição não confirmada |
| [API-Football](https://www.api-football.com) (plano gratuito) | Eventos, escalações, estatísticas e xG dos jogos do Cruzeiro | 2023–2024 (o plano gratuito bloqueia 2025–2026) | Termos não confirmados |
| [openfootball](https://github.com/openfootball/football.json) | Validação cruzada de placares | 2025 (380 com placar final) e 2026 (277 com placar final) | CC0 |
| CBF | Conferência manual da tabela final, sem armazenar | — | Reprodução proibida |

**Cobertura atual da Gold:** 1.520 partidas (4 × 380), 29 clubes, tabela de 152 rodadas × 20 clubes.
A API-Football detalhou 22 dos 76 jogos do Cruzeiro de 2023–2024. O restante está em carga, limitado pela cota gratuita.

Football data provided by the Football-Data.org API.

## Limitações
- **2026 está disponível só no nível de partida.** Finalizações, posse, xG, cartões, escalações e minutos de 2025–2026 são **indisponíveis**: não há fonte gratuita com termos claros (ADR 0003).
- **xG e estatísticas avançadas** existem só em 2023–2024, nos jogos do Cruzeiro, e ainda parcialmente: 22 de 38 jogos em 2023 e nenhum em 2024.
- **Desempate por cartões ou sorteio não tem fonte.** Clubes empatados até no confronto direto aparecem com posição compartilhada.
- **Tabela por rodada** é acumulada pelo número da rodada, e os jogos remarcados contam na rodada original. A tabela final não muda.
- **Licenças:** os dados de terceiros não são versionados nem redistribuídos. Quem reproduz o projeto executa o pipeline com o próprio acesso às fontes. Situação detalhada em [ADR 0002](docs/decisions/0002-licenciamento.md).

## Instalação
Pré-requisitos: Git e Python 3.11 ou superior (testado com 3.12). Comandos para PowerShell, no Windows:
```powershell
git clone https://github.com/JosafaSants/cruzeiro-2026-football-analytics.git
cd cruzeiro-2026-football-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
```
Preencha no `.env` as chaves gratuitas `FOOTBALL_DATA_API_KEY` e `API_FOOTBALL_KEY`. O arquivo é ignorado pelo Git.

## Reprodução do pipeline
```powershell
python main.py check-env
python main.py ingest --source football-data --season 2023 2024 2025 2026
python main.py ingest --source openfootball --season 2025 2026
python main.py ingest --source api-football --season 2023 2024 --max-requests 20
python main.py silver
python main.py gold
python main.py analytics
```
- A API-Football gratuita permite 100 requisições por dia. A ingestão para no teto (`--max-requests`) e retoma de onde parou na execução seguinte.
- Os dados ficam em `data/`, fora do Git.

## Testes
```powershell
pytest -m "not network"
ruff check .
ruff format --check .
mypy
```
Os testes usam uma Bronze sintética (`tests/fixtures/`), sem rede e sem chaves. Além dos testes de código, cada execução da Silver e da Gold roda testes de dados: chaves, nulos, relações, placares e contas da classificação.

## Estrutura
```
├── .github/workflows/        CI (lint, tipagem, testes)
├── data/                     camadas bronze/silver/gold (não versionadas)
├── docs/                     arquitetura, fontes, ADRs, dicionário, regras de negócio, qualidade, metodologia
├── sql/gold/, sql/analytics/ SQL DuckDB da Gold e das análises
├── src/cruzeiro_analytics/   pacote Python (ingestão, transformação, validação, análises)
├── tests/                    testes automatizados
└── main.py                   CLI: check-env · ingest · silver · gold · analytics
```

## Próximos passos
1. Fechar o Gate 05: conferência manual com a CBF e aprovação do modelo dimensional.
2. Gate 06: projeto Power BI (PBIP/TMDL) com seis páginas: Visão Geral, Evolução, Ataque e Defesa, Adversários e Mando, Comparação Histórica e Capacidade de Reação.
3. Medidas DAX validadas contra consultas SQL independentes.
4. Concluir a carga da API-Football de 2023–2024 (jogadores e xG).

## Autor
**Josafá Barbosa dos Santos**: Dados & Inteligência Artificial.

## Licença
Código autoral sob [MIT](LICENSE). **A licença MIT não se aplica aos dados de terceiros**, que seguem os termos de seus titulares. Marcas e escudos não são usados.
