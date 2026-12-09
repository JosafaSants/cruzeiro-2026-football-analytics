# CLAUDE.md — Contexto permanente do projeto

## Identidade
- **Projeto:** Cruzeiro 2026 — Football Analytics · *Uma temporada através dos dados.*
- **Autor:** Josafá Barbosa dos Santos (portfólio profissional público em Dados & IA).
- **Natureza:** análise independente e **não oficial**; sem vínculo com o Cruzeiro Esporte Clube, CBF ou fontes de dados.
- **Idioma:** documentação em pt-BR; `README.en.md` espelha o README principal.

## Papéis
- Claude Code: execução técnica (engenharia, testes, documentação técnica).
- Josafá: aprovação de decisões e publicações. Estratégia editorial/carreira é conduzida fora deste repositório.

## Regras invioláveis
1. **Sem dados fictícios** em análises finais. Dados sintéticos só em `tests/fixtures/`, identificados como tais.
2. **Indicador sem fonte = "indisponível"**, nunca preenchido artificialmente.
3. **Correlação não é causalidade** — linguagem cuidadosa em análises e posts.
4. **Sem segredos no Git**: chaves só em `.env` (ignorado). Testes públicos não usam chaves nem rede (`-m "not network"`).
5. **Licenças**: dado público ≠ dado redistribuível. Bronze/Silver/Gold não são versionados até a licença ser confirmada.
6. **Não contornar** autenticação, paywalls ou limites de requisição. Sem serviços pagos/cloud com cobrança sem aprovação.
7. **Sem artefatos simulados do Power BI**: só versionar PBIP/TMDL efetivamente abertos e validados no Power BI Desktop.
8. **Aprovação explícita** antes de: push/publicação do repositório, tornar público, redistribuir dados, posts no LinkedIn, ações destrutivas, mudança de escopo.
9. Escudos, fotos e marcas: não usar sem verificar termos de uso.

## Escopo
- Brasileirão Série A 2026 (Cruzeiro como foco; demais clubes para comparação) + 2023–2025 para histórico.
- Partidas de 2026 apenas até a última rodada efetivamente disputada na data de atualização.
- Mineiro, Copa do Brasil e competições internacionais: fora do escopo atual.
- **Fontes (ADR 0003):** football-data.org (partidas 2023–2026), API-Football gratuita (estatísticas/eventos/jogadores 2023–2024), openfootball (validação). Em 2026, indicadores de estatísticas, eventos ou escalações = indisponíveis.

## Arquitetura (aprovada no Gate 03; pipelines no Gate 04)
Fontes públicas → ingestão Python (httpx + tenacity) → **Bronze** (bruto + linhagem) → **Silver** (Polars, Parquet tipado) → **Gold** (esquema estrela em SQL DuckDB, Parquet + `cruzeiro.duckdb`) → Power BI (PBIP/TMDL, Import; Gate 06 aprovado em 2026-12-09).
Modelo semântico: decisões em `docs/data_dictionary/gold.md` (seção "Revisão do modelo"). `fato_classificacao` é snapshot acumulado: nunca somar entre rodadas.
Licenças dos dados: ADR 0002 (matriz de permissões). A MIT do código não cobre os dados.

## Estrutura do código
- `src/cruzeiro_analytics/` — pacote Python (layout `src/`). Subpacotes: `ingestion`, `transformation`, `validation`, `analytics`, `utils` (criados conforme houver conteúdo real).
- `sql/{silver,gold,analytics}` — SQL DuckDB versionado.
- `powerbi/project/` — projeto PBIP (só definição, sem dados incorporados), medidas DAX documentadas, temas. Criado no Gate 06.
- `docs/` — arquitetura, dicionário, regras de negócio, metodologia, fontes, ADRs.
- `portfolio/` — rascunhos de LinkedIn/storytelling (nunca publicados automaticamente).

## Padrões
- Python ≥ 3.11, tipagem estrita (mypy), ruff, pytest. Logging JSON via `cruzeiro_analytics.utils.logging`.
- Config via `cruzeiro_analytics.config.get_settings()` (variáveis `CFA_*`).
- SQL: palavras-chave em maiúsculas, indentado, sem linhas em branco desnecessárias, CTEs nomeadas.
- Commits semânticos (`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`, `data:`).
- Toda atividade tem ID (SETUP-, DATA-, ENG-, MODEL-, BI-, TEST-, DOC-, BRAND-) rastreado em `BACKLOG.md`; status em `PROGRESS.md`.
- Status permitidos: Pendente · Em andamento · Em validação · Concluído · Bloqueado.
- Pragmatismo: nenhuma tecnologia entra sem justificativa registrada em ADR (`docs/decisions/`).

## Comandos executados pelo autor
Sempre que o autor precisar executar um comando, informar **o local de execução** (terminal e pasta absoluta)
e **o comando exato** em bloco pronto para copiar.

## Power BI MCP
Servidor oficial Microsoft "Power BI Authoring MCP" (`powerbi-authoring-local`), binário em
`%LOCALAPPDATA%\Programs\PowerBIAuthoringMCP\powerbi-modeling-mcp.exe --start`, escopo de usuário.
A EULA é aceita pelo autor no primeiro uso. Edições no modelo pedem confirmação (modo `--readwrite` padrão).
Conexão: "Connect to '<arquivo>' in Power BI Desktop" ou "Open semantic model from PBIP folder '<pasta definition>'".

## Comandos
```powershell
.\.venv\Scripts\Activate.ps1
python main.py check-env
python main.py silver; python main.py gold; python main.py analytics
pytest -m "not network"
ruff check .
mypy
```

## Gates
01 Repositório/ambiente/planejamento · 02 Fontes validadas · 03 EDA + arquitetura · 04 Pipelines · 05 Modelagem + indicadores · 06 Power BI · 07 Documentação/portfólio · 08 Publicação.
Não tomar decisões arquiteturais definitivas antes do Gate 02.

## Procedimento ao fim de cada etapa
Reportar: atividades concluídas, arquivos criados, testes executados, evidências, decisões, problemas, pendências, próxima etapa. Atualizar `PROGRESS.md`, `BACKLOG.md` e `CHANGELOG.md`.
