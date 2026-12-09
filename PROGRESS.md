# Progresso

## Situação atual
- **Etapa:** Missão 03 (excelência visual, BI-005 em validação). Gate 06 (Power BI) aprovado em 2026-12-09; Gate 05 aguarda a conferência manual com a CBF · **Gate 04:** aprovado em 2026-12-07.
- **Progresso ponderado (pesos da auditoria):**
  - concluídos: Gates 01–04 (45%) e 06 (25%);
  - Gate 05 em validação, contado pela metade (7,5%);
  - Gate 07 iniciado, cerca de 30% (3%): sistema visual, capturas e checklist da CBF; faltam DOC-001 e BRAND-001;
  - Gate 08 não iniciado (0%);
  - **total ≈ 80,5%**. Os 85% da auditoria anterior contavam o Gate 05 inteiro.
- **Última atualização:** 2026-12-09.

## Gates
| Gate | Descrição | Status |
|---|---|---|
| 01 | Repositório, ambiente e planejamento | Concluído |
| 02 | Fontes de dados investigadas e validadas | Concluído |
| 03 | EDA e arquitetura | Concluído |
| 04 | Pipelines implementados e testados | Concluído |
| 05 | Modelagem dimensional e indicadores | Em validação |
| 06 | Power BI funcional e validado | Concluído (aprovado em 2026-12-09) |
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

### 2026-12-09 — Missão 02, etapas A–D
- **DOC-002:** READMEs (pt/en) reescritos, com URL de clonagem, status real dos gates, tecnologias implementadas, comandos reais, cobertura, limitações, licenças e ausência do Power BI. Correções em `source_evaluation.md` (contagem do openfootball; xG presente na API-Football 2023) e status dos ADRs 0001 e 0002.
- **DATA-012:** tabela final da Gold × páginas da CBF (leitura, sem armazenar). 80/80 linhas conferem em P, J, V, E, D, GP, GC e SG. A única diferença de posição é a esperada (D1: Grêmio × Mirassol, 2026). 2023–2025 foram lidas por resumo automático, então a conferência do autor é obrigatória. Os 10 achados preliminares foram recalculados em Python puro a partir da Silver e todos conferem. O placar do intervalo ainda não tem segunda fonte em 2024 e em 11 jogos de 2026. Números em `data/validation/` (fora do Git).
- **DATA-013:** football-data.org exige atribuição e não trata de armazenamento nem redistribuição. Os termos da API-Football não puderam ser lidos (403/404). O openfootball é CC0. Matriz de permissões no ADR 0002. Os dados continuam protegidos.
- **Gate 05 (MODEL-001):** revisão de grão, chaves, semiaditividade de `fato_classificacao`, papéis de clube e adversário, caminhos de filtro e matriz de disponibilidade em `docs/data_dictionary/gold.md`. Nova coluna `dim_rodada.turno`, também usada por `06_turnos.sql`; os resultados não mudaram.
- **Validações:** `pytest` 50/50 (1 novo) · `ruff` OK · `mypy --strict` OK · `main.py gold` e `analytics` reexecutados.

### 2026-12-09 — BI-001: projeto PBIP
- O modelo semântico foi criado pelo MCP `powerbi-authoring-local` no Power BI Desktop e salvo pelo autor como PBIP em `powerbi/project/`.
- Conteúdo:
  - parâmetro `CaminhoGold` e função `LerGold`;
  - 8 tabelas, entre elas `dim_adversario` no papel de adversário;
  - 9 relações 1:N com filtro numa só direção;
  - calendário marcado e 2 hierarquias;
  - medidas implícitas desativadas.
- Validação no Desktop: as contagens das 8 tabelas são iguais às da Gold, não há órfãos, e o total de pontos filtrado por temporada confere.
- O MCP não cria páginas nem visuais. As páginas serão feitas no Desktop ou nos arquivos PBIR.
- O cache de dados e o `.pbix` ficam fora do Git.

