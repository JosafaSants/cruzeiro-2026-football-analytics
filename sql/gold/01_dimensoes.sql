-- Gold (MODEL-001): dimensões. Lê as views do esquema silver criadas por transformation/gold.py.
CREATE OR REPLACE TABLE dim_temporada AS
SELECT
    temporada,
    CAST(MIN(timezone('America/Sao_Paulo', data_hora_utc)) AS DATE) AS data_inicio,
    CAST(MAX(timezone('America/Sao_Paulo', data_hora_utc)) AS DATE) AS data_fim,
    COUNT(DISTINCT rodada) AS rodadas,
    COUNT(*) AS partidas,
    COUNT(*) FILTER (WHERE status = 'FINISHED') AS partidas_encerradas
FROM silver.partidas
GROUP BY temporada
ORDER BY temporada;

CREATE OR REPLACE TABLE dim_rodada AS
SELECT
    temporada * 100 + rodada AS rodada_id,
    temporada,
    rodada,
    CASE WHEN rodada <= 19 THEN 1 ELSE 2 END AS turno,
    CAST(MIN(timezone('America/Sao_Paulo', data_hora_utc)) AS DATE) AS data_inicio,
    CAST(MAX(timezone('America/Sao_Paulo', data_hora_utc)) AS DATE) AS data_fim,
    COUNT(*) AS partidas
FROM silver.partidas
GROUP BY temporada, rodada
ORDER BY rodada_id;

-- Calendário contínuo de 1º de janeiro da primeira temporada a 31 de dezembro da última.
CREATE OR REPLACE TABLE dim_calendario AS
WITH limites AS (
    SELECT
        MAKE_DATE(MIN(temporada), 1, 1) AS inicio,
        MAKE_DATE(MAX(temporada), 12, 31) AS fim
    FROM dim_temporada
),
dias AS (
    SELECT CAST(UNNEST(GENERATE_SERIES(inicio, fim, INTERVAL 1 DAY)) AS DATE) AS data
    FROM limites
)
SELECT
    data,
    YEAR(data) AS ano,
    QUARTER(data) AS trimestre,
    MONTH(data) AS mes,
    ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
     'setembro', 'outubro', 'novembro', 'dezembro'][MONTH(data)] AS nome_mes,
    DAY(data) AS dia,
    ISODOW(data) AS dia_semana,
    ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira',
     'sábado', 'domingo'][ISODOW(data)] AS nome_dia_semana,
    ISODOW(data) >= 6 AS fim_de_semana
FROM dias
ORDER BY data;

CREATE OR REPLACE TABLE dim_clube AS
SELECT
    clube_id,
    nome,
    nome_curto,
    sigla,
    nome ILIKE '%Cruzeiro%' AS eh_cruzeiro
FROM silver.clubes
ORDER BY clube_id;

-- Jogadores só existem nos jogos do Cruzeiro detalhados pela API-Football (2023–2024).
CREATE OR REPLACE TABLE dim_jogador AS
WITH nomes AS (
    SELECT jogador_af_id, jogador, af_partida_id FROM silver.af_escalacoes
    UNION ALL
    SELECT jogador_af_id, jogador, af_partida_id FROM silver.af_estatisticas_jogador
)
SELECT
    jogador_af_id,
    ARG_MAX(jogador, af_partida_id) AS nome
FROM nomes
WHERE jogador_af_id IS NOT NULL
GROUP BY jogador_af_id
ORDER BY jogador_af_id;
