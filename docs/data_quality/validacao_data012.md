# DATA-012 — Validação das classificações e dos achados

- **Data:** 2026-12-09.
- **Números:** ficam no relatório local `data/validation/data012_conferencia.md`, fora do Git. Os termos da CBF proíbem reproduzir a tabela oficial, e os resultados esportivos só são publicados depois do Gate 05.
- **Este documento:** traz o método, o status de cada item e as divergências.

## 1. Duas validações diferentes
| Validação | Pergunta | Referência | Conclusão permitida |
|---|---|---|---|
| **Classificação final** | A tabela da rodada 38 da Gold é a oficial? | Tabela da CBF, consultada em leitura, sem armazenar | Posição, P, J, V, E, D, GP, GC e SG conferem |
| **Estatísticas derivadas** | Os achados das análises estão certos? | Recálculo independente + segunda fonte de placar | O cálculo está certo **sobre os dados de entrada**. A tabela final conferir não valida, por exemplo, o placar do intervalo |

## 2. Classificação final × CBF
**Método:**
- Leitura das páginas da CBF (`cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/<ano>`) em 2026-12-09, sem login e sem contornar bloqueios.
- Comparação linha a linha com `fato_classificacao` (rodada 38), pareando os clubes pelo nome.
- Os valores da CBF não foram gravados no projeto.

| Temporada | Leitura da página | P, J, V, E, D, GP, GC, SG | Posição | Punições | Status |
|---|---|---|---|---|---|
| 2026 | Texto literal | 20/20 conferem | 18/20; ver divergência D1 | Nenhuma | **Em validação:** falta o visto do autor |
| 2025 | Resumo automático do fim da página | 20/20 conferem | 20/20 | Nenhuma | **Em validação:** conferência manual obrigatória |
| 2024 | Resumo automático do fim da página | 20/20 conferem | 20/20 | Nenhuma | **Em validação:** conferência manual obrigatória |
| 2023 | Resumo automático do fim da página | 20/20 conferem | 20/20 | Nenhuma | **Em validação:** conferência manual obrigatória |

O resumo automático pode errar ao transcrever uma página. Por isso, 2023–2025 só ficam validadas depois que o autor conferir a tabela do relatório local com as páginas da CBF.

### Divergências
| ID | Temporada | Descrição | Causa | Tratamento |
|---|---|---|---|---|
| D1 | 2026 | A Gold põe Grêmio e Mirassol juntos em 15º (`desempate_indisponivel = TRUE`). A CBF põe Mirassol em 15º e Grêmio em 16º | Os dois empatam até no confronto direto. Sobram os critérios de cartões e sorteio, que não têm fonte (`docs/business_rules/classificacao.md`) | **Esperada**, pela regra aprovada. Pontos e gols conferem. O Power BI deve exibir a nota de posição compartilhada |

Nenhuma outra divergência foi encontrada.

## 3. Achados preliminares — recálculo independente
**Método:**
- Script em Python puro sobre `silver.partidas`.
- Não usa `sql/analytics/` nem a Gold.
- Usa outra implementação para tabela, turnos, sequências, gols por tempo e mando.
- O resultado foi comparado com o relatório de análises e com `fato_classificacao`.

| # | Achado | Recálculo independente | Segunda fonte do dado de entrada | Status |
|---|---|---|---|---|
| 1 | Posição na 8ª rodada | Confere | Placar final: ver seção 4 | Validado internamente. Atenção: a tabela é acumulada pelo número da rodada, e a publicada na época pode diferir se houve jogo remarcado |
| 2 | Posição final | Confere | CBF (seção 2) | Em validação (visto do autor) |
| 3 | Pontos por blocos de rodadas | Confere | Placar final | Validado internamente |
| 4 | Pontos no 2º turno | Confere | Placar final | Validado internamente |
| 5 | 2º turno × todos os clubes, 2023–2026 | Confere | Placar final | Validado internamente |
| 6 | Sequência final de vitórias | Confere (ordem cronológica) | Placar final e datas | Validado internamente |
| 7 | Gols por tempo de jogo | Confere | **Placar do intervalo:** parcial (seção 4) | Pendente: falta segunda fonte para parte dos jogos |
| 8 | Desempenho perdendo no intervalo | Confere | **Placar do intervalo:** parcial | Pendente: idem |
| 9 | Aproveitamento mandante × visitante | Confere | Placar final | Validado internamente |
| 10 | Ataque e defesa × demais clubes | Confere | Placar final; gols totais conferem com a CBF | Validado internamente |

"Validado internamente" significa que o cálculo está certo e que o placar final foi confirmado por mais de uma fonte. Não é uma validação oficial da estatística.

## 4. Cobertura da segunda fonte de placar (jogos do Cruzeiro)
| Temporada | Segunda fonte | Placar final | Placar do intervalo |
|---|---|---|---|
| 2023 | API-Football | 38/38, 0 divergências | 38/38, 0 divergências |
| 2024 | Nenhuma (a lista de jogos da API-Football ainda não foi baixada) | Só a CBF, nos totais da tabela | **0/38** |
| 2025 | openfootball | 38/38, 0 divergências | 32/38, 0 divergências |
| 2026 | openfootball | 28/38, 0 divergências | 27/38, 0 divergências |

## 5. O que depende do autor
1. Abrir as quatro páginas da CBF e marcar a tabela do relatório local. Isso é obrigatório para 2023–2025 e serve como visto em 2026.
2. Para os achados 7 e 8: conferir nas súmulas da CBF o placar do intervalo dos jogos do Cruzeiro sem segunda fonte (os 38 de 2024 e 11 de 2026). Outra opção é baixar a lista de jogos de 2024 da API-Football, que custa 1 requisição:
   ```powershell
   .\.venv\Scripts\python.exe main.py ingest --source api-football --season 2024 --max-requests 1
   ```
   Local: PowerShell, pasta `C:\caminho\para\cruzeiro-2026-football-analytics`.
