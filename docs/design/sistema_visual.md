# Sistema visual do relatório (Missão 03, BI-005)

Identidade inspirada no azul e branco do Cruzeiro, **sem escudo, fotos ou marcas** (regra 9 do `CLAUDE.md`). Todas as páginas dizem "projeto independente e não oficial" no cabeçalho e no rodapé.
Tema: `powerbi/project/Cruzeiro2026.Report/StaticResources/RegisteredResources/Cruzeiro2026.json` ("Cruzeiro 2026 v2").

## Cores
| Papel | Cor | Uso |
|---|---|---|
| Principal (clube) | `#0A2D6E` azul-marinho | Série do clube, gols marcados, cabeçalho, valores dos indicadores |
| Secundária | `#1F5FBF` azul | Forma recente, barras de destaque das frases, botão em foco |
| Secundária clara | `#8DB3E8` | 1º turno, gradiente da matriz de transição |
| Referência (liga) | `#7F8B9C` cinza | Média da liga em todos os gráficos |
| Vitória | `#14532D` verde-escuro | Resultado final |
| Empate | `#6B7280` cinza médio | Resultado final |
| Derrota / gols sofridos | `#DB7536` laranja-claro | Resultado final, gols sofridos |
| Destaque | `#B7791F` dourado | Pontos anotados no gráfico de posição (pior posição e posição final) |
| Texto | `#1B2A41` / `#5B6878` | Principal / secundário (rótulos, rodapé, cabeçalho de tabela) |
| Fundo da página / cartões / bordas | `#F3F6FA` / `#FFFFFF` / `#DCE3EC` | Sem sombras nem gradientes |

**Regra fixa:** azul-marinho = clube, cinza = liga, verde/cinza/laranja = vitória/empate/derrota. Vitória, empate e derrota vão do escuro ao claro, e cada série tem legenda e rótulo, para não depender só da cor.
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
| Eixos, legendas | 11–12 pt |
| Tabelas | 13 pt (matriz da reação 18 pt, tabela ao lado 16 pt) |
| Rótulos de dados | 10 pt |
| Rodapé | 11 pt, texto secundário |

## Grade e espaçamento (página 1920 × 1080)
- Margem lateral de 32 px e espaçamento de 16 px entre visuais. Bordas de 1 px com raio 8.
- **Cabeçalho (0–88):** nome da página, linha do projeto e 6 botões de navegação. A página atual fica com o botão branco.
- **Barra de contexto (100–172):** texto dinâmico `Contexto da Seleção` (clube · temporada · jogos · última rodada) e filtros de Temporada e Clube. Os filtros ficam sincronizados entre as páginas e aceitam uma única seleção.
- **Conteúdo (184–1000):** indicadores no alto e gráficos abaixo, ordenados por importância.
- **Rodapé (1008–1072):** fonte, aviso de projeto não oficial e nota de método da página.

## Formatos numéricos
Os formatos vêm das medidas: aproveitamento `0,0%`; posição `0º`; médias `0,00`; variação `+0,0%`; turno `1º turno` / `2º turno` (formato da coluna `dim_rodada[turno]`).

## Princípios aplicados
- Os textos dinâmicos saem de medidas. Nenhum texto estático fala de 2026 ou do Cruzeiro: o nome do projeto aparece só como marca.
- Gráficos por temporada (Ataque e Defesa) ignoram o filtro de temporada (`visualInteractions` = `NoFilter`), e a página Histórico não tem esse filtro.
- Indicadores sem fonte (finalizações, posse, xG) não aparecem. O rodapé de Ataque e Defesa diz que estão indisponíveis.
- Todos os visuais têm texto alternativo. A ordem de tabulação segue a leitura: cabeçalho, navegação, contexto, filtros, indicadores, gráficos e rodapé.
- Os 13 gráficos e tabelas principais têm uma dica (ícone "?" no cabeçalho do visual) com a definição da métrica.
- O gráfico de posição anota a última rodada na pior posição e a posição final (medida `Posição em Destaque`).

