# Conferência manual das classificações com a CBF (Gate 05)

O autor faz esta conferência. A tabela abaixo diz **o que conferir**. Os números ficam fora do Git: estão no relatório local `data/validation/data012_conferencia.md` e no Power BI, página Comparação Histórica. Os termos da CBF proíbem reproduzir a tabela oficial (`validacao_data012.md`).

## Onde conferir
| Temporada | Página oficial | Status |
|---|---|---|
| 2023 | https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2023 | Pendente (autor) |
| 2024 | https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2024 | Pendente (autor) |
| 2025 | https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2025 | Pendente (autor) |
| 2026 | https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026 | Lida em 2026-12-09 (visto do autor opcional) |

## Campos, para os 20 clubes de cada temporada
Marque ✔ ou ✘ no relatório local:
- posição;
- pontos (P);
- jogos (J);
- vitórias (V), empates (E) e derrotas (D);
- gols pró (GP), gols contra (GC) e saldo (SG).

Exceção conhecida: em 2026, Grêmio e Mirassol aparecem com posição compartilhada (`validacao_data012.md`, D1).

## Os quatro tipos de validação
| Tipo | O que garante | Situação |
|---|---|---|
| SQL × DAX | As medidas do Power BI calculam o mesmo que o SQL independente sobre a Gold | Feita: TEST-002, BI-004 e Missão 03 (`docs/methodology/medidas_dax.md`) |
| Resultados das partidas | Placares e datas da Gold batem com uma segunda fonte | Parcial: openfootball e API-Football. Placar do intervalo sem segunda fonte em 2024 e em parte de 2026 (`validacao_data012.md`, achados 7 e 8) |
| Classificações oficiais | A tabela final da Gold é a da CBF | 2026 lida; **2023–2025 pendentes** (esta página) |
| Descobertas esportivas | As frases das análises (ex.: "melhor 2º turno") se sustentam | Cada achado tem status próprio em `validacao_data012.md`. **Uma classificação final que confere não valida as descobertas** |
