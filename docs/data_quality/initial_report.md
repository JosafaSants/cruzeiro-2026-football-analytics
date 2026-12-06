# Relatório de qualidade inicial (DATA-010 / DATA-011)

- **Data:** 2026-12-06 · **Script:** `scripts/eda_initial.py` · **Métricas:** `docs/data_quality/eda_metrics.json`
- **Bronze analisada:**
  - football-data.org: 2023–2026, partidas e artilharia;
  - API-Football 2023: lista de jogos completa e **22 de 38** jogos do Cruzeiro com detalhes (carga em lotes de 20 por execução);
  - openfootball: 2025–2026.

## 1. Resultado por verificação

| Verificação | Resultado | Status |
|---|---|---|
| Volume football-data.org | 380 partidas em cada temporada (2023–2026), 380 ids distintos | ✅ |
| Status das partidas | 100% `FINISHED` nas 4 temporadas | ✅ |
| Placar final / 1º tempo nulo | 0 em todas as temporadas | ✅ |
| Coerência `winner` × placar | 0 divergências | ✅ |
| Placar do 1º tempo maior que o final | 0 | ✅ |
| Integridade das rodadas | 20 clubes, 38 rodadas, no máximo 1 jogo por clube por rodada | ✅ |
| Confrontos duplicados (mesmo mandante × visitante) | 0 | ✅ |
| Árbitro ausente (football-data.org) | 2023: 125 · 2024: 356 · 2025: 358 · 2026: 137 | ⚠️ |
| football-data × API-Football (2023) | 380/380 pareadas; 0 divergências de placar final e do 1º tempo; **6 horários divergentes** | ✅ / ⚠️ |
| football-data × openfootball | 2025: 353 pareadas, 0 divergências · 2026: 261 pareadas, 0 divergências | ✅ |
| Detalhes API-Football (22 jogos) | 22/22 com eventos, escalações, estatísticas e jogadores; gols nos eventos = placar em 22/22 | ✅ |
| Estatísticas disponíveis (API-Football) | 17 tipos, incluindo **`expected_goals` (xG)** | ✅ |

## 2. Achados e tratamento proposto para a Silver

1. **Árbitro:** cobertura irregular no football-data.org (64% a 94% ausente por temporada).
   - Tratamento: `dim_arbitro` fica como **indisponível** para a análise da liga.
   - Para os jogos do Cruzeiro de 2023–2024, o árbitro vem da API-Football (0 ausentes).
2. **Horários divergentes (6 jogos em 2023):** o placar é igual nas duas fontes, então são provavelmente jogos remarcados.
   - Tratamento: a data e o horário oficiais vêm do football-data.org (fonte espinha dorsal).
   - A divergência será registrada na Silver como alerta de qualidade.
   - Os jogos remarcados importam para a classificação reconstruída por data efetiva.
3. **Nomes de clubes:** cada fonte usa um padrão próprio (ex.: "CA Mineiro" × "Atletico-MG" × "CA Mineiro").
   - O mapeamento foi obtido por **pareamento de partidas** (mesmo horário e placar), não por semelhança de texto.
   - O resultado foram 20/20 clubes mapeados em 2023 com a API-Football e 24 clubes em 2025–2026 com o openfootball.
   - Tratamento: `dim_clube` usa o id do football-data.org como chave, com uma tabela de mapeamento versionada e testada.
4. **openfootball incompleto:** 353/380 jogos com placar final em 2025 e 261/380 em 2026. Serve apenas para validação cruzada.
5. **Estádio:** não vem na lista de partidas do football-data.org; só vem no detalhe de cada jogo (1 requisição por jogo).
   - Para os jogos do Cruzeiro de 2023–2024 vem da API-Football.
   - Decisão pendente: buscar o estádio no football-data.org em lotes ou declará-lo indisponível nas demais partidas.

## 3. Conferência de sanidade (não é resultado analítico)
Classificação calculada a partir do football-data.org, com desempate simplificado (pontos, vitórias, saldo, gols pró):

| Temporada | Posição calculada | J | Pts | V | E | D | GP | GC |
|---|---|---|---|---|---|---|---|---|
| 2023 | 14º | 38 | 47 | 11 | 14 | 13 | 35 | 32 |
| 2024 | 9º | 38 | 52 | 14 | 10 | 14 | 43 | 41 |
| 2025 | 3º | 38 | 70 | 19 | 13 | 6 | 55 | 31 |
| 2026 | 3º | 38 | 72 | 22 | 6 | 10 | 63 | 52 |

**Pendente:** conferir manualmente com a tabela oficial da CBF antes de qualquer uso analítico.
Os critérios de desempate oficiais completos serão implementados na Gold (MODEL-002).

## 4. Pendências
- A API-Football ainda tem 54 jogos do Cruzeiro por baixar: 16 de 2023 e 38 de 2024. São cerca de 3 execuções de 20 requisições:
  ```powershell
  python main.py ingest --source api-football --season 2023 2024 --max-requests 20
  ```
- Decidir sobre o estádio das partidas que não são do Cruzeiro (item 2.5).
