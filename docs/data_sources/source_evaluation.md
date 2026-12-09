# Avaliação das fontes de dados (Etapa 02 / DATA-001…006)

- **Data da investigação:** 2026-12-06
- **Status:** concluída; decisão no ADR 0003 (opção A). Correções de 2026-12-09 (DOC-002): contagem do openfootball e xG, marcadas com *Correção*.
- **Evidências reproduzíveis:** `scripts/probe_sources.py` e `docs/data_sources/evidence/*.json`.
  Os arquivos de evidência guardam apenas metadados (contagens e nomes de campos), sem dados brutos.

## 1. Resumo executivo

1. **football-data.org** cobre 100% das partidas da Série A de 2023 a 2026 (4 × 380 jogos, todos `FINISHED`; a temporada 2026 terminou em 02/12).
   No plano gratuito, entrega apenas o **nível da partida**: placar final e do 1º tempo, rodada, data, árbitro (parcial) e estádio.
   **Não** entrega gols por jogador, escalações nem estatísticas.
2. **A API-Football gratuita só libera as temporadas de 2022 a 2024.** Em 2023 e 2024 a cobertura é completa: eventos, escalações e estatísticas de partida e de jogador.
   **Em 2025 e 2026 o acesso é bloqueado** com a mensagem `Free plans do not have access to this season`.
   Portanto, as estatísticas detalhadas de 2026 não estão disponíveis em nenhuma fonte gratuita com termos claros.
3. Os dois datasets do GitHub (**brasileirao-dataset** e **quintalinha-dados**) **não têm licença** e obtêm 2024–2026 de endpoints não oficiais do Sofascore e da ESPN.
   **Não são recomendados** para ingestão.
4. **openfootball** (CC0, domínio público) serve para validar placares de forma cruzada. *Correção:* os arquivos listam os 380 jogos de cada temporada, mas nem todos têm placar. Em 2025, 353 jogos têm placar final e do intervalo, e 27 só o final. Em 2026 (extração de 06/12), 261 têm final e intervalo, 16 só o final e 103 nenhum placar. A Silver compara só os jogos com os dois placares: 353 em 2025 e 261 em 2026.
5. Os **termos da CBF** proíbem reprodução e distribuição. A CBF serve apenas como referência manual de conferência, sem armazenar nem publicar seus dados.

## 2. Matriz comparativa

| Critério | football-data.org | API-Football | brasileirao-dataset | quintalinha-dados | openfootball | CBF |
|---|---|---|---|---|---|---|
| Tipo | API REST oficial | API REST oficial | Repositório GitHub | Repositório GitHub | Repositório GitHub | Site institucional |
| Autenticação | Token gratuito | Chave gratuita | Não | Não | Não | Não |
| Testado | ✅ | ✅ | ✅ (metadados) | ✅ (estrutura) | ✅ | Termos lidos |
| Série A 2023 | 380/380 | 380/380 | Sim | Desde 2012 (histórico) | Só `.txt` (repo `brazil`) | — |
| Série A 2024 | 380/380 | 380/380 | Sim | Sim | Só `.txt` | — |
| Série A 2025 | 380/380 | ❌ bloqueada no plano gratuito | Sim | Sim | 380/380 com placar final (353 com intervalo) | — |
| Série A 2026 | **380/380** (encerrada) | ❌ bloqueada no plano gratuito | Sim | 380/380 | **277/380** com placar final (261 com intervalo) | — |
| Placar final / 1º tempo | ✅ / ✅ | ✅ / ✅ (2023–2024) | ✅ / — | ✅ / ✅ | ✅ / ✅ | ✅ |
| Árbitro | Parcial (2023 e 2026) | ✅ (2023–2024) | — | ✅ | — | ✅ (súmulas) |
| Estádio | ✅ (detalhe da partida) | ✅ (2023–2024) | ✅ | ✅ | — | ✅ |
| Gols por jogador / minuto | ❌ (só artilharia agregada) | ✅ eventos (2023–2024) | ✅ | ✅ | — | ✅ (súmulas) |
| Assistências | Agregadas (`/scorers`) | ✅ (2023–2024) | — | — | — | — |
| Cartões | ❌ | ✅ (2023–2024) | ✅ | ✅ | — | ✅ |
| Escalações / formação | ❌ | ✅ (2023–2024) | ✅ (2024+) | ✅ | — | ✅ |
| Finalizações / posse | ❌ | ✅ (2023–2024) | ✅ | ✅ | — | — |
| xG | ❌ | *Correção:* ✅ `expected_goals` nas estatísticas da partida (2023; 2024 ainda não baixado) | ❌ | ❌ | ❌ | ❌ |
| Técnicos | ❌ | ✅ (endpoint `coachs`) | ✅ | — | — | — |
| Limite de uso | 10 req/min (observado no cabeçalho) | 100 req/dia e 10 req/min (observado no cabeçalho) | — | — | — | — |
| Origem dos dados | Própria | Própria | Adão Duque (2003–2023) + **API não oficial do Sofascore** (2024+) | openfootball + **ESPN** + football-data.co.uk | Comunidade | Oficial |
| Licença | Termos não localizados (`/terms` → 404) | Termos inacessíveis (403) | **Nenhuma** | **Nenhuma** | **CC0-1.0** | **Reprodução proibida** |
| Redistribuição no GitHub | ❓ Não confirmada | ❓ Não confirmada | ❌ | ❌ | ✅ | ❌ |
| Atualização | Contínua | Contínua | A cada 12 h (Actions) | A cada 3 h | Irregular | Contínua |

