# Progresso

## Situação atual
- **Etapa:** 07 — Análises esportivas · **Gate 04:** aprovado em 2026-12-07 (pipelines Bronze, Silver e Gold).
- **Última atualização:** 2026-12-07.

## Gates
| Gate | Descrição | Status |
|---|---|---|
| 01 | Repositório, ambiente e planejamento | Concluído |
| 02 | Fontes de dados investigadas e validadas | Concluído |
| 03 | EDA e arquitetura | Concluído |
| 04 | Pipelines implementados e testados | Concluído |
| 05 | Modelagem dimensional e indicadores | Pendente |
| 06 | Power BI funcional e validado | Pendente |
| 07 | Documentação e portfólio | Pendente |
| 08 | Publicação | Pendente |

## Diário

### 2026-12-06 — Etapa 01
**Ambiente encontrado**
| Item | Situação |
|---|---|
| Windows 10 Pro 19045 | OK |
| Git 2.56.1 | OK — sem `user.name`/`user.email` globais |
| GitHub CLI | Ausente → instalado 2.106.1 (winget) — **não autenticado** |
| Python | Atalho quebrado (C:\Python314 inexistente) → instalado 3.12.10 (winget, escopo usuário) |
| Power BI Desktop | 2.160.1233.0 (Microsoft Store) — suporta PBIP/PBIR/TMDL |
| VS Code | OK |
| .NET SDK | Presente |

**Feito:** estrutura do repositório, código base (config, logging JSON, diagnóstico), testes, CI, documentos de governança e planejamento, ambiente virtual, repositório Git com arquivos preparados (staged).

**Validações:** `ruff check` OK · `ruff format` OK · `mypy --strict` OK (5 arquivos) · `pytest` 28/28 · `check-env` 13/13 · detector de segredos validado com token sintético.

**Problemas resolvidos:**
- Caminho da pasta de trabalho temporária excede 260 caracteres (Windows `LongPathsEnabled=0`): `pip` falhou ao instalar dentro de `.venv` e o Git falhou ao indexar. Solução: venv em `%USERPROFILE%\.venvs\cfa` e `core.longpaths=true` neste repositório. Em uma pasta definitiva de caminho curto, o `.venv` padrão funciona normalmente.
- Varredura de segredos passou a usar `git grep --cached` (verifica exatamente o conteúdo que seria publicado).

**Impedimentos:** login no GitHub CLI pelo autor (`gh auth login`) para obter o e-mail noreply (1º commit) e verificar/criar o repositório remoto.

### 2026-12-06 — Fechamento do Gate 01
- Repositório público criado: https://github.com/JosafaSants/cruzeiro-2026-football-analytics (tópicos configurados).
- Power BI Authoring MCP (Microsoft, v1.0.1) configurado; EULA aceita pelo autor; conexão com o Power BI Desktop local validada (`ListLocalInstances` + `Connect`).
- Skill `i-have-adhd` instalada no ambiente do autor (fora do repositório).
### 2026-12-06 — Fechamento do Gate 02
- Fontes testadas: football-data.org (2023–2026, nível de partida), API-Football (gratuita: só 2022–2024), openfootball (CC0), CBF (termos) e datasets do GitHub (sem licença).
- Decisão: opção A, somente fontes gratuitas (`docs/decisions/0003-fontes-de-dados.md`).
- Os indicadores de 2026 que dependem de estatísticas, eventos ou escalações ficam classificados como indisponíveis.

### 2026-12-06 — Etapa 03 (em andamento)
- Ingestão Bronze idempotente com envelope de linhagem (`python main.py ingest`). Dados em `CFA_DATA_DIR`, fora do Git.
- O plano gratuito da API-Football recusa o parâmetro `ids` (lotes). Os detalhes passaram a ser baixados um jogo por requisição, só dos jogos do Cruzeiro, em execuções de até 20 requisições (`--max-requests`, com retomada).
- EDA: football-data.org consistente; 0 divergências de placar com a API-Football (2023) e com o openfootball (2025–2026); árbitro com cobertura irregular; xG disponível na API-Football.
- Estádio: indisponível nas partidas que não são do Cruzeiro (decisão do autor).
- Projeto movido para pasta definitiva de caminho curto. `.venv` voltou para dentro do projeto e os dados para `data/`; os contornos do limite de 260 caracteres deixaram de ser necessários.

