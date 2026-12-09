# Sistema visual do relatório (Missão 03, BI-005)

Identidade inspirada no azul e branco do Cruzeiro, **sem escudo, fotos ou marcas** (regra 9 do `CLAUDE.md`). Todas as páginas dizem "projeto independente e não oficial" no cabeçalho e no rodapé.
Tema: `powerbi/project/Cruzeiro2026.Report/StaticResources/RegisteredResources/Cruzeiro2026.json` ("Cruzeiro 2026 v2").

## Cores
| Papel | Cor | Uso |
|---|---|---|
| Principal (clube) | `#0A2D6E` azul-marinho | Série do clube, gols marcados, cabeçalho, valores dos indicadores |
| Secundária | `#1F5FBF` azul | Forma recente, barras de destaque das frases, botão em foco |
| Secundária clara | `#8DB3E8` | 1º turno, gradiente da matriz de transição |
| Referência (liga) | `#A7B1BE` cinza | Média da liga em todos os gráficos |
| Vitória | `#1E7B45` verde | Resultado final |
| Empate | `#A7B1BE` cinza | Resultado final |
| Derrota / gols sofridos | `#C2410C` laranja-escuro | Resultado final, gols sofridos |
| Texto | `#1B2A41` / `#5B6878` | Principal / secundário (rótulos, rodapé, cabeçalho de tabela) |
| Fundo da página / cartões / bordas | `#F3F6FA` / `#FFFFFF` / `#DCE3EC` | Sem sombras nem gradientes |

**Regra fixa:** azul-marinho = clube, cinza = liga, verde/cinza/laranja = vitória/empate/derrota. Verde e laranja têm luminâncias diferentes, e cada série tem legenda e rótulo, para não depender só da cor.
**Formatação condicional:** aproveitamento em gradiente claro (`#F8E0D6` → `#D3EBDC`); a matriz de transição vai de branco a `#8DB3E8`. O texto fica escuro sobre os dois.

## Tipografia (Segoe UI)
| Elemento | Tamanho |
|---|---|
| Título da página (cabeçalho) | 24 pt, negrito, branco |
| Linha do projeto (cabeçalho) | 11 pt, `#C9D8F0` sobre o marinho |
| Valor dos indicadores | 30 pt Semibold, marinho |
| Rótulo dos indicadores | 12 pt, texto secundário |
| Frases (V-E-D, comparação) | 18 pt |
| Título dos visuais | 14 pt Semibold |
| Eixos, legendas, tabelas | 11–12 pt (matriz da reação 18 pt, tabela ao lado 16 pt) |
| Rótulos de dados | 10 pt |
| Rodapé | 10 pt, texto secundário |

## Grade e espaçamento (página 1920 × 1080)
- Margem lateral de 32 px e espaçamento de 16 px entre visuais. Bordas de 1 px com raio 8.
- **Cabeçalho (0–88):** nome da página, linha do projeto e 6 botões de navegação. A página atual fica com o botão branco.
- **Barra de contexto (100–172):** texto dinâmico `Contexto da Seleção` (clube · temporada · jogos · última rodada) e filtros de Temporada e Clube. Os filtros ficam sincronizados entre as páginas e aceitam uma única seleção.
- **Conteúdo (184–1000):** indicadores no alto e gráficos abaixo, ordenados por importância.
- **Rodapé (1012–1068):** fonte, aviso de projeto não oficial e nota de método da página.

## Formatos numéricos
Os formatos vêm das medidas: aproveitamento `0,0%`; posição `0º`; médias `0,00`; variação `+0,0%`; turno `1º turno` / `2º turno` (formato da coluna `dim_rodada[turno]`).

## Princípios aplicados
- Os textos dinâmicos saem de medidas. Nenhum texto estático fala de 2026 ou do Cruzeiro: o nome do projeto aparece só como marca.
- Gráficos por temporada (Ataque e Defesa) ignoram o filtro de temporada (`visualInteractions` = `NoFilter`), e a página Histórico não tem esse filtro.
- Indicadores sem fonte (finalizações, posse, xG) não aparecem. O rodapé de Ataque e Defesa diz que estão indisponíveis.
- Todos os visuais têm texto alternativo. A ordem de tabulação segue a leitura: cabeçalho, navegação, contexto, filtros, indicadores, gráficos e rodapé.

## Avaliação visual (2026-12-09)
**Como foi feita:**
- Autoavaliação de quem construiu o relatório, sobre capturas reais do Desktop (`portfolio/capturas/missao03/`, local).
- Tende a ser otimista: falta uma revisão independente.
- A coluna "Antes" é a minha reavaliação das capturas antigas. A auditoria anterior deu média 6,1.

| # | Dimensão | Antes | Depois | O que ainda falta |
|---|---|---|---|---|
| 1 | Hierarquia visual | 6 | 8,5 | — |
| 2 | Identidade visual | 6 | 8,5 | — |
| 3 | Consistência de cores | 6 | 9 | — |
| 4 | Tipografia | 6 | 8 | Rodapé de 10 pt e tabelas de 12 pt ficam pequenos em telas menores |
| 5 | Legibilidade | 6 | 8 | Rótulos de % com 2 casas nas barras 100% |
| 6 | Alinhamento | 7 | 8,5 | — |
| 7 | Espaçamento | 6 | 8,5 | — |
| 8 | Distribuição dos componentes | 5 | 8 | O eixo de posição não mostra o tick "1º" |
| 9 | Escolha dos gráficos | 5 | 8,5 | — |
| 10 | Quantidade de informações | 6 | 8,5 | — |
| 11 | Navegação | 4 | 8,5 | No Desktop os botões exigem Ctrl+clique (no serviço, clique simples) |
| 12 | Experiência do usuário | 6 | 8 | Sem tooltips personalizados nem layout móvel |
| 13 | Data storytelling | 6 | 8 | Sem anotação no gráfico de posição (pior posição, início da sequência) |
| 14 | Acessibilidade | 5 | 7 | Sem teste com leitor de tela nem medição de contraste com ferramenta. **Não há declaração de conformidade** |
| 15 | Adequação ao portfólio | 5 | 8 | Divulgação das capturas depende do Gate 05 e da licença (ADR 0002) |
| | **Média** | **5,6** | **8,2** | Meta de 8,5 **não atingida** |

Para chegar a 8,5 faltam:
- teste de acessibilidade (leitor de tela, contraste medido, ordem de tabulação no serviço);
- rodapé de 11 pt;
- rótulos de % sem casas decimais;
- anotações no gráfico de posição;
- tooltips de página com a explicação das métricas;
- revisão independente.