Legenda: ✅ disponível · ❌ indisponível · ⏳ pendente de teste · ❓ não confirmado · — não se aplica ou não encontrado.

## 3. Evidências dos testes

### football-data.org (`evidence/football-data.json`)
- `GET /v4/competitions/BSA` → 200. Temporadas de 2017 a 2026 disponíveis; temporada atual de 28/01/2026 a 02/12/2026, rodada 38.
- `GET /v4/competitions/BSA/matches?season=2023…2026` → 200 nas quatro temporadas: 380 partidas, todas `FINISHED`, 38 do Cruzeiro em cada uma.
- Campos da partida: `id, utcDate, status, matchday, stage, homeTeam, awayTeam, score{fullTime, halfTime, winner, duration}, referees, odds, lastUpdated`.
- `GET /v4/matches/{id}` adiciona `venue`, mas não traz `goals`, `lineup` nem `statistics` no plano gratuito.
- `GET /v4/competitions/BSA/scorers?season=2025` → 200, com `goals, assists, penalties, playedMatches` por jogador (agregado da temporada).
- **Limite de requisições observado:** cabeçalho `x-requests-available-minute`. Exceder o limite devolveu `429 "You reached your request limit"`. O script passou a espaçar as chamadas em 6,5 s.

### API-Football (`evidence/api-football.json`)
- `GET /status` → plano `Free`, limite de 100 requisições por dia.
- `GET /leagues?id=71` (Serie A) → cobertura declarada para 2023–2026: `events, lineups, statistics_fixtures, statistics_players, players, top_scorers, top_assists, top_cards, standings`.
- `GET /fixtures?league=71&season=2023` e `season=2024` → 380 jogos `FT` em cada uma, 38 do Cruzeiro.
- `season=2025` e `season=2026` → `errors.plan: "Free plans do not have access to this season, try from 2022 to 2024."`
- Cabeçalhos observados: `x-ratelimit-limit: 10` (por minuto) e `x-ratelimit-requests-limit: 100` (por dia). A sonda consumiu 5 requisições.

### brasileirao-dataset (leeofernandes1980)
- 195 arquivos: CSVs históricos, data lake bronze/silver/gold e dashboard em Next.js. Último *push* em 06/12/2026.
- O README declara como fonte de 2024–2026 a "API pública do Sofascore". Na prática são endpoints não documentados, que o próprio workflow registra sendo bloqueados com 403.
- O repositório não tem licença, e o dataset original de 2003–2023 (adaoduque/Brasileirao_Dataset) também não.

### quintalinha-dados (duducoliveira)
- `brasileirao.json` (2026: 380 jogos `played`, com eventos e estatísticas), `partidas.json` (380 fichas com escalações, árbitro e público, vindas da ESPN) e `historico.json` (desde 2012).
- O repositório não tem licença. O README diz que "Escudos e nomes são marcas dos respectivos clubes".
- O README aponta como fontes openfootball, ESPN e football-data.co.uk.