### 2026-12-07 — Etapa 05: pipeline Silver
- `python main.py silver` reconstrói as 10 tabelas da Silver (Parquet em `data/silver/`) a partir da Bronze, roda os testes de dados e só grava se todos passarem. Cada execução é registrada em `data/_runs.jsonl`.
- Decisões do autor: mapeamento de clubes recalculado por pareamento a cada execução (sem arquivo versionado); colunas em português.
- Resultado com a Bronze atual: 1.520 partidas, 29 clubes, 60 linhas de mapeamento (20 clubes × API-Football 2023, openfootball 2025 e 2026), 400 artilheiros, 380 jogos da API-Football e detalhes de 22 jogos do Cruzeiro.
- `qualidade_alertas`: 6 alertas, todos de horário (football-data.org × API-Football, 2023), iguais aos do EDA; 0 divergências de placar.
- Achado: a API-Football usa id 0 para jogadores sem cadastro (2 reservas do Cruzeiro no jogo 1005694). O id vira nulo, e a chave das tabelas de jogadores passa a ser partida × clube × número da camisa. Há teste que reproduz o caso.
- Validações: `ruff check` OK · `mypy --strict` OK · `pytest` 40/40 (5 novos, sobre Bronze sintética em `tests/fixtures/`).

### 2026-12-07 — Etapa 05: Gold
- `python main.py gold` executa `sql/gold/` (DuckDB) sobre a Silver e grava 10 tabelas (5 dimensões e 5 fatos) em Parquet e em `cruzeiro.duckdb`, só se os testes de dados passarem.
- Decisões do autor: classificação acumulada pelo número da rodada; empate que só cartões ou sorteio resolveriam fica com posição compartilhada (`desempate_indisponivel`).
- Critérios de desempate do REC art. 15 conferidos na imprensa (Trivela, O Globo via Netvasco, Revista Oeste). Confronto direto só entre 2 clubes, na leitura adotada pela CBF em 2026. Regra em `docs/business_rules/classificacao.md`.
- Resultado: 152 rodadas × 20 clubes em `fato_classificacao`. A posição final do Cruzeiro confere com o EDA (2023: 14º · 2024: 9º · 2025: 3º · 2026: 3º).
- Achado: na rodada 38 de 2026, Grêmio e Mirassol empatam até no confronto direto e dividem o 15º lugar. Isso confere com o noticiário, onde a decisão ficou para cartões ou sorteio.
- Validações: `ruff` OK · `mypy --strict` OK · `pytest` 45/45 (5 novos, incluindo confronto direto e posição compartilhada).

### 2026-12-07 — Fechamento do Gate 04
- Aprovado pelo autor. Pipelines Bronze, Silver e Gold implementados e testados; CI verde no commit da Silver.
- ENG-005 concluído: Bronze incremental; Silver e Gold reconstruídas por completo, com o mesmo resultado a cada execução.
- Seguem pendentes, sem bloquear o gate: lotes restantes da API-Football (ENG-003) e conferência da classificação com a CBF (necessária para o Gate 05).

### 2026-12-07 — Etapa 06: modelagem dimensional
- Dicionário de dados da Gold em `docs/data_dictionary/gold.md`: tabelas, chaves, tipos, relacionamentos (diagrama) e o que está indisponível.
- Conferido nos dados: na API-Football, o gol contra vem com o clube beneficiado e com o jogador do adversário.

### 2026-12-07 — Etapa 07: análises esportivas
- `python main.py analytics` roda 8 análises SQL (`sql/analytics/`) sobre a Gold: desempenho e evolução, ataque e defesa, mando, sequências, turnos, placar do intervalo e faixas de adversário.
- Os resultados ficam num relatório local, `data/analytics/relatorio_analises.md` (fora do Git), até o Gate 05. Método em `docs/methodology/analises.md`.
- Decisão do autor: jogadores e xG aguardam os lotes restantes da API-Football.
- Validações: `ruff` OK · `mypy --strict` OK · `pytest` 49/49 (4 novos).
