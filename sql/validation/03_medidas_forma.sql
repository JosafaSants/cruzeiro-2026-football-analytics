-- TEST-002: referência SQL da forma móvel (últimos 5 jogos em ordem cronológica, por temporada).
-- Saída: uma linha por clube × data de jogo, com pontos e aproveitamento dos 5 jogos até a data.
WITH lados AS (
    SELECT temporada, data, mandante_id AS clube_id, gols_mandante AS gp, gols_visitante AS gc
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT temporada, data, visitante_id, gols_visitante, gols_mandante
    FROM fato_partidas
    WHERE status = 'FINISHED'
),
jogos AS (
    SELECT *, CASE WHEN gp > gc THEN 3 WHEN gp = gc THEN 1 ELSE 0 END AS pts
    FROM lados
)
SELECT
    clube_id,
    data,
    SUM(pts) OVER w AS pontos_ultimos_5,
    SUM(pts) OVER w / (3.0 * COUNT(*) OVER w) AS aproveitamento_ultimos_5
FROM jogos
WINDOW w AS (PARTITION BY temporada, clube_id ORDER BY data ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
ORDER BY clube_id, data;
