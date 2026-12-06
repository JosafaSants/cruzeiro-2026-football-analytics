# ADR 0003 — Fontes de dados (opção A: somente gratuitas)

- **Status:** Aceito (Gate 02)
- **Data:** 2026-12-06

## Contexto
A avaliação está em `docs/data_sources/source_evaluation.md`. Ela mostrou que:
- o football-data.org cobre 2023–2026 completas, mas só no nível de partida;
- a API-Football gratuita libera apenas as temporadas de 2022 a 2024;
- os datasets do GitHub não têm licença.

## Decisão
| Papel | Fonte | Temporadas |
|---|---|---|
| Partidas (espinha dorsal) | football-data.org | 2023–2026 |
| Artilharia e assistências agregadas | football-data.org (`/scorers`) | 2023–2026 |
| Estatísticas, eventos, escalações, jogadores | API-Football (plano gratuito) | 2023–2024 |
| Validação cruzada de placares | openfootball (CC0) | 2025–2026 |
| Conferência manual | CBF (sem armazenar nem publicar) | — |

Fontes descartadas: brasileirao-dataset e quintalinha-dados, por não terem licença e usarem coleta não oficial.

## Consequências
- Em 2026, os indicadores que dependem de estatísticas, eventos, escalações ou minutos são classificados como **indisponíveis**. Não haverá preenchimento artificial.
- As páginas "Inteligência Ofensiva", "Inteligência Defensiva" e "Jogadores" serão redesenhadas na Etapa 08 a partir dos dados disponíveis.
- Os dados das APIs não são versionados enquanto os termos de redistribuição não forem confirmados.
- Para 2025–2026, o plano pago da API-Football pode ser adicionado depois sem retrabalho, porque a ingestão é organizada por fonte e por temporada. Isso exige nova aprovação.
