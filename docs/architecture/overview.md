# Arquitetura de dados (proposta para o Gate 03)

Base: as fontes aprovadas no ADR 0003 e os achados do `docs/data_quality/initial_report.md`.

## Fluxo

```mermaid
flowchart LR
    subgraph Fontes
        FD[football-data.org<br/>partidas 2023–2026]
        AF[API-Football<br/>jogos do Cruzeiro 2023–2024]
        OF[openfootball<br/>validação 2025–2026]
    end
    FD & AF & OF -->|main.py ingest<br/>httpx · retry · cota| B[(Bronze<br/>JSON cru + _meta)]
    B -->|main.py silver<br/>Polars| S[(Silver<br/>Parquet tipado)]
    S -->|main.py gold<br/>SQL DuckDB| G[(Gold<br/>estrela em Parquet<br/>+ cruzeiro.duckdb)]
    G -->|Import de Parquet| PBI[Power BI<br/>PBIP · TMDL · DAX]
    G -.->|SQL de referência| T[Testes DAX × SQL]
```

## Camadas

| Camada | Formato | Conteúdo | Carga | Idempotência |
|---|---|---|---|---|
| Bronze | JSON (envelope `_meta` + resposta crua) | 1 arquivo por requisição | Incremental: só o que falta | Nome do arquivo = hash do conteúdo; retomada por id |
| Silver | Parquet, 1 arquivo por tabela | Tipado, deduplicado, nomes mapeados | Reconstrução completa a partir da Bronze | Sobrescrita atômica, mesmo resultado a cada execução |
| Gold | Parquet + `cruzeiro.duckdb` | Dimensões e fatos (esquema estrela) | Reconstrução completa a partir da Silver | Idem |

**Por que reconstruir Silver e Gold por completo:** o volume é de cerca de 1.520 partidas e 76 jogos detalhados, e a reconstrução leva segundos.
A carga incremental só traz ganho na Bronze, onde há cota de API.

## Silver (tabelas previstas)

| Tabela | Grão | Origem |
|---|---|---|
| `partidas` | 1 linha por partida | football-data.org `matches` |
| `clubes` | 1 linha por clube | football-data.org (id) + mapeamento de nomes |
| `clube_nome_fonte` | 1 linha por clube × fonte | Pareamento de partidas entre as fontes (EDA) |
| `artilharia` | 1 linha por jogador × temporada | football-data.org `scorers` |
| `af_partidas` | 1 linha por partida | API-Football `fixtures` (2023–2024) |
| `af_eventos` | 1 linha por evento | API-Football `fixture_details.events` |
| `af_escalacoes` | 1 linha por jogador × partida | `fixture_details.lineups` |
| `af_estatisticas_clube` | 1 linha por clube × partida × estatística (formato longo) | `fixture_details.statistics` (inclui xG) |
| `af_estatisticas_jogador` | 1 linha por jogador × partida | `fixture_details.players` |
| `qualidade_alertas` | 1 linha por divergência | Reconciliação entre fontes (horário, placar) |

Toda tabela da Silver carrega a coluna `_source_file` (arquivo da Bronze) e a coluna `_run_id`, para manter a linhagem.
Em `clube_nome_fonte` e `qualidade_alertas`, `_source_file` aponta para o arquivo da fonte comparada com o football-data.org.
Nas tabelas de jogadores da API-Football, a chave usa o número da camisa: a fonte às vezes traz id 0 (sem cadastro), que vira nulo.

## Gold (MODEL-001)
SQL DuckDB em `sql/gold/` (executado em ordem por `python main.py gold`). Saída: um Parquet por tabela em `data/gold/` e as mesmas tabelas em `cruzeiro.duckdb`.

| Tabela | Grão / chave | Observação |
|---|---|---|
| `dim_temporada` | `temporada` | Datas, rodadas e partidas por temporada |
| `dim_rodada` | `rodada_id` = temporada × 100 + rodada | Datas de início e fim da rodada |
| `dim_calendario` | `data` | Contínuo, de 1º/jan da 1ª temporada a 31/dez da última, nomes em pt-BR |
| `dim_clube` | `clube_id` (football-data.org) | Papéis: mandante, visitante, adversário; `eh_cruzeiro` |
| `dim_jogador` | `jogador_af_id` | Só jogos do Cruzeiro detalhados (2023–2024) |
| `fato_partidas` | `partida_id` | Datas em UTC e em horário de Brasília; `af_partida_id` quando houver |
| `fato_desempenho_clube` | `partida_id` × `clube_id` | 2 linhas por jogo encerrado; pontos e resultado (V/E/D) |
| `fato_classificacao` | `rodada_id` × `clube_id` | Regra em `docs/business_rules/classificacao.md` |
| `fato_eventos` | `af_partida_id` × `sequencia` | Jogos do Cruzeiro detalhados (2023–2024) |
| `fato_desempenho_jogador` | `af_partida_id` × `clube_id` × `numero` | Idem; `titular` vem da escalação |

- Datas locais usam `America/Sao_Paulo`. Somatórios são `BIGINT` (sem `HUGEINT`, que o Power BI não lê bem).
- Não há `dim_estadio` nem `dim_arbitro`: os campos estão indisponíveis na liga. Para os jogos da API-Football eles seguem em `silver.af_partidas`.
- Estatísticas de clube da API-Football (xG, posse etc.) ficam por ora só na Silver (`af_estatisticas_clube`).

## Execução e observabilidade
- CLI única: `python main.py ingest | silver | gold`.
- Logs em JSON com `run_id`, caminho e status de cada requisição.
- Registro de execuções em `data/_runs.jsonl`: início, fim, etapa, arquivos lidos e gravados, contagem de linhas.
- Testes de dados (unicidade, nulos, relacionamentos, placares, pontuação) rodam ao final de `silver` e de `gold`, e a etapa falha se algum teste falhar.

## Consumo pelo Power BI
O Power BI lê os Parquet da Gold por Import, com o conector nativo de Parquet.
O DuckDB fica para as consultas SQL de validação das medidas DAX. Assim não é preciso instalar driver ODBC.