### openfootball (football.json / brazil)
- Licença CC0-1.0.
- `2025/br.1.json`: 380 jogos, 353 com placar final e do 1º tempo e 27 só com o final. `2026/br.1.json`: 380 jogos listados, 277 com placar (261 com o do 1º tempo); na extração, o último jogo do Cruzeiro com placar era da 28ª rodada.
- 2023 e 2024 existem apenas como texto (`openfootball/brazil/2023_br1.txt`, `2024_br1.txt`).

### CBF
- `robots.txt` → 404.
- [Termos de uso](https://www.cbf.com.br/termos-de-uso) (versão 1.0, 15/07/2022), seção 6: proíbem cópia, reprodução, publicação e distribuição de conteúdo, com ou sem fins comerciais, sem autorização específica.

## 4. Limitações e riscos
- **Termos do football-data.org e da API-Football não confirmados.** Até a confirmação, os dados obtidos dessas APIs ficam apenas localmente (`data/` está no `.gitignore`).
  O repositório publica código e o pipeline que reproduz a coleta.
- **2026 só no nível de partida** em fontes gratuitas e com termos claros. Ficam **indisponíveis para 2026**:
  - finalizações e posse;
  - gols por minuto, cartões e escalações;
  - minutos jogados e métricas por 90 minutos.
  Esses indicadores existem para 2023 e 2024 (API-Football gratuita).
- **xG**: *Correção:* a API-Football gratuita traz `expected_goals` nas estatísticas da partida em 2023, conferido no EDA (`docs/data_quality/initial_report.md`), e em 2024 se espera o mesmo. Hoje há xG em 22 dos 38 jogos do Cruzeiro em 2023. Em 2025–2026 o xG é indisponível.
- Os nomes de clubes variam entre fontes (ex.: "Cruzeiro EC" × "Cruzeiro"). A Silver precisará de uma tabela de mapeamento testada.

## 5. O que 2026 permite analisar com o nível de partida
Placar final, placar do 1º tempo, rodada, data, mandante e visitante sustentam:
- desempenho geral, pontos, aproveitamento, saldo de gols e jogos sem sofrer gols;
- classificação reconstruída rodada a rodada, com critérios de desempate;
- forma recente, sequências de resultados, melhores e piores períodos, 1º × 2º turno;
- mando de campo comparado à média da liga;
- viradas a partir do placar do intervalo (não "após sofrer o primeiro gol", que exige eventos);
- desempenho por faixa de adversário (posição na tabela) e por dias de descanso (datas dos jogos);
- comparação com 2023, 2024 e 2025;
- artilharia e assistências agregadas da temporada (`/scorers` do football-data.org).

## 6. Decisão necessária (Gate 02)
| Opção | O que entrega | Custo | Risco |
|---|---|---|---|
| **A. Somente fontes gratuitas** | 2026 no nível de partida + análises da seção 5; estatísticas detalhadas apenas em 2023–2024 | Zero | Páginas "Ofensiva", "Defensiva" e "Jogadores" de 2026 ficam limitadas |
| **B. Plano pago da API-Football por 1 mês** | Estatísticas, eventos, escalações e jogadores de 2025–2026 | Mensalidade a confirmar no site (exige sua aprovação) | Termos de redistribuição ainda não confirmados |
| C. Datasets sem licença (Sofascore/ESPN) | Estatísticas de 2026 | Zero | **Não recomendado**: sem licença e coleta não oficial |

## 7. Recomendação técnica
| Papel | Fonte |
|---|---|
| **Espinha dorsal (partidas 2023–2026)** | football-data.org |
| **Estatísticas detalhadas** | API-Football: 2023–2024 no plano gratuito; 2025–2026 somente com a opção B |
| **Validação cruzada de placares** | openfootball (CC0), que pode ser versionada como fixture de teste |
| **Conferência manual pontual** | CBF, sem armazenar nem publicar |
| **Descartadas** | brasileirao-dataset, quintalinha-dados |

Recomendação: **opção A**. Ela cumpre a regra "sem dados fictícios e sem fontes duvidosas", e a limitação vira conteúdo honesto para o LinkedIn ("o que dá para descobrir só com placares").
A opção B pode ser adotada depois sem retrabalho, porque o pipeline será por fonte e por temporada.