### 2026-12-09 — BI-002 e TEST-002: medidas DAX
- 41 medidas na tabela `_Medidas`, em 8 pastas: resultados, pontos, gols, mando e turno, intervalo, classificação (semiaditiva), forma e comparações. BLANK quando o indicador não se aplica.
- Validação DAX × SQL: o SQL de `sql/validation/` recalcula tudo a partir de `fato_partidas`.
  - Clube × temporada: 40 de 40 medidas conferem.
  - Também conferem a classificação por rodada (3.040 linhas), a forma móvel por data e a liga por mando.
- A validação encontrou 2 erros, já corrigidos:
  - as medidas de temporada anterior e da liga devolviam valor para clubes fora da temporada;
  - `Posição Compartilhada` usava `MAX` sobre uma coluna booleana.

### 2026-12-09 — BI-003: tema e páginas do relatório
- Tema azul e branco e 6 páginas (67 visuais) escritos em PBIR, validados contra os esquemas JSON oficiais e conferidos no Power BI Desktop.
- Cada página tem segmentadores de Clube e Temporada sincronizados (padrão Cruzeiro, 2026) e rodapé com a fonte e o aviso de projeto não oficial.
- Conferência no Desktop: os valores batem com a validação DAX × SQL (inclusive os 38 jogos no total por situação no intervalo).
- Pendente: capturas de tela reais para a documentação.

### 2026-12-09 — BI-004: polimento visual P1
- Gold: coluna `situacao_intervalo` (Vencendo, Empatando, Perdendo) em `fato_desempenho_clube`, com teste escrito antes (51 testes passam).
- Modelo: tabela de apoio `Tempo de Jogo`, medidas Gols Marcados/Sofridos por Tempo e 5 títulos dinâmicos (pasta "9. Títulos"); 48 medidas no total.
- Validação × SQL: gols por tempo nas 4 temporadas, situação × resultado por clube e temporada (checksum igual) e os valores dos títulos (pior posição, turnos, reação).
- Páginas: eixo de posição invertido, linhas retas, sem subtítulos automáticos; Ataque e Defesa com gols por tempo; Capacidade de Reação com resultado final por situação no intervalo. 68 visuais, conferidos no Desktop.

### 2026-12-09 — Missão 03: excelência visual (BI-005)
- **Inspeção:** a árvore Git estava limpa (os PBIR do P1 já estavam no commit `adfb1f7`). Capturas reais "antes" das 6 páginas.
- **Gold:** colunas `resultado_nome`, `resultado_ordem` e `situacao_intervalo_ordem` (teste escrito antes). Ordenam a matriz de transição.
- **Modelo:** 9 medidas novas (pastas "9. Títulos" e "10. Destaques"), 57 no total; turno exibido como "1º turno".
- **Validação DAX × SQL** (`sql/validation/05_destaques_reacao.sql`):
  - sequências de vitórias, pior posição e matriz de transição conferem;
  - regressão de pontos, gols e posição também confere.
- **Relatório:**
  - tema v2 (`docs/design/sistema_visual.md`) e as 6 páginas refeitas, com 102 visuais;
  - navegação, barra de contexto dinâmica, texto alternativo e rótulos;
  - filtros testados no Desktop (Cruzeiro 2026, Bahia 2026, Bahia 2023).
- **Portabilidade:**
  - `CaminhoGold` versionado com valor genérico e filtro Git local que tira o caminho pessoal do índice;
  - teste falha se um caminho da pasta de usuário do Windows entrar no índice;
  - o caminho pessoal nunca chegou ao GitHub.
- **Avaliação visual:** 5,6 → 8,2 → 8,4. A meta de 8,5 não foi atingida; as pendências estão em `docs/design/sistema_visual.md`.
- **Ajustes v2.1:** medida `Posição em Destaque` (anotações, validada × SQL), dicas nos 13 visuais principais, rodapé de 11 pt, % sem decimais e paleta corrigida depois de medir o contraste (WCAG 2.x).
- **Gate 05:** continua em validação. Checklist em `docs/data_quality/conferencia_cbf.md`.
- **Testes:** 55 passam (`-m "not network"`); ruff e mypy sem erros.

### 2026-12-09 — Fechamento do Gate 06
- Aprovado pelo autor: modelo semântico, 41 medidas DAX validadas contra SQL, tema e 6 páginas conferidas no Power BI Desktop.
- O Gate 05 continua em validação até a conferência manual da classificação com a CBF.
