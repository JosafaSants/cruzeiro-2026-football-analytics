-- Título: Evolução na tabela rodada a rodada (resumo por temporada)
-- Tabela acumulada pelo número da rodada; 1º turno = rodadas 1 a 19.
WITH cruzeiro AS (
    SELECT c.*
    FROM fato_classificacao AS c
    JOIN dim_clube AS d
        ON d.clube_id = c.clube_id
    WHERE d.eh_cruzeiro
)
SELECT
    temporada,
    MIN(posicao) AS melhor_posicao,
    MAX(posicao) AS pior_posicao,
    COUNT(*) FILTER (WHERE posicao <= 4) AS rodadas_entre_1o_e_4o,
    COUNT(*) FILTER (WHERE posicao >= 17) AS rodadas_entre_17o_e_20o,
    MAX(posicao) FILTER (WHERE rodada = 19) AS posicao_rodada_19,
    MAX(pontos) FILTER (WHERE rodada = 19) AS pontos_rodada_19,
    MAX(posicao) FILTER (WHERE rodada = 38) AS posicao_rodada_38,
    MAX(pontos) FILTER (WHERE rodada = 38) AS pontos_rodada_38
FROM cruzeiro
GROUP BY temporada
ORDER BY temporada;
