# Metodologia das análises esportivas (MODEL-003)

- **Execução:** `python main.py analytics` roda as consultas de `sql/analytics/` sobre a Gold (`cruzeiro.duckdb`).
- **Saída:** relatório local em `data/analytics/relatorio_analises.md`, fora do Git.
- **Publicação:** os resultados só vão para o repositório e para posts depois do Gate 05. Este documento traz o método, não os números.

## Princípios
- **Só dados com fonte.** Os blocos desta rodada usam apenas o football-data.org, com as 380 partidas de cada temporada de 2023 a 2026.
- **Linguagem descritiva.** As análises comparam e associam; não afirmam causa. Exemplo: "aproveitamento maior contra clubes da parte de baixo da tabela", nunca "venceu porque…".
- **Referência à liga.** Cada indicador do Cruzeiro vem com o ranking entre os 20 clubes ou com a média da liga na mesma temporada.

## Análises
| Arquivo | Pergunta | Definições |
|---|---|---|
| `01_desempenho_temporada` | Como terminou cada temporada? | Tabela final (rodada 38). Referências: pontuação do 1º, 4º, 16º e 17º colocados, ordenando as pontuações (posições empatadas não deixam buraco). |
| `02_evolucao_rodada` | Como a posição variou ao longo do campeonato? | Tabela acumulada pelo número da rodada (`docs/business_rules/classificacao.md`). Faixas 1º–4º e 17º–20º. |
| `03_ataque_defesa` | Quanto marcou e sofreu, comparado à liga? | Gols por jogo e ranking entre os 20 (empates dividem a posição). Gols por tempo: 2º tempo = final − intervalo. |
| `04_mando` | Diferença entre jogar em casa e fora | Aproveitamento = pontos ÷ (3 × jogos). Ranking dentro do mesmo mando. |
| `05_sequencias` | Maiores sequências | Ordem cronológica real (data e hora), não o número da rodada. "Sem perder" inclui empates; "sem vencer" também. |
| `06_turnos` | 1º × 2º turno | Turno pelo número da rodada: 1–19 e 20–38. |
| `07_placar_intervalo` | O que acontece a partir do placar do intervalo | Situação no intervalo (vencendo, empatando, perdendo) × resultado final. Comparado ao aproveitamento de todos os clubes na mesma situação. |
| `08_adversarios_faixa` | Desempenho contra cada parte da tabela | Faixa pela posição final do adversário na mesma temporada: 1º–6º, 7º–16º e 17º–20º. A faixa do próprio Cruzeiro tem menos jogos. |

## Limitações
- **Faixas de adversário:** usam a posição *final*, que reflete a temporada inteira, não o momento do jogo.
- **Tabela por rodada:** soma os jogos remarcados na rodada original. Por isso, a evolução intermediária pode diferir da tabela publicada na época.
- **Amostras pequenas:** com 6 a 19 jogos por situação, uma diferença de poucos pontos não indica tendência. Não há teste de significância nesta rodada.
- **Fora desta rodada:** jogadores e xG (API-Football, 2023–2024) ficam para depois dos lotes restantes, porque com 22 de 76 jogos as médias seriam parciais (decisão do autor, 2026-12-07). Em 2025–2026 esses indicadores estão indisponíveis.

## Validação
- **Testes automatizados:** `tests/test_analytics.py` confere as consultas sobre a Bronze sintética (desempenho final e sequências na ordem cronológica).
- **Conferência pendente:** a posição final ainda precisa ser conferida pelo autor com a tabela oficial da CBF (Gate 05).
