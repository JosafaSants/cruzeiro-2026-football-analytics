-- Gold (MODEL-001): fatos de partida, de clube e da API-Football.
CREATE OR REPLACE TABLE fato_partidas AS
SELECT
    p.partida_id,
    p.temporada,
    p.temporada * 100 + p.rodada AS rodada_id,
    CAST(timezone('America/Sao_Paulo', p.data_hora_utc) AS DATE) AS data,
    p.data_hora_utc,
    timezone('America/Sao_Paulo', p.data_hora_utc) AS data_hora_local,
    p.status,
    p.mandante_id,
    p.visitante_id,
    p.gols_mandante,
    p.gols_visitante,
    p.gols_mandante_intervalo,
    p.gols_visitante_intervalo,
    CASE
        WHEN p.gols_mandante > p.gols_visitante THEN 'Mandante'
        WHEN p.gols_mandante < p.gols_visitante THEN 'Visitante'
        WHEN p.gols_mandante = p.gols_visitante THEN 'Empate'
    END AS resultado,
    a.af_partida_id
FROM silver.partidas AS p
LEFT JOIN silver.af_partidas AS a
    ON a.partida_id = p.partida_id
ORDER BY p.partida_id;

-- Grão clube × partida: 2 linhas por jogo encerrado.
CREATE OR REPLACE TABLE fato_desempenho_clube AS
WITH lados AS (
    SELECT
        partida_id, temporada, rodada_id, data, 'Mandante' AS mando,
        mandante_id AS clube_id, visitante_id AS adversario_id,
        gols_mandante AS gols_pro, gols_visitante AS gols_contra,
        gols_mandante_intervalo AS gols_pro_intervalo,
        gols_visitante_intervalo AS gols_contra_intervalo
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT
        partida_id, temporada, rodada_id, data, 'Visitante',
        visitante_id, mandante_id,
        gols_visitante, gols_mandante,
        gols_visitante_intervalo, gols_mandante_intervalo
    FROM fato_partidas
    WHERE status = 'FINISHED'
)
SELECT
    *,
    CASE
        WHEN gols_pro > gols_contra THEN 'V'
        WHEN gols_pro = gols_contra THEN 'E'
        ELSE 'D'
    END AS resultado,
    CASE
        WHEN gols_pro > gols_contra THEN 3
        WHEN gols_pro = gols_contra THEN 1
        ELSE 0
    END AS pontos,
    CASE
        WHEN gols_pro_intervalo > gols_contra_intervalo THEN 'Vencendo'
        WHEN gols_pro_intervalo = gols_contra_intervalo THEN 'Empatando'
        WHEN gols_pro_intervalo < gols_contra_intervalo THEN 'Perdendo'
    END AS situacao_intervalo,
    CASE
        WHEN gols_pro > gols_contra THEN 'Vitória'
        WHEN gols_pro = gols_contra THEN 'Empate'
        ELSE 'Derrota'
    END AS resultado_nome,
    CASE
        WHEN gols_pro > gols_contra THEN 1
        WHEN gols_pro = gols_contra THEN 2
        ELSE 3
    END AS resultado_ordem,
    CASE
        WHEN gols_pro_intervalo > gols_contra_intervalo THEN 1
        WHEN gols_pro_intervalo = gols_contra_intervalo THEN 2
        WHEN gols_pro_intervalo < gols_contra_intervalo THEN 3
    END AS situacao_intervalo_ordem
FROM lados
ORDER BY partida_id, mando DESC;

-- Clube da API-Football → clube do football-data.org (pareamento da Silver).
CREATE OR REPLACE TEMP VIEW af_clube AS
SELECT temporada, clube_id_fonte AS clube_af_id, clube_id
FROM silver.clube_nome_fonte
WHERE fonte = 'api_football';

CREATE OR REPLACE TEMP VIEW af_jogo AS
SELECT a.af_partida_id, a.temporada, f.partida_id, f.rodada_id, f.data
FROM silver.af_partidas AS a
JOIN fato_partidas AS f
    ON f.partida_id = a.partida_id;

CREATE OR REPLACE TABLE fato_eventos AS
SELECT
    j.partida_id,
    e.af_partida_id,
    j.temporada,
    j.rodada_id,
    j.data,
    e.sequencia,
    e.minuto,
    e.acrescimo,
    c.clube_id,
    e.jogador_af_id,
    e.assistencia_af_id,
    e.tipo,
    e.detalhe,
    e.comentario
FROM silver.af_eventos AS e
JOIN af_jogo AS j
    ON j.af_partida_id = e.af_partida_id
LEFT JOIN af_clube AS c
    ON c.temporada = j.temporada
    AND c.clube_af_id = e.clube_af_id
ORDER BY e.af_partida_id, e.sequencia;

-- Grão jogador × partida (jogos do Cruzeiro, 2023–2024).
CREATE OR REPLACE TABLE fato_desempenho_jogador AS
SELECT
    j.partida_id,
    s.af_partida_id,
    j.temporada,
    j.rodada_id,
    j.data,
    c.clube_id,
    s.jogador_af_id,
    l.titular,
    s.* EXCLUDE (af_partida_id, clube_af_id, jogador_af_id, jogador, _source_file, _run_id)
FROM silver.af_estatisticas_jogador AS s
JOIN af_jogo AS j
    ON j.af_partida_id = s.af_partida_id
LEFT JOIN af_clube AS c
    ON c.temporada = j.temporada
    AND c.clube_af_id = s.clube_af_id
LEFT JOIN silver.af_escalacoes AS l
    ON l.af_partida_id = s.af_partida_id
    AND l.clube_af_id = s.clube_af_id
    AND l.numero = s.numero
ORDER BY s.af_partida_id, c.clube_id, s.numero;
