-- Título: 1º turno × 2º turno
-- Turno pelo número da rodada (1–19 e 20–38). Ranking: pontos no turno entre os 20 clubes.
WITH por_clube AS (
    SELECT
        d.temporada,
        CASE WHEN r.rodada <= 19 THEN 1 ELSE 2 END AS turno,
        d.clube_id,
        COUNT(*) AS jogos,
        SUM(d.pontos) AS pontos,
        SUM(d.gols_pro) AS gols_pro,
        SUM(d.gols_contra) AS gols_contra
    FROM fato_desempenho_clube AS d
    JOIN dim_rodada AS r
        ON r.rodada_id = d.rodada_id
    GROUP BY d.temporada, turno, d.clube_id
),
ranking AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY temporada, turno ORDER BY pontos DESC) AS ranking_turno
    FROM por_clube
)
SELECT
    r.temporada,
    r.turno,
    r.jogos,
    r.pontos,
    ROUND(100 * r.pontos / (3.0 * r.jogos), 1) AS aproveitamento_pct,
    r.ranking_turno,
    r.gols_pro,
    r.gols_contra
FROM ranking AS r
JOIN dim_clube AS d
    ON d.clube_id = r.clube_id
WHERE d.eh_cruzeiro
ORDER BY r.temporada, r.turno;
