# Medidas DAX (BI-002) e validação DAX × SQL (TEST-002)

- **Total:** 48 medidas (41 do BI-002 e 7 do BI-004).
- **Onde estão:** tabela `_Medidas` do modelo (`powerbi/project/Cruzeiro2026.SemanticModel/definition/tables/_Medidas.tmdl`), organizada em pastas de exibição.
- **Base:** `fato_desempenho_clube` (clube × partida) para as medidas aditivas; `fato_classificacao` (snapshot por rodada) só para as semiaditivas.
- **BLANK, nunca zero, quando não se aplica:**
  - sem jogos no contexto;
  - posição sem 1 clube e 1 temporada;
  - temporada anterior inexistente (2023);
  - clube que não disputou a temporada.
- **Contagens zeradas** (ex.: 0 vitórias) aparecem como 0 quando há jogos no contexto.

## Catálogo
| Pasta | Medida | Regra |
|---|---|---|
| 1. Resultados | Jogos | Linhas de `fato_desempenho_clube` no contexto. Sem filtro de clube, conta os dois lados de cada jogo |
| | Vitórias · Empates · Derrotas | Jogos com resultado V, E ou D (`KEEPFILTERS`, respeita filtros de resultado) |
| | % Vitórias | Vitórias ÷ Jogos |
| 2. Pontos | Pontos | Soma dos pontos por partida (3/1/0). Aditiva |
| | Pontos Possíveis | 3 × Jogos |
| | Aproveitamento | Pontos ÷ Pontos Possíveis |
| 3. Gols | Gols Marcados · Gols Sofridos · Saldo de Gols | Placar final |
| | Média de Gols Marcados · Média de Gols Sofridos | Gols ÷ Jogos |
| | Jogos sem Sofrer Gols · Jogos sem Marcar Gols | Jogos com 0 gols contra / 0 gols pró |
| | Gols Marcados/Sofridos 1º Tempo | Placar do intervalo |
| | Gols Marcados/Sofridos 2º Tempo | Placar final − placar do intervalo |
| | Gols Marcados/Sofridos por Tempo | O tempo da tabela de apoio `Tempo de Jogo` (sem relação); sem tempo no contexto, o total |
| 4. Mando e Turno | Aproveitamento como Mandante / Visitante | Aproveitamento filtrado por `mando` |
| | Aproveitamento 1º / 2º Turno | Aproveitamento filtrado por `dim_rodada[turno]` (rodadas 1–19 e 20–38) |
| 5. Intervalo | Jogos Vencendo / Empatando / Perdendo no Intervalo | Comparação do placar do 1º tempo. **Não** é "marcar/sofrer o primeiro gol", que exige eventos (indisponíveis em 2025–2026) |
| | Pontos após Perder no Intervalo | Pontos conquistados nos jogos em que o clube perdia no intervalo |
| | Pontos Perdidos após Vencer no Intervalo | 3 × jogos vencendo no intervalo − pontos conquistados nesses jogos |
| 6. Classificação (semiaditivas) | Posição · Pontos Acumulados · Aproveitamento Acumulado | Valor da tabela na **última rodada do contexto** (`MAX(rodada_id)`). Exigem 1 clube e 1 temporada. Nunca somam rodadas |
| | Posição Compartilhada | 1 quando a posição é compartilhada porque só cartões ou sorteio desempatariam (sem fonte) |
| 7. Forma | Pontos / Aproveitamento Últimos 5 Jogos | Os 5 jogos mais recentes do clube na temporada, **por data real**, até a última data do contexto. Ignora filtros de rodada e calendário, mantém a temporada. Exige 1 clube. Com a data no eixo, é o desempenho móvel |
| 8. Comparações | Pontos / Aproveitamento Temporada Anterior | Mesmo contexto, temporada − 1. Exige 1 temporada |
| | Variação Aproveitamento vs Anterior | Diferença em pontos percentuais. BLANK se faltar um dos lados |
| | Aproveitamento Médio da Liga · Média de Gols Marcados/Sofridos da Liga | Mesmo contexto (temporada, rodada, mando, intervalo) sem os filtros de clube e de adversário |
| | Pontos Médios por Clube da Liga | Pontos de todos os clubes ÷ clubes por temporada |
| 9. Títulos | Título Posição · Título Turno · Título Gols por Tempo · Título Reação · Título Histórico | Texto dos títulos dos gráficos, calculado no contexto (BI-004). Sem dados no contexto, um título fixo |

