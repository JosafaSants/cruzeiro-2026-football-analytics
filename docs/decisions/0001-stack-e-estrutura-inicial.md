# ADR 0001 — Stack e estrutura inicial

- **Status:** Aceito (Gate 01). O item 7 foi decidido no ADR 0004: Parquet + DuckDB, sem Delta Lake.
- **Data:** 2026-12-06

## Contexto
O projeto precisa ser local, gratuito, reproduzível e demonstrar engenharia de dados sem complexidade artificial.

## Decisão
1. **Python 3.12** (mínimo 3.11) com layout `src/` e pacote único `cruzeiro_analytics`, com subpacotes
   `ingestion`, `transformation`, `validation`, `analytics` e `utils`. O layout `src/` evita importações
   acidentais do diretório de trabalho e permite `pip install -e .`; diverge levemente da estrutura de
   referência (`src/ingestion/...` direto) por isso.
2. **pyproject.toml** como fonte única de dependências; `requirements.lock.txt` registra as versões exatas
   do ambiente validado.
3. **Configuração** por variáveis de ambiente (`pydantic-settings`), segredos como `SecretStr`.
4. **Logging JSON** com a biblioteca padrão (sem dependência extra).
5. **Qualidade:** ruff + mypy estrito + pytest; CI no GitHub Actions sem rede e sem chaves.
6. **Diretórios só com conteúdo real:** `sql/`, `powerbi/`, `notebooks/`, `portfolio/` serão criados na etapa
   em que receberem artefatos. As camadas `data/*` existem com README explicativo e conteúdo ignorado pelo Git.
7. **Processamento:** Polars + DuckDB + Parquet (decisão preliminar; Delta Lake será avaliado no Gate 03 e
   só adotado se houver ganho concreto, como *time travel* para reprocessamento).

## Consequências
- Ambiente reproduzível com `pip install -e ".[dev]"`.
- Escolhas de fonte e arquitetura definitiva ficam para os Gates 02 e 03.
