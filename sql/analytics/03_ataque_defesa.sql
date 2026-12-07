-- Título: Ataque e defesa, com o ranking entre os 20 clubes da temporada
-- Ranking: 1 = mais gols marcados por jogo (ataque) ou menos gols sofridos por jogo (defesa).
WITH por_clube AS (
    SELECT
        temporada,
        clube_id,
        COUNT(*) AS jogos,
        SUM(gols_pro) / COUNT(*) AS gols_pro_por_jogo,
        SUM(gols_contra) / COUNT(*) AS gols_contra_por_jogo,
        COUNT(*) FILTER (WHERE gols_contra = 0) AS jogos_sem_sofrer_gol,
        COUNT(*) FILTER (WHERE gols_pro = 0) AS jogos_sem_marcar,
        SUM(gols_pro_intervalo) AS gols_pro_1o_tempo,
        SUM(gols_pro - gols_pro_intervalo) AS gols_pro_2o_tempo,
        SUM(gols_contra_intervalo) AS gols_contra_1o_tempo,
        SUM(gols_contra - gols_contra_intervalo) AS gols_contra_2o_tempo
    FROM fato_desempenho_clube
    GROUP BY temporada, clube_id
),
ranking AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY temporada ORDER BY gols_pro_por_jogo DESC) AS ranking_ataque,
        RANK() OVER (PARTITION BY temporada ORDER BY gols_contra_por_jogo) AS ranking_defesa
    FROM por_clube
)
SELECT
    r.temporada,
    r.jogos,
    ROUND(r.gols_pro_por_jogo, 2) AS gols_pro_por_jogo,
    r.ranking_ataque,
    ROUND(r.gols_contra_por_jogo, 2) AS gols_contra_por_jogo,
    r.ranking_defesa,
    r.jogos_sem_sofrer_gol,
    r.jogos_sem_marcar,
    r.gols_pro_1o_tempo,
    r.gols_pro_2o_tempo,
    r.gols_contra_1o_tempo,
    r.gols_contra_2o_tempo
FROM ranking AS r
JOIN dim_clube AS d
    ON d.clube_id = r.clube_id
WHERE d.eh_cruzeiro
ORDER BY r.temporada;
