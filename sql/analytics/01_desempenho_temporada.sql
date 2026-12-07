-- Título: Desempenho por temporada e referências da tabela final
-- Referências: pontuação do 1º, 4º, 16º e 17º colocados da tabela final (empates contam pela pontuação).
WITH final AS (
    SELECT *
    FROM fato_classificacao
    QUALIFY rodada = MAX(rodada) OVER (PARTITION BY temporada)
),
referencias AS (
    SELECT
        temporada,
        LIST(pontos ORDER BY pontos DESC)[1] AS pontos_1o,
        LIST(pontos ORDER BY pontos DESC)[4] AS pontos_4o,
        LIST(pontos ORDER BY pontos DESC)[16] AS pontos_16o,
        LIST(pontos ORDER BY pontos DESC)[17] AS pontos_17o
    FROM final
    GROUP BY temporada
)
SELECT
    f.temporada,
    f.posicao,
    f.pontos,
    f.jogos,
    f.vitorias,
    f.empates,
    f.derrotas,
    f.gols_pro,
    f.gols_contra,
    f.saldo,
    ROUND(100 * f.aproveitamento, 1) AS aproveitamento_pct,
    r.pontos_1o,
    r.pontos_4o,
    r.pontos_16o,
    r.pontos_17o,
    f.pontos - r.pontos_1o AS diferenca_para_1o,
    f.pontos - r.pontos_17o AS diferenca_para_17o
FROM final AS f
JOIN dim_clube AS d
    ON d.clube_id = f.clube_id
JOIN referencias AS r
    ON r.temporada = f.temporada
WHERE d.eh_cruzeiro
ORDER BY f.temporada;
