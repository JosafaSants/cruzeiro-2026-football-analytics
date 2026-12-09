-- Missão 03: referência SQL das medidas novas (destaques e matriz de reação), só a partir de fato_partidas.
-- Saída: uma linha por temporada × clube com sequências de vitórias (ordem cronológica) e a matriz
-- situação no intervalo × resultado final. Pior posição não tem referência independente aqui: a tabela
-- por rodada já foi conferida no TEST-002 (02_medidas_por_rodada.sql).
WITH lados AS (
    SELECT temporada, data, mandante_id AS clube_id, gols_mandante AS gp, gols_visitante AS gc,
        gols_mandante_intervalo AS gpi, gols_visitante_intervalo AS gci
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT temporada, data, visitante_id, gols_visitante, gols_mandante,
        gols_visitante_intervalo, gols_mandante_intervalo
    FROM fato_partidas
    WHERE status = 'FINISHED'
),
jogos AS (
    SELECT
        *,
        gp > gc AS vitoria,
        SUM(CASE WHEN gp > gc THEN 0 ELSE 1 END) OVER (
            PARTITION BY temporada, clube_id ORDER BY data
        ) AS bloco
    FROM lados
),
sequencias AS (
    SELECT temporada, clube_id, bloco, COUNT(*) FILTER (WHERE vitoria) AS vitorias
    FROM jogos
    GROUP BY ALL
),
destaques AS (
    SELECT
        s.temporada,
        s.clube_id,
        MAX(s.vitorias) AS maior_sequencia_vitorias,
        MAX(s.vitorias) FILTER (WHERE s.bloco = u.ultimo_bloco) AS vitorias_seguidas_no_fim
    FROM sequencias AS s
    JOIN (
        SELECT temporada, clube_id, MAX(bloco) AS ultimo_bloco FROM jogos GROUP BY ALL
    ) AS u USING (temporada, clube_id)
    GROUP BY ALL
),
matriz AS (
    SELECT
        temporada,
        clube_id,
        COUNT(*) FILTER (WHERE gpi > gci AND gp > gc) AS vencendo_vitoria,
        COUNT(*) FILTER (WHERE gpi > gci AND gp = gc) AS vencendo_empate,
        COUNT(*) FILTER (WHERE gpi > gci AND gp < gc) AS vencendo_derrota,
        COUNT(*) FILTER (WHERE gpi = gci AND gp > gc) AS empatando_vitoria,
        COUNT(*) FILTER (WHERE gpi = gci AND gp = gc) AS empatando_empate,
        COUNT(*) FILTER (WHERE gpi = gci AND gp < gc) AS empatando_derrota,
        COUNT(*) FILTER (WHERE gpi < gci AND gp > gc) AS perdendo_vitoria,
        COUNT(*) FILTER (WHERE gpi < gci AND gp = gc) AS perdendo_empate,
        COUNT(*) FILTER (WHERE gpi < gci AND gp < gc) AS perdendo_derrota,
        COUNT(*) FILTER (WHERE gpi IS NULL OR gci IS NULL) AS sem_intervalo
    FROM lados
    GROUP BY ALL
)
SELECT *
FROM destaques
JOIN matriz USING (temporada, clube_id)
ORDER BY temporada, clube_id;
