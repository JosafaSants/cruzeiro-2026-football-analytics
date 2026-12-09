# Plano do Projeto — Cruzeiro 2026 — Football Analytics

## Objetivos
1. Demonstrar Engenharia de Dados de ponta a ponta (ingestão, Medallion, qualidade, linhagem, testes, CI).
2. Demonstrar Power BI avançado (PBIP/TMDL, DAX documentado e validado contra SQL).
3. Gerar análises esportivas originais e defensáveis sobre a temporada 2026 do Cruzeiro.
4. Produzir um repositório de referência público e material para 10 publicações no LinkedIn.

## Metas
| Meta | Alvo |
|---|---|
| Repositório público | 1 |
| Temporadas analisadas | 4 (2023–2026) |
| Páginas Power BI | 6 (Missão 02, 2026-12-09) |
| Pipelines automatizados e idempotentes | todos os da ingestão à Gold |
| Publicações LinkedIn preparadas | 10 |

## Etapas e gates
| Etapa | Descrição | Gate de saída | Prefixo |
|---|---|---|---|
| 01 | Repositório, ambiente, planejamento | Gate 01 | SETUP |
| 02 | Pesquisa e validação de fontes | Gate 02 | DATA |
| 03 | Análise exploratória (qualidade, cobertura) | Gate 03 | DATA |
| 04 | Arquitetura Medallion | Gate 03 | ENG |
| 05 | Pipelines de engenharia | Gate 04 | ENG / TEST |
| 06 | Modelagem dimensional | Gate 05 | MODEL |
| 07 | Análises esportivas | Gate 05 | MODEL |
| 08 | Power BI (PBIP) | Gate 06 | BI |
| 09 | Medidas DAX | Gate 06 | BI / TEST |
| 10 | Testes e qualidade | contínuo | TEST |
| 11 | Documentação profissional | Gate 07 | DOC |
| 12 | Personal branding / LinkedIn | Gate 07 | BRAND |
| — | Publicação | Gate 08 | — |

## Prioridades (Missão 02, 2026-12-09)
- Concluir o Gate 05 e iniciar o Gate 06 com os dados confiáveis da Gold.
- Sem APIs pagas, novas tecnologias ou expansão da arquitetura sem necessidade comprovada.
- A falta de estatísticas avançadas em 2026 e a carga incompleta da API-Football de 2023–2024 não bloqueiam o Power BI.
- Páginas do relatório: Visão Geral, Evolução da Campanha, Ataque e Defesa, Adversários e Mando, Comparação Histórica e Capacidade de Reação.

## Riscos principais
| Risco | Impacto | Mitigação |
|---|---|---|
| Fontes gratuitas sem dados de 2026 ou sem estatísticas avançadas (xG, eventos) | Alto | Gate 02 avalia cobertura real; indicadores ausentes marcados como indisponíveis |
| Licença impede redistribuição | Médio | Repositório publica código + pipeline; dados regenerados localmente pelo usuário |
| Limites de requisição de APIs gratuitas | Médio | Cache em Bronze, cargas incrementais, rate limiter no cliente |
| Divergência entre fontes (placares, datas, IDs) | Médio | Tabelas de mapeamento + testes de reconciliação + validação contra CBF |
| Automação limitada do Power BI fora da interface | Médio | PBIP/TMDL versionados; ações manuais documentadas |

## Cronograma de referência
Etapas sequenciais com aprovação em cada gate; o ritmo segue a disponibilidade de revisão do autor.
