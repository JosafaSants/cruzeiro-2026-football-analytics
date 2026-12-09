# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]
### Adicionado
- Missão 03 (BI-005):
  - sistema visual v2 e as 6 páginas refinadas, com navegação, contexto dinâmico, matriz de transição intervalo × resultado e texto alternativo;
  - 9 medidas DAX validadas × SQL (`sql/validation/05_destaques_reacao.sql` e conferência da `Posição em Destaque`);
  - dicas nos visuais principais, anotações no gráfico de posição e paleta com contraste medido;
  - colunas de ordem e rótulo de resultado em `fato_desempenho_clube`;
  - checklist da conferência com a CBF (`docs/data_quality/conferencia_cbf.md`).
- Polimento visual P1 do relatório (BI-004): coluna `situacao_intervalo` em `fato_desempenho_clube`, tabela de apoio `Tempo de Jogo`, medidas de gols por tempo e 5 títulos dinâmicos; eixo de posição invertido (1º no alto), linhas retas, sem subtítulos automáticos.
- Tema azul e branco e as 6 páginas do relatório Power BI (BI-001, BI-003): Visão Geral, Evolução da Campanha, Ataque e Defesa, Adversários e Mando, Comparação Histórica e Capacidade de Reação.
- 41 medidas DAX em `_Medidas` (BI-002) e SQL de referência em `sql/validation/` para a validação DAX × SQL (TEST-002), com catálogo em `docs/methodology/medidas_dax.md`.
- Projeto Power BI em `powerbi/project/` (PBIP/TMDL): parâmetro `CaminhoGold`, 8 tabelas da Gold, relações 1:N, calendário e hierarquias (BI-001).
- Coluna `turno` em `dim_rodada`, usada também pela análise de turnos (Gate 05).
- Revisão do modelo dimensional, decisões do modelo semântico e matriz de disponibilidade dos indicadores (`docs/data_dictionary/gold.md`).
- Validação das classificações e dos achados (DATA-012, `docs/data_quality/validacao_data012.md`) e matriz de licenças por fonte (DATA-013, ADR 0002).

### Alterado
- `CaminhoGold` versionado com caminho genérico; filtro Git opcional (`cruzeiro_analytics.utils.caminho_gold`) e teste contra caminhos pessoais no índice.
- READMEs (pt/en) atualizados com o estado real do projeto (DOC-002).
- `source_evaluation.md`: contagem do openfootball e disponibilidade de xG corrigidas.
- Ingestão Bronze idempotente (`python main.py ingest`) para football-data.org, API-Football e openfootball, com envelope de linhagem e teto de requisições (Etapa 03).
- EDA inicial, relatório de qualidade e dicionário preliminar da Bronze (Etapa 03).
- ADRs 0003 (fontes de dados) e 0004 (Parquet + DuckDB) e a arquitetura em `docs/architecture/overview.md`.
- Pipeline Silver (`python main.py silver`): 10 tabelas Parquet, testes de dados antes da gravação e registro em `data/_runs.jsonl` (Etapa 05).
- Análises esportivas (`python main.py analytics`): 8 consultas em `sql/analytics/` e relatório local, interno até o Gate 05 (Etapa 07).
- Dicionário de dados da Gold (`docs/data_dictionary/gold.md`) e metodologia das análises (`docs/methodology/analises.md`).
- Pipeline Gold (`python main.py gold`): esquema estrela em Parquet e `cruzeiro.duckdb` a partir de `sql/gold/`, com classificação por rodada e critérios de desempate do REC (Etapa 05).

## [0.1.0] — 2026-12-06
### Adicionado
- Estrutura inicial do repositório com layout `src/` e camadas Medallion documentadas.
- Configuração por variáveis de ambiente (`pydantic-settings`) com segredos mascarados.
- Logging estruturado em JSON.
- Comando `python main.py check-env` para diagnóstico do ambiente.
- Testes de configuração e de higiene do repositório (sem rede, sem segredos).
- Workflow de CI (ruff, mypy, pytest) para Python 3.11 e 3.12.
- README (pt-BR e en), LICENSE (MIT, código autoral), CONTRIBUTING, SECURITY, CLAUDE.md.
- Planejamento: PROJECT_PLAN, BACKLOG, PROGRESS e ADRs 0001–0002.
