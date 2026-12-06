# ADR 0004 — Armazenamento: Parquet + DuckDB, sem Delta Lake

- **Status:** Proposto (Gate 03)
- **Data:** 2026-12-06

## Contexto
O projeto é local, tem pouco volume (cerca de 1.520 partidas e 76 jogos detalhados) e o Power BI será o consumidor final.
Avaliamos se o Delta Lake agrega valor real.

## Decisão
- **Bronze:** JSON cru com envelope de linhagem. Preserva a resposta exata da fonte.
- **Silver e Gold:** Parquet, reconstruídos por completo a cada execução.
- **DuckDB:** motor SQL da Gold e das consultas de validação das medidas DAX (`cruzeiro.duckdb`).
- **Delta Lake: não adotado.**

## Justificativa
| Recurso do Delta Lake | Necessidade neste projeto |
|---|---|
| Transações ACID e escrita concorrente | Não há: um único processo local |
| *Time travel* para reprocessamento | A Bronze imutável e a reconstrução completa já cobrem |
| *Merge*/*upsert* incremental | Desnecessário: a reconstrução completa leva segundos |
| Leitura pelo Power BI Desktop | O Power BI lê Parquet nativamente; Delta local exigiria passo extra |

Adotar o Delta Lake acrescentaria uma dependência e uma camada de complexidade sem benefício mensurável. Isso contraria a diretriz de não inflar o portfólio.

## Consequências
- Se o projeto migrar para a nuvem (Fabric/Databricks), a Silver e a Gold podem ser convertidas para Delta sem mudar a modelagem.
