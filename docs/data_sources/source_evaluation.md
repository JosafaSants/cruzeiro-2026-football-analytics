# Avaliação das fontes de dados (Etapa 02 / DATA-001…006)

- **Data da investigação:** 2026-12-06
- **Status:** parcial. A API-Football ainda não foi testada, porque a chave não está no `.env`.
- **Evidências reproduzíveis:** `scripts/probe_sources.py` e `docs/data_sources/evidence/*.json`.
  Os arquivos de evidência guardam apenas metadados (contagens e nomes de campos), sem dados brutos.

## 1. Resumo executivo

1. **football-data.org** cobre 100% das partidas da Série A de 2023 a 2026 (4 × 380 jogos, todos `FINISHED`; a temporada 2026 terminou em 02/12).
   No plano gratuito, entrega apenas o **nível da partida**: placar final e do 1º tempo, rodada, data, árbitro (parcial) e estádio.
   **Não** entrega gols por jogador, escalações nem estatísticas.
2. As estatísticas por partida e por jogador (finalizações, posse, escalações, minutos) dependem da **API-Football**, que ainda está pendente de teste.
3. Os dois datasets do GitHub (**brasileirao-dataset** e **quintalinha-dados**) **não têm licença** e obtêm 2024–2026 de endpoints não oficiais do Sofascore e da ESPN.
   **Não são recomendados** para ingestão.
4. **openfootball** (CC0, domínio público) serve para validar placares de forma cruzada. Seu 2026 está incompleto: 277 de 380 jogos.
5. Os **termos da CBF** proíbem reprodução e distribuição. A CBF serve apenas como referência manual de conferência, sem armazenar nem publicar seus dados.

## 2. Matriz comparativa

| Critério | football-data.org | API-Football | brasileirao-dataset | quintalinha-dados | openfootball | CBF |
|---|---|---|---|---|---|---|
| Tipo | API REST oficial | API REST oficial | Repositório GitHub | Repositório GitHub | Repositório GitHub | Site institucional |
| Autenticação | Token gratuito | Chave gratuita | Não | Não | Não | Não |
| Testado | ✅ | ⏳ chave ausente | ✅ (metadados) | ✅ (estrutura) | ✅ | Termos lidos |
| Série A 2023 | 380/380 | ⏳ | Sim | Desde 2012 (histórico) | Só `.txt` (repo `brazil`) | — |
| Série A 2024 | 380/380 | ⏳ | Sim | Sim | Só `.txt` | — |
| Série A 2025 | 380/380 | ⏳ | Sim | Sim | 380/380 | — |
| Série A 2026 | **380/380** (encerrada) | ⏳ | Sim | 380/380 | **277/380** | — |
| Placar final / 1º tempo | ✅ / ✅ | ⏳ | ✅ / — | ✅ / ✅ | ✅ / ✅ | ✅ |
| Árbitro | Parcial (2023 e 2026) | ⏳ | — | ✅ | — | ✅ (súmulas) |
| Estádio | ✅ (detalhe da partida) | ⏳ | ✅ | ✅ | — | ✅ |
| Gols por jogador / minuto | ❌ (só artilharia agregada) | ⏳ | ✅ | ✅ | — | ✅ (súmulas) |
| Assistências | Agregadas (`/scorers`) | ⏳ | — | — | — | — |
| Cartões | ❌ | ⏳ | ✅ | ✅ | — | ✅ |
| Escalações / formação | ❌ | ⏳ | ✅ (2024+) | ✅ | — | ✅ |
| Finalizações / posse | ❌ | ⏳ | ✅ | ✅ | — | — |
| xG | ❌ | ⏳ (a verificar) | ❌ | ❌ | ❌ | ❌ |
| Técnicos | ❌ | ⏳ | ✅ | — | — | — |
| Limite de uso | 10 req/min (observado no cabeçalho) | 100 req/dia (documentado pela fonte) | — | — | — | — |
| Origem dos dados | Própria | Própria | Adão Duque (2003–2023) + **API não oficial do Sofascore** (2024+) | openfootball + **ESPN** + football-data.co.uk | Comunidade | Oficial |
| Licença | Termos não localizados (`/terms` → 404) | Termos inacessíveis (403) | **Nenhuma** | **Nenhuma** | **CC0-1.0** | **Reprodução proibida** |
| Redistribuição no GitHub | ❓ Não confirmada | ❓ Não confirmada | ❌ | ❌ | ✅ | ❌ |
| Atualização | Contínua | Contínua | A cada 12 h (Actions) | A cada 3 h | Irregular | Contínua |

Legenda: ✅ disponível · ❌ indisponível · ⏳ pendente de teste · ❓ não confirmado · — não se aplica ou não encontrado.