### Evolução por rodada × evolução cronológica
- **Por rodada:** eixo `dim_rodada[rodada]` com as medidas semiaditivas. Os jogos remarcados contam na rodada original, como na Gold.
- **Cronológica:** eixo `dim_calendario[data]` com as medidas aditivas ou com a forma. Os jogos aparecem na data real.

## Validação DAX × SQL (TEST-002, 2026-12-09)
**Método:**
- O SQL de referência fica em `sql/validation/` e recalcula tudo a partir de `fato_partidas`, que só tem placares. Não usa `fato_desempenho_clube` nem `fato_classificacao`, que são a base das medidas.
- As consultas DAX rodaram no modelo aberto no Power BI Desktop (MCP).
- Para cada medida, os dois lados calculam três totais: a contagem de valores não vazios, a soma e uma soma ponderada por `clube_id × 7 + temporada` (ou rodada, ou data). Valores arredondados a 4 casas.

| Contexto | SQL | Medidas | Resultado |
|---|---|---|---|
| Clube × temporada (80 linhas) | `01_medidas_clube_temporada.sql` | 40 | **40/40 conferem** depois da correção abaixo |
| Clube × rodada (3.040 linhas) | `02_medidas_por_rodada.sql` | Pontos Acumulados, Aproveitamento Acumulado | Conferem |
| Clube × rodada | `fato_classificacao` | Posição | Confere em todas as 3.040 linhas (testa a seleção da última rodada) |
| Clube × data de jogo (3.040 linhas) | `03_medidas_forma.sql` | Pontos e Aproveitamento Últimos 5 Jogos | Conferem |
| Temporada × mando (8 linhas) | `04_liga_por_mando.sql` | Medidas da liga | Conferem |
| Turno (amostra) | — | Pontos × Pontos Acumulados; Posição Compartilhada | No 2º turno, Pontos = pontos do turno e Pontos Acumulados = tabela da rodada 38; a posição compartilhada só aparece em Grêmio e Mirassol na rodada 38 de 2026 |

| Clube × temporada × situação no intervalo × resultado | recálculo a partir de `fato_partidas` | Coluna `situacao_intervalo` + Jogos | Checksum igual (BI-004) |
| Cruzeiro × temporada × tempo de jogo | `01_medidas_clube_temporada.sql` | Gols Marcados/Sofridos por Tempo | Conferem nas 4 temporadas (BI-004) |
| Cruzeiro × temporada | `fato_classificacao` e medidas validadas | Textos dos 5 títulos | Valores conferem (números no relatório local, fora do Git) |

**A posição no SQL** usa pontos, vitórias, saldo e gols pró, sem o confronto direto. Ela coincidiu nas 80 linhas, porque nenhuma tabela final teve empate decidido pelo confronto direto.

**Correções feitas por causa da validação:**
1. As medidas de temporada anterior e da liga devolviam valor para clubes que não disputaram a temporada do contexto, como os rebaixados. Isso gerava linhas a mais em tabelas por clube: 12 nas de temporada anterior e 36 nas da liga. Agora elas devolvem BLANK quando não há jogos no contexto.
2. `Posição Compartilhada` usava `MAX` sobre uma coluna booleana, o que dava erro. Agora conta as linhas marcadas.

**Como repetir:**
1. Rode cada arquivo de `sql/validation/` com o DuckDB sobre `data/gold/cruzeiro.duckdb`.
2. No modelo aberto no Desktop, rode as consultas DAX equivalentes (`SUMMARIZECOLUMNS` no mesmo grão), pelo MCP ou pelo DAX Query View.
3. Compare os totais.
