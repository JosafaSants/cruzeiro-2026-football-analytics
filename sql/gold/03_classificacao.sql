-- Gold (MODEL-002): classificação por rodada, pelo número da rodada (decisão do autor, 2026-12-07).
-- A tabela da rodada N soma os jogos encerrados das rodadas 1 a N, mesmo os remarcados.
-- Desempate (REC art. 15): pontos, vitórias, saldo, gols pró, confronto direto (só entre 2 clubes;
-- com 3 ou mais ainda empatados ele não se aplica), cartões vermelhos, amarelos e sorteio.
-- Cartões e sorteio não têm fonte na liga: o empate que só eles resolveriam fica com posição
-- compartilhada e desempate_indisponivel = TRUE.
CREATE OR REPLACE TABLE fato_classificacao AS
WITH rodadas AS (
    SELECT rodada_id, temporada, rodada
    FROM dim_rodada
),
jogos AS (
    SELECT d.*, r.rodada
    FROM fato_desempenho_clube AS d
    JOIN dim_rodada AS r
        ON r.rodada_id = d.rodada_id
),
acumulado AS (
    SELECT
        r.rodada_id,
        r.temporada,
        r.rodada,
        j.clube_id,
        COUNT(*) AS jogos,
        CAST(SUM(j.pontos) AS BIGINT) AS pontos,
        COUNT(*) FILTER (WHERE j.resultado = 'V') AS vitorias,
        COUNT(*) FILTER (WHERE j.resultado = 'E') AS empates,
        COUNT(*) FILTER (WHERE j.resultado = 'D') AS derrotas,
        CAST(SUM(j.gols_pro) AS BIGINT) AS gols_pro,
        CAST(SUM(j.gols_contra) AS BIGINT) AS gols_contra,
        CAST(SUM(j.gols_pro) - SUM(j.gols_contra) AS BIGINT) AS saldo
    FROM rodadas AS r
    JOIN jogos AS j
        ON j.temporada = r.temporada
        AND j.rodada <= r.rodada
    GROUP BY r.rodada_id, r.temporada, r.rodada, j.clube_id
),
grupos AS (
    SELECT
        *,
        COUNT(*) OVER (PARTITION BY rodada_id, pontos, vitorias, saldo, gols_pro) AS empatados
    FROM acumulado
),
duplas AS (
    SELECT a.rodada_id, a.rodada, a.temporada, a.clube_id, b.clube_id AS rival_id
    FROM grupos AS a
    JOIN grupos AS b
        ON b.rodada_id = a.rodada_id
        AND b.pontos = a.pontos
        AND b.vitorias = a.vitorias
        AND b.saldo = a.saldo
        AND b.gols_pro = a.gols_pro
        AND b.clube_id <> a.clube_id
    WHERE a.empatados = 2
),
confronto AS (
    SELECT
        d.rodada_id,
        d.clube_id,
        CAST(COALESCE(SUM(j.pontos), 0) AS BIGINT) AS pontos_confronto_direto
    FROM duplas AS d
    LEFT JOIN jogos AS j
        ON j.temporada = d.temporada
        AND j.clube_id = d.clube_id
        AND j.adversario_id = d.rival_id
        AND j.rodada <= d.rodada
    GROUP BY d.rodada_id, d.clube_id
),
ordenado AS (
    SELECT
        g.* EXCLUDE (empatados),
        c.pontos_confronto_direto,
        RANK() OVER (
            PARTITION BY g.rodada_id
            ORDER BY g.pontos DESC, g.vitorias DESC, g.saldo DESC, g.gols_pro DESC,
                c.pontos_confronto_direto DESC NULLS LAST
        ) AS posicao,
        COUNT(*) OVER (
            PARTITION BY g.rodada_id, g.pontos, g.vitorias, g.saldo, g.gols_pro,
                c.pontos_confronto_direto
        ) > 1 AS desempate_indisponivel
    FROM grupos AS g
    LEFT JOIN confronto AS c
        ON c.rodada_id = g.rodada_id
        AND c.clube_id = g.clube_id
)
SELECT
    rodada_id,
    temporada,
    rodada,
    clube_id,
    posicao,
    jogos,
    pontos,
    vitorias,
    empates,
    derrotas,
    gols_pro,
    gols_contra,
    saldo,
    ROUND(pontos / (3.0 * jogos), 4) AS aproveitamento,
    pontos_confronto_direto,
    desempate_indisponivel
FROM ordenado
ORDER BY rodada_id, posicao, clube_id;
