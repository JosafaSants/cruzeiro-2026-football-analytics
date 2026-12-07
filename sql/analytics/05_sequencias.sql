-- Título: Maiores sequências na temporada
-- Ordem cronológica real dos jogos (data e hora), não o número da rodada.
WITH jogos AS (
    SELECT
        d.temporada,
        d.resultado,
        ROW_NUMBER() OVER (PARTITION BY d.temporada ORDER BY p.data_hora_utc, d.partida_id) AS n
    FROM fato_desempenho_clube AS d
    JOIN fato_partidas AS p
        ON p.partida_id = d.partida_id
    JOIN dim_clube AS c
        ON c.clube_id = d.clube_id
    WHERE c.eh_cruzeiro
),
marcados AS (
    SELECT temporada, n, 'vitorias' AS tipo FROM jogos WHERE resultado = 'V'
    UNION ALL
    SELECT temporada, n, 'sem_perder' FROM jogos WHERE resultado <> 'D'
    UNION ALL
    SELECT temporada, n, 'sem_vencer' FROM jogos WHERE resultado <> 'V'
    UNION ALL
    SELECT temporada, n, 'derrotas' FROM jogos WHERE resultado = 'D'
),
ilhas AS (
    SELECT
        temporada,
        tipo,
        n - ROW_NUMBER() OVER (PARTITION BY temporada, tipo ORDER BY n) AS grupo
    FROM marcados
),
tamanhos AS (
    SELECT temporada, tipo, COUNT(*) AS jogos
    FROM ilhas
    GROUP BY temporada, tipo, grupo
)
SELECT
    t.temporada,
    COALESCE(MAX(s.jogos) FILTER (WHERE s.tipo = 'vitorias'), 0) AS vitorias_seguidas,
    COALESCE(MAX(s.jogos) FILTER (WHERE s.tipo = 'sem_perder'), 0) AS jogos_sem_perder,
    COALESCE(MAX(s.jogos) FILTER (WHERE s.tipo = 'sem_vencer'), 0) AS jogos_sem_vencer,
    COALESCE(MAX(s.jogos) FILTER (WHERE s.tipo = 'derrotas'), 0) AS derrotas_seguidas
FROM (SELECT DISTINCT temporada FROM jogos) AS t
LEFT JOIN tamanhos AS s
    ON s.temporada = t.temporada
GROUP BY t.temporada
ORDER BY t.temporada;
