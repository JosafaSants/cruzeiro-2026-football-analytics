# Dicionário de dados — Gold (MODEL-001)

- **Gerado por:** `python main.py gold` (SQL em `sql/gold/`). Arquitetura: `docs/architecture/overview.md`.
- **Saída:** um Parquet por tabela em `data/gold/` e as mesmas tabelas em `data/gold/cruzeiro.duckdb`.
- **Volumes:** referentes à execução de 2026-12-07, com a API-Football em 22 de 76 jogos do Cruzeiro detalhados.
- **Convenções:**
  - inteiros em `BIGINT`;
  - datas locais no fuso `America/Sao_Paulo`;
  - **nulo = indisponível na fonte**, nunca zero.

## Relacionamentos (esquema estrela)

```mermaid
erDiagram
    dim_temporada ||--o{ dim_rodada : temporada
    dim_rodada ||--o{ fato_partidas : rodada_id
    dim_rodada ||--o{ fato_desempenho_clube : rodada_id
    dim_rodada ||--o{ fato_classificacao : rodada_id
    dim_rodada ||--o{ fato_eventos : rodada_id
    dim_rodada ||--o{ fato_desempenho_jogador : rodada_id
    dim_calendario ||--o{ fato_partidas : data
    dim_calendario ||--o{ fato_desempenho_clube : data
    dim_clube ||--o{ fato_desempenho_clube : clube_id
    dim_clube ||--o{ fato_classificacao : clube_id
    dim_clube ||--o{ fato_partidas : "mandante_id / visitante_id"
    dim_clube ||--o{ fato_eventos : clube_id
    dim_clube ||--o{ fato_desempenho_jogador : clube_id
    dim_jogador ||--o{ fato_eventos : jogador_af_id
    dim_jogador ||--o{ fato_desempenho_jogador : jogador_af_id
```

- **Relações ativas no Power BI:** use `fato_desempenho_clube.clube_id` e `fato_classificacao.clube_id` como relações ativas com `dim_clube`.
- **Papéis de clube em `fato_partidas`:** `mandante_id`, `visitante_id` e `fato_desempenho_clube.adversario_id` são papéis de `dim_clube`, ligados por relações inativas ou por cópias da dimensão.

## Dimensões

### dim_temporada — 4 linhas · chave `temporada`
| Coluna | Tipo | Descrição |
|---|---|---|
| temporada | BIGINT | Ano da temporada (2023–2026) |
| data_inicio, data_fim | DATE | Data local do primeiro e do último jogo |
| rodadas | BIGINT | Rodadas distintas |
| partidas, partidas_encerradas | BIGINT | Total de jogos e jogos com status `FINISHED` |

### dim_rodada — 152 linhas · chave `rodada_id`
| Coluna | Tipo | Descrição |
|---|---|---|
| rodada_id | BIGINT | `temporada × 100 + rodada` (ex.: 202638) |
| temporada, rodada | BIGINT | Temporada e número da rodada (1–38) |
| data_inicio, data_fim | DATE | Primeiro e último jogo da rodada; jogos remarcados alongam `data_fim` |
| partidas | BIGINT | Jogos da rodada (10) |

### dim_calendario — 1.461 linhas · chave `data`
Calendário contínuo de 01/01/2023 a 31/12/2026, para marcar como tabela de datas no Power BI.

| Coluna | Tipo | Descrição |
|---|---|---|
| data | DATE | Dia |
| ano, trimestre, mes, dia | BIGINT | Partes da data |
| nome_mes | VARCHAR | janeiro … dezembro |
| dia_semana | BIGINT | ISO: 1 = segunda … 7 = domingo |
| nome_dia_semana | VARCHAR | segunda-feira … domingo |
| fim_de_semana | BOOLEAN | Sábado ou domingo |

### dim_clube — 29 linhas · chave `clube_id`
| Coluna | Tipo | Descrição |
|---|---|---|
| clube_id | BIGINT | Id do football-data.org (chave do projeto) |
| nome, nome_curto, sigla | VARCHAR | Como no football-data.org, na temporada mais recente do clube |
| eh_cruzeiro | BOOLEAN | Verdadeiro só para o Cruzeiro (teste garante exatamente 1) |

### dim_jogador — 506 linhas · chave `jogador_af_id`
Só jogadores dos jogos do Cruzeiro detalhados pela API-Football (2023–2024), dos dois clubes em campo.

| Coluna | Tipo | Descrição |
|---|---|---|
| jogador_af_id | BIGINT | Id da API-Football. Jogadores sem cadastro na fonte (id 0) ficam de fora e aparecem nos fatos com id nulo |
| nome | VARCHAR | Nome no jogo mais recente |

## Fatos

### fato_partidas — 1.520 linhas · chave `partida_id`
| Coluna | Tipo | Descrição |
|---|---|---|
| partida_id | BIGINT | Id do football-data.org |
| temporada, rodada_id | BIGINT | Temporada e rodada (→ `dim_rodada`) |
| data | DATE | Data local (→ `dim_calendario`) |
| data_hora_utc | TIMESTAMPTZ | Início em UTC |
| data_hora_local | TIMESTAMP | Início no horário de Brasília |
| status | VARCHAR | Status no football-data.org (`FINISHED` = encerrado) |
| mandante_id, visitante_id | BIGINT | Clubes (→ `dim_clube`) |
| gols_mandante, gols_visitante | BIGINT | Placar final |
| gols_mandante_intervalo, gols_visitante_intervalo | BIGINT | Placar do 1º tempo |
| resultado | VARCHAR | `Mandante`, `Empate` ou `Visitante` |
| af_partida_id | BIGINT | Id do mesmo jogo na API-Football (2023; nulo nas demais temporadas) |

