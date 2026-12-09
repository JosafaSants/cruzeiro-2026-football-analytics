-- TEST-002: referência SQL das medidas semiaditivas no contexto clube × rodada.
-- Recalcula a pontuação acumulada pelo número da rodada a partir de fato_partidas (só placares).
-- Saída: rodada_id, clube_id, pontos_acumulados, aproveitamento_acumulado.
WITH lados AS (
    SELECT temporada, rodada_id % 100 AS rodada, mandante_id AS clube_id,
        gols_mandante AS gp, gols_visitante AS gc
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT temporada, rodada_id % 100, visitante_id, gols_visitante, gols_mandante
    FROM fato_partidas
    WHERE status = 'FINISHED'
),
por_rodada AS (
    SELECT
        temporada,
        rodada,
        clube_id,
        COUNT(*) AS jogos,
        SUM(CASE WHEN gp > gc THEN 3 WHEN gp = gc THEN 1 ELSE 0 END) AS pts
    FROM lados
    GROUP BY temporada, rodada, clube_id
),
rodadas AS (
    SELECT DISTINCT temporada, rodada_id % 100 AS rodada
    FROM fato_partidas
),
grade AS (
    SELECT r.temporada, r.rodada, c.clube_id
    FROM rodadas AS r
    JOIN (SELECT DISTINCT temporada, clube_id FROM lados) AS c
        USING (temporada)
),
acumulado AS (
    SELECT
        g.temporada,
        g.rodada,
        g.clube_id,
        SUM(COALESCE(p.pts, 0)) OVER w AS pontos_acumulados,
        SUM(COALESCE(p.jogos, 0)) OVER w AS jogos_acumulados
    FROM grade AS g
    LEFT JOIN por_rodada AS p
        USING (temporada, rodada, clube_id)
    WINDOW w AS (PARTITION BY g.temporada, g.clube_id ORDER BY g.rodada)
)
SELECT
    temporada * 100 + rodada AS rodada_id,
    clube_id,
    pontos_acumulados,
    pontos_acumulados / (3.0 * jogos_acumulados) AS aproveitamento_acumulado
FROM acumulado
ORDER BY rodada_id, clube_id;
