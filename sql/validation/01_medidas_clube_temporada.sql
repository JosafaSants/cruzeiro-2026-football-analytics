-- TEST-002: referência SQL das medidas DAX no contexto clube × temporada (temporada inteira).
-- Independente do modelo: recalcula tudo a partir de fato_partidas (só placares), sem usar
-- fato_desempenho_clube nem fato_classificacao, que são a base das medidas DAX.
-- Saída longa: temporada, clube_id, medida (nome exato da medida DAX), valor. Nulo = BLANK.
WITH lados AS (
    SELECT
        temporada, rodada_id % 100 AS rodada, data, 'Mandante' AS mando, mandante_id AS clube_id,
        gols_mandante AS gp, gols_visitante AS gc,
        gols_mandante_intervalo AS gp1, gols_visitante_intervalo AS gc1
    FROM fato_partidas
    WHERE status = 'FINISHED'
    UNION ALL
    SELECT
        temporada, rodada_id % 100, data, 'Visitante', visitante_id,
        gols_visitante, gols_mandante,
        gols_visitante_intervalo, gols_mandante_intervalo
    FROM fato_partidas
    WHERE status = 'FINISHED'
),
jogos AS (
    SELECT
        *,
        CASE WHEN gp > gc THEN 3 WHEN gp = gc THEN 1 ELSE 0 END AS pts,
        ROW_NUMBER() OVER (PARTITION BY temporada, clube_id ORDER BY data DESC) AS ordem_reversa
    FROM lados
),
clube AS (
    SELECT
        temporada,
        clube_id,
        COUNT(*) AS jogos,
        COUNT(*) FILTER (WHERE gp > gc) AS v,
        COUNT(*) FILTER (WHERE gp = gc) AS e,
        COUNT(*) FILTER (WHERE gp < gc) AS d,
        SUM(pts) AS pts,
        SUM(gp) AS gp,
        SUM(gc) AS gc,
        SUM(gp1) AS gp1,
        SUM(gc1) AS gc1,
        COUNT(*) FILTER (WHERE gc = 0) AS sem_sofrer,
        COUNT(*) FILTER (WHERE gp = 0) AS sem_marcar,
        COUNT(*) FILTER (WHERE gp1 > gc1) AS venc_int,
        COUNT(*) FILTER (WHERE gp1 = gc1) AS emp_int,
        COUNT(*) FILTER (WHERE gp1 < gc1) AS perd_int,
        SUM(pts) FILTER (WHERE gp1 < gc1) AS pts_perd_int,
        SUM(pts) FILTER (WHERE gp1 > gc1) AS pts_venc_int,
        SUM(pts) FILTER (WHERE mando = 'Mandante') AS pts_casa,
        COUNT(*) FILTER (WHERE mando = 'Mandante') AS j_casa,
        SUM(pts) FILTER (WHERE mando = 'Visitante') AS pts_fora,
        COUNT(*) FILTER (WHERE mando = 'Visitante') AS j_fora,
        SUM(pts) FILTER (WHERE rodada <= 19) AS pts_t1,
        COUNT(*) FILTER (WHERE rodada <= 19) AS j_t1,
        SUM(pts) FILTER (WHERE rodada >= 20) AS pts_t2,
        COUNT(*) FILTER (WHERE rodada >= 20) AS j_t2,
        SUM(pts) FILTER (WHERE ordem_reversa <= 5) AS pts_ult5,
        COUNT(*) FILTER (WHERE ordem_reversa <= 5) AS j_ult5
    FROM jogos
    GROUP BY temporada, clube_id
),
liga AS (
    SELECT
        temporada,
        SUM(pts) AS pts,
        SUM(jogos) AS jogos,
        SUM(gp) AS gp,
        SUM(gc) AS gc,
        COUNT(*) AS clubes
    FROM clube
    GROUP BY temporada
),
calculado AS (
    SELECT
        c.*,
        a.pts AS pts_anterior,
        a.pts / (3.0 * a.jogos) AS aprov_anterior,
        l.pts / (3.0 * l.jogos) AS aprov_liga,
        l.gp / l.jogos::DOUBLE AS gp_liga,
        l.gc / l.jogos::DOUBLE AS gc_liga,
        l.pts / l.clubes::DOUBLE AS pts_medio_liga,
        RANK() OVER (PARTITION BY c.temporada ORDER BY c.pts DESC, c.v DESC, c.gp - c.gc DESC, c.gp DESC)
            AS posicao_sem_confronto
    FROM clube AS c
    JOIN liga AS l
        USING (temporada)
    LEFT JOIN clube AS a
        ON a.temporada = c.temporada - 1
        AND a.clube_id = c.clube_id
)
SELECT temporada, clube_id, medida, valor
FROM calculado
CROSS JOIN LATERAL (
    VALUES
        ('Jogos', jogos::DOUBLE),
        ('Vitórias', v),
        ('Empates', e),
        ('Derrotas', d),
        ('% Vitórias', v / jogos::DOUBLE),
        ('Pontos', pts),
        ('Pontos Possíveis', 3 * jogos),
        ('Aproveitamento', pts / (3.0 * jogos)),
        ('Gols Marcados', gp),
        ('Gols Sofridos', gc),
        ('Saldo de Gols', gp - gc),
        ('Média de Gols Marcados', gp / jogos::DOUBLE),
        ('Média de Gols Sofridos', gc / jogos::DOUBLE),
        ('Jogos sem Sofrer Gols', sem_sofrer),
        ('Jogos sem Marcar Gols', sem_marcar),
        ('Gols Marcados 1º Tempo', gp1),
        ('Gols Marcados 2º Tempo', gp - gp1),
        ('Gols Sofridos 1º Tempo', gc1),
        ('Gols Sofridos 2º Tempo', gc - gc1),
        ('Aproveitamento como Mandante', pts_casa / (3.0 * j_casa)),
        ('Aproveitamento como Visitante', pts_fora / (3.0 * j_fora)),
        ('Aproveitamento 1º Turno', pts_t1 / (3.0 * j_t1)),
        ('Aproveitamento 2º Turno', pts_t2 / (3.0 * j_t2)),
        ('Jogos Vencendo no Intervalo', venc_int),
        ('Jogos Empatando no Intervalo', emp_int),
        ('Jogos Perdendo no Intervalo', perd_int),
        ('Pontos após Perder no Intervalo', COALESCE(pts_perd_int, 0)),
        ('Pontos Perdidos após Vencer no Intervalo', 3 * venc_int - COALESCE(pts_venc_int, 0)),
        ('Posição', posicao_sem_confronto),
        ('Pontos Acumulados', pts),
        ('Aproveitamento Acumulado', pts / (3.0 * jogos)),
        ('Pontos Últimos 5 Jogos', pts_ult5),
        ('Aproveitamento Últimos 5 Jogos', pts_ult5 / (3.0 * j_ult5)),
        ('Pontos Temporada Anterior', pts_anterior),
        ('Aproveitamento Temporada Anterior', aprov_anterior),
        ('Variação Aproveitamento vs Anterior', pts / (3.0 * jogos) - aprov_anterior),
        ('Aproveitamento Médio da Liga', aprov_liga),
        ('Média de Gols Marcados da Liga', gp_liga),
        ('Média de Gols Sofridos da Liga', gc_liga),
        ('Pontos Médios por Clube da Liga', pts_medio_liga)
) AS m(medida, valor)
ORDER BY temporada, clube_id, medida;
