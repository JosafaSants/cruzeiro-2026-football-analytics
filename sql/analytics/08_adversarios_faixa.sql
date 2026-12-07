-- Título: Desempenho por faixa do adversário na tabela final
-- Faixa pela posição final do adversário na mesma temporada: 1º–6º, 7º–16º e 17º–20º.
WITH final AS (
    SELECT temporada, clube_id, posicao
    FROM fato_classificacao
    QUALIFY rodada = MAX(rodada) OVER (PARTITION BY temporada)
),
jogos AS (
    SELECT
        d.*,
        CASE
            WHEN f.posicao <= 6 THEN '1. 1º–6º'
            WHEN f.posicao <= 16 THEN '2. 7º–16º'
            ELSE '3. 17º–20º'
        END AS faixa_adversario
    FROM fato_desempenho_clube AS d
    JOIN dim_clube AS c
        ON c.clube_id = d.clube_id
    JOIN final AS f
        ON f.temporada = d.temporada
        AND f.clube_id = d.adversario_id
    WHERE c.eh_cruzeiro
)
SELECT
    temporada,
    faixa_adversario,
    COUNT(*) AS jogos,
    SUM(pontos) AS pontos,
    ROUND(100 * SUM(pontos) / (3.0 * COUNT(*)), 1) AS aproveitamento_pct,
    SUM(gols_pro) AS gols_pro,
    SUM(gols_contra) AS gols_contra
FROM jogos
GROUP BY temporada, faixa_adversario
ORDER BY temporada, faixa_adversario;
