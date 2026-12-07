-- Título: Resultado final a partir do placar do intervalo
-- Compara o aproveitamento do Cruzeiro com o de todos os clubes da liga na mesma situação.
WITH jogos AS (
    SELECT
        d.*,
        c.eh_cruzeiro,
        CASE
            WHEN d.gols_pro_intervalo > d.gols_contra_intervalo THEN '1. vencendo'
            WHEN d.gols_pro_intervalo = d.gols_contra_intervalo THEN '2. empatando'
            ELSE '3. perdendo'
        END AS no_intervalo
    FROM fato_desempenho_clube AS d
    JOIN dim_clube AS c
        ON c.clube_id = d.clube_id
),
liga AS (
    SELECT
        temporada,
        no_intervalo,
        SUM(pontos) / (3.0 * COUNT(*)) AS aproveitamento_liga
    FROM jogos
    GROUP BY temporada, no_intervalo
)
SELECT
    j.temporada,
    j.no_intervalo,
    COUNT(*) AS jogos,
    COUNT(*) FILTER (WHERE j.resultado = 'V') AS vitorias,
    COUNT(*) FILTER (WHERE j.resultado = 'E') AS empates,
    COUNT(*) FILTER (WHERE j.resultado = 'D') AS derrotas,
    SUM(j.pontos) AS pontos,
    ROUND(100 * SUM(j.pontos) / (3.0 * COUNT(*)), 1) AS aproveitamento_pct,
    ROUND(100 * ANY_VALUE(l.aproveitamento_liga), 1) AS aproveitamento_liga_pct
FROM jogos AS j
JOIN liga AS l
    ON l.temporada = j.temporada
    AND l.no_intervalo = j.no_intervalo
WHERE j.eh_cruzeiro
GROUP BY j.temporada, j.no_intervalo
ORDER BY j.temporada, j.no_intervalo;
