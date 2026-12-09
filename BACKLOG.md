# Backlog

Status: Pendente · Em andamento · Em validação · Concluído · Bloqueado

## Etapa 01 — Setup (Gate 01)

| ID | Descrição | Objetivo | Dependências | Critérios de aceitação | Status | Evidências | Arquivos | Impedimentos |
|---|---|---|---|---|---|---|---|---|
| SETUP-001 | Diagnóstico do ambiente | Saber o que está disponível | — | Git, gh, Python, Power BI verificados | Concluído | `python main.py check-env` | `src/cruzeiro_analytics/utils/environment.py` | — |
| SETUP-002 | Instalar ferramentas ausentes | Ambiente funcional | SETUP-001 | Python 3.12 e gh instalados via winget | Concluído | `gh --version`, `python --version` | — | — |
| SETUP-003 | Estrutura do repositório | Organização profissional | — | Diretórios com conteúdo real; sem arquivos vazios | Concluído | `tests/test_repository_hygiene.py` | árvore do repo | — |
| SETUP-004 | Documentos de governança | Repositório profissional | SETUP-003 | README pt/en, LICENSE, CONTRIBUTING, SECURITY, CHANGELOG | Em validação | revisão do autor | raiz | — |
| SETUP-005 | Planejamento e CLAUDE.md | Contexto permanente | — | PROJECT_PLAN, BACKLOG, PROGRESS, CLAUDE.md | Em validação | revisão do autor | raiz | — |
| SETUP-006 | Ambiente virtual + dependências | Reprodutibilidade | SETUP-002 | `.venv` criado, `requirements.lock.txt` gerado | Concluído | `pip freeze` | `pyproject.toml`, `requirements.lock.txt` | — |
| SETUP-007 | Testes e CI iniciais | Qualidade desde o início | SETUP-006 | pytest, ruff e mypy passando localmente; workflow CI | Concluído | saída do pytest | `tests/`, `.github/workflows/ci.yml` | — |
| SETUP-008 | Repositório Git local + 1º commit | Versionamento | SETUP-003..007 | branch `main`, commit semântico | Concluído | `git log` (commit 6339951, e-mail noreply) | — | — |
| SETUP-009 | Autenticação gh | Criar repo remoto | SETUP-002 | `gh auth status` autenticado | Concluído | conta JosafaSants autenticada | — | — |
| SETUP-010 | Verificar/criar repo remoto | Publicação controlada | SETUP-009 | Nome livre confirmado; criação só após aprovação | Concluído | repositório público criado e push de `main` | — | — |

## Etapa 02 — Fontes de dados (Gate 02)

| ID | Descrição | Critérios de aceitação | Status |
|---|---|---|---|
| DATA-001 | Avaliar football-data.org (cobertura BSA 2023–2026, limites, termos) | Teste real com token gratuito; evidências registradas | Concluído |
| DATA-002 | Avaliar API-Football (plano free: temporadas acessíveis, estatísticas, eventos, escalações) | Teste real; limites e termos documentados | Concluído |
| DATA-003 | Avaliar brasileirao-dataset (GitHub) | Cobertura, licença, atualização | Concluído (descartada) |
| DATA-004 | Avaliar quintalinha-dados (GitHub) | Cobertura, licença, granularidade | Concluído (descartada) |
| DATA-005 | Avaliar CBF (tabela/súmulas como fonte de validação oficial) | Viabilidade e termos de uso | Concluído (só conferência manual) |
| DATA-006 | Matriz comparativa e recomendação | `docs/data_sources/source_evaluation.md` | Concluído (ADR 0003) |

## Etapas futuras (detalhar ao abrir cada gate)

| ID | Descrição | Status |
|---|---|---|
| DATA-010 | EDA: volumes, chaves, nulos, duplicidades, divergências, cobertura | Concluído (`docs/data_quality/initial_report.md`) |
| DATA-011 | Relatório de qualidade inicial + dicionário preliminar | Concluído (`docs/data_dictionary/bronze_preliminary.md`) |
| DATA-012 | Validar classificações finais (CBF) e achados preliminares | Em validação (`docs/data_quality/validacao_data012.md`; 80/80 linhas conferem na leitura automática; falta o visto do autor e o placar do intervalo de 2024) |
| DATA-013 | Investigar licenças de acesso, exibição e redistribuição por fonte | Bloqueado (ADR 0002; termos da API-Football inacessíveis sem login: o autor precisa lê-los) |
| ENG-001 | ADR de arquitetura Medallion (Parquet + DuckDB; avaliar Delta Lake) | Concluído (ADR 0004, `docs/architecture/overview.md`) |
| ENG-002 | Cliente HTTP com rate limit, retry/backoff, paginação | Concluído (`ingestion/http.py`, testes) |
| ENG-003 | Ingestão Bronze com linhagem e registro de execução | Em andamento (API-Football: 22/76 jogos do Cruzeiro, lotes de 20) |
| ENG-004 | Transformações Silver (tipagem, dedup, normalização de IDs) | Concluído (`python main.py silver`, 10 tabelas, `tests/test_silver.py`) |
| ENG-005 | Cargas incrementais idempotentes + reprocessamento | Concluído (Bronze incremental; Silver e Gold reconstruídas por completo) |
| MODEL-001 | Esquema estrela Gold (dimensões e fatos validados contra os campos reais) | Em validação (revisão do Gate 05 em `docs/data_dictionary/gold.md`: grão, semiaditividade, papéis, matriz de disponibilidade; `dim_rodada.turno`) |
| MODEL-002 | Classificação histórica por rodada com critérios de desempate | Em validação (confere com a CBF na leitura automática, DATA-012; falta o visto do autor) |
| MODEL-003 | Análises esportivas (desempenho, evolução, ofensivo, defensivo, mando, jogadores, avançadas) | Em andamento (8 análises em `sql/analytics/`; jogadores e xG aguardam os lotes da API-Football) |
| BI-001 | Projeto PBIP + TMDL + tema azul/branco | Concluído (modelo e tema `Cruzeiro2026.json`; Gate 06) |
| BI-002 | Catálogo de medidas DAX documentadas | Concluído (41 medidas em `_Medidas`; catálogo em `docs/methodology/medidas_dax.md`) |
| BI-003 | Páginas do relatório (6, Missão 02) | Concluído (6 páginas, 67 visuais; ver `powerbi/README.md`) |
| BI-004 | Polimento visual P1: eixo de posição invertido, linhas retas, títulos dinâmicos, gols por tempo e reação por situação no intervalo | Concluído (2026-12-09; 7 medidas novas validadas × SQL) |
| BI-005 | Missão 03: sistema visual v2, refinamento das 6 páginas, matriz de transição, navegação, acessibilidade básica e `CaminhoGold` portátil | Em validação (2026-12-09; 9 medidas novas validadas × SQL; avaliação 8,4/10, meta 8,5 não atingida; aguarda revisão do autor) |
| TEST-001 | Testes de dados (unicidade, nulos, relacionamentos, placares, pontuação) | Em validação (`validation/silver.py`, `validation/gold.py`) |
| TEST-002 | Reconciliação DAX × SQL | Concluído (`sql/validation/`; 40/40 medidas e contextos por rodada, data e mando conferem) |
| DOC-001 | Documentação completa (arquitetura, dicionário, ADRs, guia de reprodução) | Pendente |
| DOC-002 | Atualizar documentação pública (READMEs, status, fontes, licenças, comandos) | Concluído (2026-12-09) |
| BRAND-001 | Materiais dos 10 posts LinkedIn (sem descobertas antecipadas) | Pendente |
