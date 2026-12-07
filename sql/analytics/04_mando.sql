-- Título: Desempenho como mandante e como visitante
-- Ranking: posição do aproveitamento entre os 20 clubes, no mesmo mando e na mesma temporada.
WITH por_clube AS (
    SELECT
        temporada,
        mando,
        clube_id,
        COUNT(*) AS jogos,
        SUM(pontos) AS pontos,
        SUM(pontos) / (3.0 * COUNT(*)) AS aproveitamento,
        SUM(gols_pro) AS gols_pro,
        SUM(gols_contra) AS gols_contra
    FROM fato_desempenho_clube
    GROUP BY temporada, mando, clube_id
),
ranking AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY temporada, mando ORDER BY aproveitamento DESC) AS ranking_mando
    FROM por_clube
)
SELECT
    r.temporada,
    r.mando,
    r.jogos,
    r.pontos,
    ROUND(100 * r.aproveitamento, 1) AS aproveitamento_pct,
    r.ranking_mando,
    r.gols_pro,
    r.gols_contra
FROM ranking AS r
JOIN dim_clube AS d
    ON d.clube_id = r.clube_id
WHERE d.eh_cruzeiro
ORDER BY r.temporada, r.mando;
