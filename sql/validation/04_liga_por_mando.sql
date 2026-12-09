-- TEST-002: referência SQL das medidas da liga por temporada e mando.
SELECT
    temporada,
    mando,
    SUM(pts) / (3.0 * COUNT(*)) AS aproveitamento_liga,
    SUM(gp) / COUNT(*)::DOUBLE AS gols_marcados_liga,
    SUM(gc) / COUNT(*)::DOUBLE AS gols_sofridos_liga
FROM (
    SELECT temporada, 'Mandante' AS mando, gols_mandante AS gp, gols_visitante AS gc,
        CASE WHEN gols_mandante > gols_visitante THEN 3 WHEN gols_mandante = gols_visitante THEN 1 ELSE 0 END AS pts
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT temporada, 'Visitante', gols_visitante, gols_mandante,
        CASE WHEN gols_visitante > gols_mandante THEN 3 WHEN gols_visitante = gols_mandante THEN 1 ELSE 0 END
    FROM fato_partidas
    WHERE status = 'FINISHED'
) AS lados
GROUP BY temporada, mando
ORDER BY temporada, mando;