## 3. Evidências dos testes

### football-data.org (`evidence/football-data.json`)
- `GET /v4/competitions/BSA` → 200. Temporadas de 2017 a 2026 disponíveis; temporada atual de 28/01/2026 a 02/12/2026, rodada 38.
- `GET /v4/competitions/BSA/matches?season=2023…2026` → 200 nas quatro temporadas: 380 partidas, todas `FINISHED`, 38 do Cruzeiro em cada uma.
- Campos da partida: `id, utcDate, status, matchday, stage, homeTeam, awayTeam, score{fullTime, halfTime, winner, duration}, referees, odds, lastUpdated`.
- `GET /v4/matches/{id}` adiciona `venue`, mas não traz `goals`, `lineup` nem `statistics` no plano gratuito.
- `GET /v4/competitions/BSA/scorers?season=2025` → 200, com `goals, assists, penalties, playedMatches` por jogador (agregado da temporada).
- **Limite de requisições observado:** cabeçalho `x-requests-available-minute`. Exceder o limite devolveu `429 "You reached your request limit"`. O script passou a espaçar as chamadas em 6,5 s.

### brasileirao-dataset (leeofernandes1980)
- 195 arquivos: CSVs históricos, data lake bronze/silver/gold e dashboard em Next.js. Último *push* em 06/12/2026.
- O README declara como fonte de 2024–2026 a "API pública do Sofascore". Na prática são endpoints não documentados, que o próprio workflow registra sendo bloqueados com 403.
- O repositório não tem licença, e o dataset original de 2003–2023 (adaoduque/Brasileirao_Dataset) também não.

### quintalinha-dados (duducoliveira)
- `brasileirao.json` (2026: 380 jogos `played`, com eventos e estatísticas), `partidas.json` (380 fichas com escalações, árbitro e público, vindas da ESPN) e `historico.json` (desde 2012).
- O repositório não tem licença. O README diz que "Escudos e nomes são marcas dos respectivos clubes".
- O README aponta como fontes openfootball, ESPN e football-data.co.uk.

### openfootball (football.json / brazil)
- Licença CC0-1.0.
- `2025/br.1.json`: 380/380 jogos com placar final e do 1º tempo. `2026/br.1.json`: 277/380, último jogo do Cruzeiro na 28ª rodada.
- 2023 e 2024 existem apenas como texto (`openfootball/brazil/2023_br1.txt`, `2024_br1.txt`).

### CBF
- `robots.txt` → 404.
- [Termos de uso](https://www.cbf.com.br/termos-de-uso) (versão 1.0, 15/07/2022), seção 6: proíbem cópia, reprodução, publicação e distribuição de conteúdo, com ou sem fins comerciais, sem autorização específica.

## 4. Limitações e riscos
- **Termos do football-data.org e da API-Football não confirmados.** Até a confirmação, os dados obtidos dessas APIs ficam apenas localmente (`data/` está no `.gitignore`).
  O repositório publica código e o pipeline que reproduz a coleta.
- Sem a API-Football, ficam **indisponíveis**:
  - estatísticas por partida (finalizações, posse);
  - eventos (gols por minuto, cartões);
  - escalações;
  - minutos jogados e métricas por 90 minutos.
- **xG**: nenhuma fonte com licença clara o oferece até agora. Ele será marcado como indisponível, salvo se a API-Football o incluir.
- Os nomes de clubes variam entre fontes (ex.: "Cruzeiro EC" × "Cruzeiro"). A Silver precisará de uma tabela de mapeamento testada.

## 5. Recomendação técnica (preliminar, para o Gate 02)
| Papel | Fonte | Justificativa |
|---|---|---|
| **Espinha dorsal (partidas, 2023–2026)** | football-data.org | API documentada, cobertura completa e verificada, identificadores estáveis |
| **Enriquecimento (estatísticas, eventos, jogadores)** | API-Football | Única API oficial candidata para esse nível de detalhe. **Depende do teste** de temporadas acessíveis no plano gratuito |
| **Validação cruzada de placares** | openfootball (CC0) | Domínio público, pode ser versionada como fixture de teste |
| **Conferência manual pontual** | CBF | Fonte oficial. Não será armazenada nem publicada |
| **Descartadas** | brasileirao-dataset, quintalinha-dados | Sem licença e derivadas de endpoints não oficiais (Sofascore/ESPN) |

## 6. Pendências para fechar o Gate 02
1. Preencher `API_FOOTBALL_KEY` no `.env` e executar `python scripts/probe_sources.py api-football`.
2. Confirmar os termos de uso do football-data.org e da API-Football no painel de cada conta, para saber se a redistribuição é permitida.
3. Decidir o escopo de páginas do Power BI conforme o resultado do item 1.