## Contraste medido (WCAG 2.x, fórmula de luminância relativa)
Cálculo por script sobre as cores do tema. Não substitui teste com usuários nem com leitor de tela.

| Par | Razão | Referência |
|---|---|---|
| Texto `#1B2A41` / branco | 14,4:1 | ≥ 4,5 (texto) |
| Texto secundário `#5B6878` / branco · / fundo | 5,7:1 · 5,2:1 | ≥ 4,5 |
| Branco / cabeçalho `#0A2D6E` · linha do projeto `#C9D8F0` / cabeçalho | 13,0:1 · 9,0:1 | ≥ 4,5 |
| Texto / gradientes (`#D3EBDC`, `#F8E0D6`, `#8DB3E8`) | 11,5 · 11,4 · 6,7:1 | ≥ 4,5 |
| Rótulo branco / vitória `#14532D` · branco / empate `#6B7280` · texto / derrota `#DB7536` | 9,1 · 4,8 · 4,6:1 | ≥ 4,5 |
| Séries sobre branco: clube, liga, vitória, empate, derrota, destaque | 13,0 · 3,5 · 9,1 · 4,8 · 3,2 · 3,6:1 | ≥ 3 (objetos gráficos) |

Antes da correção: liga `#A7B1BE` 2,2:1, destaque 2,3:1, e vitória × derrota com a mesma luminância (1,0:1, indistinguíveis para quem não diferencia cores).

## Avaliação visual (2026-12-09)
**Como foi feita:**
- Autoavaliação de quem construiu o relatório, sobre capturas reais do Desktop (`portfolio/capturas/missao03/`, local).
- Tende a ser otimista: falta uma revisão independente.
- A coluna "Antes" é a minha reavaliação das capturas antigas (a auditoria anterior deu 6,1). "v2" é o primeiro commit da Missão 03; "v2.1" inclui as dicas, as anotações e a paleta corrigida.

| # | Dimensão | Antes | v2 | v2.1 | O que ainda falta |
|---|---|---|---|---|---|
| 1 | Hierarquia visual | 6 | 8,5 | 8,5 | — |
| 2 | Identidade visual | 6 | 8,5 | 8,5 | — |
| 3 | Consistência de cores | 6 | 9 | 9 | — |
| 4 | Tipografia | 6 | 8 | 8,5 | — |
| 5 | Legibilidade | 6 | 8 | 8,5 | O rodapé ainda ocupa 2 linhas |
| 6 | Alinhamento | 7 | 8,5 | 8,5 | — |
| 7 | Espaçamento | 6 | 8,5 | 8,5 | — |
| 8 | Distribuição dos componentes | 5 | 8 | 8 | O eixo de posição não mostra o tick "1º" |
| 9 | Escolha dos gráficos | 5 | 8,5 | 8,5 | — |
| 10 | Quantidade de informações | 6 | 8,5 | 8,5 | — |
| 11 | Navegação | 4 | 8,5 | 8,5 | No Desktop os botões exigem Ctrl+clique (no serviço, clique simples) |
| 12 | Experiência do usuário | 6 | 8 | 8,5 | Sem layout móvel |
| 13 | Data storytelling | 6 | 8 | 8,5 | — |
| 14 | Acessibilidade | 5 | 7 | 7,5 | Sem teste com leitor de tela nem com usuários. **Não há declaração de conformidade** |
| 15 | Adequação ao portfólio | 5 | 8 | 8 | Divulgação das capturas depende do Gate 05 e da licença (ADR 0002) |
| | **Média** | **5,6** | **8,2** | **8,4** | Meta de 8,5 **não atingida** |

Para chegar a 8,5 falta o que não depende só de código:
- teste com leitor de tela e ordem de tabulação no serviço;
- revisão independente;
- liberação para o portfólio (Gate 05 e licença).
