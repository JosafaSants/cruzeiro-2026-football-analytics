# Dicionário de dados preliminar — Bronze

Toda a Bronze usa o mesmo envelope: `{"_meta": {...}, "data": <resposta crua>}`.
O caminho de cada arquivo é `bronze/<fonte>/<entidade>/season=<ano>/<sha256[:16]>.json`.

## Envelope `_meta` (linhagem)
| Campo | Tipo | Descrição |
|---|---|---|
| `source` | texto | `football_data`, `api_football` ou `openfootball` |
| `entity` | texto | Entidade da fonte (ex.: `matches`, `fixtures`, `fixture_details`) |
| `season` | inteiro | Temporada |
| `request` | objeto | Caminho e parâmetros da requisição |
| `extracted_at_utc` | timestamp ISO | Data e hora UTC da extração |
| `run_id` | texto | Identificador da execução |
| `sha256` | texto | Hash do conteúdo, que garante a idempotência |

## football_data / matches (`data.matches[]`)
| Campo | Tipo | Chave | Observação |
|---|---|---|---|
| `id` | inteiro | **PK** | Único por temporada (verificado) |
| `utcDate` | timestamp UTC | | Data e hora oficiais |
| `status` | texto | | 100% `FINISHED` |
| `matchday` | inteiro | | Rodada (1–38) |
| `homeTeam.id` / `.name` / `.shortName` / `.tla` | inteiro / texto | FK clube | Chave do futuro `dim_clube` |
| `awayTeam.*` | | FK clube | Idem |
| `score.fullTime.home` / `.away` | inteiro | | 0 nulos |
| `score.halfTime.home` / `.away` | inteiro | | 0 nulos |
| `score.winner` | texto | | `HOME_TEAM`, `AWAY_TEAM` ou `DRAW` |
| `referees[]` | lista | | **Cobertura irregular** (ver relatório de qualidade) |

## football_data / scorers (`data.scorers[]`)
| Campo | Tipo | Observação |
|---|---|---|
| `player.id`, `player.name` | inteiro, texto | Jogador |
| `team.id`, `team.name` | inteiro, texto | Clube |
| `goals`, `assists`, `penalties` | inteiro | Agregados da temporada; `assists` e `penalties` podem ser nulos |
| `playedMatches` | inteiro | Jogos disputados |

## api_football / fixtures (`data.response[]`)
| Campo | Tipo | Chave | Observação |
|---|---|---|---|
| `fixture.id` | inteiro | **PK** | |
| `fixture.date` | timestamp com fuso | | 6 divergências de horário em relação ao football-data.org (2023) |
| `fixture.referee` | texto | | |
| `fixture.venue.id` / `.name` / `.city` | | FK estádio | |
| `fixture.status.short` | texto | | `FT` |
| `league.round` | texto | | Ex.: `Regular Season - 12` |
| `teams.home` / `.away` (`id`, `name`) | | FK clube | Mapeado para o football-data.org por pareamento |
| `goals.home` / `.away`, `score.halftime.*` | inteiro | | 0 divergências em relação ao football-data.org |

## api_football / fixture_details (`data.response[0]`, só jogos do Cruzeiro)
Contém os mesmos campos de `fixtures`, mais:

| Bloco | Conteúdo |
|---|---|
| `events[]` | `time.elapsed`, `time.extra`, `team`, `player`, `assist`, `type` (observados: Goal, Card, subst), `detail` |
| `lineups[]` | `formation`, `coach`, `startXI[]`, `substitutes[]` |
| `statistics[]` | Por clube, 17 tipos, entre eles: Total Shots, Shots on Goal, Ball Possession, Passes %, Corner Kicks, Fouls, cartões e `expected_goals` |
| `players[]` | Por jogador e jogo: `games` (minutes, rating, position, substitute, captain), `shots`, `goals` (total, assists, conceded, saves), `passes`, `tackles`, `duels`, `dribbles`, `fouls`, `cards`, `penalty` |

## openfootball / matches (`data.matches[]`)
| Campo | Tipo | Observação |
|---|---|---|
| `round` | texto | Ex.: `Matchday 12` |
| `date`, `time` | texto | Data e horário locais |
| `team1`, `team2` | texto | Mandante e visitante |
| `score.ft[2]`, `score.ht[2]` | inteiro | Ausentes em jogos sem resultado. Uso exclusivo para validação |