### fato_desempenho_clube — 3.040 linhas · chave `partida_id` × `clube_id`
2 linhas por jogo encerrado, uma para cada clube.

| Coluna | Tipo | Descrição |
|---|---|---|
| partida_id, temporada, rodada_id, data | — | Como em `fato_partidas` |
| mando | VARCHAR | `Mandante` ou `Visitante` |
| clube_id, adversario_id | BIGINT | Clube da linha e adversário (→ `dim_clube`) |
| gols_pro, gols_contra | BIGINT | Placar final do ponto de vista do clube |
| gols_pro_intervalo, gols_contra_intervalo | BIGINT | Placar do 1º tempo do ponto de vista do clube |
| resultado | VARCHAR | `V`, `E` ou `D` |
| pontos | INTEGER | 3, 1 ou 0 |

### fato_classificacao — 3.040 linhas · chave `rodada_id` × `clube_id`
Tabela de cada rodada, acumulada pelo número da rodada. Regra completa em `docs/business_rules/classificacao.md`.

| Coluna | Tipo | Descrição |
|---|---|---|
| rodada_id, temporada, rodada | BIGINT | Rodada da tabela |
| clube_id | BIGINT | Clube (→ `dim_clube`) |
| posicao | BIGINT | Posição após os critérios com fonte (empate sem fonte = posição repetida) |
| jogos, pontos, vitorias, empates, derrotas | BIGINT | Acumulados até a rodada |
| gols_pro, gols_contra, saldo | BIGINT | Acumulados até a rodada |
| aproveitamento | DOUBLE | `pontos / (3 × jogos)`, de 0 a 1 |
| pontos_confronto_direto | BIGINT | Pontos contra o outro clube empatado, só em empate de exatamente 2 clubes; nulo nos demais casos |
| desempate_indisponivel | BOOLEAN | Empate que só cartões ou sorteio resolveriam |

### fato_eventos — 394 linhas · chave `af_partida_id` × `sequencia`
Eventos dos jogos do Cruzeiro detalhados pela API-Football (2023–2024).

| Coluna | Tipo | Descrição |
|---|---|---|
| partida_id, af_partida_id, temporada, rodada_id, data | — | Jogo |
| sequencia | BIGINT | Ordem do evento no jogo, como na fonte |
| minuto, acrescimo | BIGINT | Minuto do evento e acréscimo |
| clube_id | BIGINT | Clube do evento (→ `dim_clube`) |
| jogador_af_id, assistencia_af_id | BIGINT | Jogador e autor da assistência (→ `dim_jogador`) |
| tipo | VARCHAR | `Goal`, `Card`, `subst`, `Var` (valores da fonte) |
| detalhe | VARCHAR | Ex.: `Normal Goal`, `Own Goal`, `Penalty`, `Missed Penalty`, `Yellow Card` |
| comentario | VARCHAR | Texto livre da fonte (ex.: `Foul`) |

Um gol conta no placar quando `tipo = 'Goal'` e `detalhe <> 'Missed Penalty'`. Num gol contra (`Own Goal`), `clube_id` é o clube **beneficiado** e `jogador_af_id` é o jogador do adversário que marcou (conferido no jogo 432331).

### fato_desempenho_jogador — 1.009 linhas · chave `af_partida_id` × `clube_id` × `numero`
Estatísticas por jogador e partida nos jogos do Cruzeiro detalhados pela API-Football (2023–2024). Nulo = a fonte não informou.

| Coluna | Tipo | Descrição |
|---|---|---|
| partida_id, af_partida_id, temporada, rodada_id, data | — | Jogo |
| clube_id, jogador_af_id | BIGINT | Clube e jogador |
| titular | BOOLEAN | Na escalação inicial (nulo se o jogador não está na escalação da fonte) |
| numero, posicao | — | Camisa e posição (`G`, `D`, `M`, `F`) |
| minutos | BIGINT | Minutos jogados |
| nota | DOUBLE | Nota (rating) atribuída pela API-Football |
| capitao, reserva | BOOLEAN | Capitão; começou no banco |
| finalizacoes, finalizacoes_no_alvo | BIGINT | Chutes e chutes no gol |
| gols, assistencias | BIGINT | Gols e assistências |
| gols_sofridos, defesas | BIGINT | Para goleiros |
| passes, passes_decisivos | BIGINT | Passes e passes que geraram finalização |
| passes_certos | BIGINT | Passes certos. A fonte chama o campo de `accuracy`, mas ele traz uma contagem, não um percentual |
| desarmes, bloqueios, interceptacoes | BIGINT | Ações defensivas |
| duelos, duelos_ganhos | BIGINT | Duelos disputados e vencidos |
| dribles_tentados, dribles_certos, dribles_sofridos | BIGINT | Dribles |
| faltas_sofridas, faltas_cometidas | BIGINT | Faltas |
| impedimentos | BIGINT | Impedimentos |
| cartoes_amarelos, cartoes_vermelhos | BIGINT | Cartões |
| penaltis_sofridos, penaltis_cometidos, penaltis_convertidos, penaltis_perdidos, penaltis_defendidos | BIGINT | Pênaltis |

## Indisponível na Gold
| Informação | Motivo | Onde existe |
|---|---|---|
| Árbitro e estádio | Sem fonte para a liga inteira (`docs/data_quality/initial_report.md`) | `silver.af_partidas` (API-Football 2023) |
| Estatísticas de clube (xG, posse, finalizações) | Só jogos do Cruzeiro detalhados | `silver.af_estatisticas_clube` |
| Cartões da liga (critérios 5 e 6 de desempate) | Sem fonte | — |
| Estatísticas, eventos e escalações de 2025–2026 | Plano gratuito da API-Football cobre só até 2024 (ADR 0003) | — |
