# Power BI — projeto PBIP (BI-001)

- **Projeto:** `project/Cruzeiro2026.pbip`. O modelo semântico fica em TMDL (`Cruzeiro2026.SemanticModel/definition/`) e o relatório em PBIR (`Cruzeiro2026.Report/definition/`).
- **Status (2026-12-09):** modelo semântico, 48 medidas DAX (BI-002 e BI-004, catálogo em `docs/methodology/medidas_dax.md`), tema e 6 páginas (BI-003) abertos e conferidos no Power BI Desktop 2.160. Gate 06 aprovado em 2026-12-09.
- **Sem dados no Git:** o cache (`.pbi/cache.abf`) e qualquer `.pbix` ficam fora do Git (`.gitignore`), pelo ADR 0002.

## Como abrir
1. Gere a Gold: `python main.py gold`.
2. Abra `project/Cruzeiro2026.pbip` no Power BI Desktop.
3. Se a sua pasta for outra, ajuste o parâmetro **`CaminhoGold`** em *Transformar dados → Editar parâmetros*. Ele deve apontar para a pasta `data\gold` do seu clone. É o único caminho absoluto do modelo.
4. Clique em **Atualizar**.

## Como o modelo lê os dados
- `CaminhoGold`: parâmetro de texto com a pasta dos Parquet da Gold.
- `LerGold(tabela)`: função do Power Query que lê `CaminhoGold\<tabela>.parquet`. Cada tabela chama a função e define os tipos das colunas.

## Modelo semântico
| Tabela | Papel | Relações (todas 1:N, filtro numa só direção, ativas) |
|---|---|---|
| `dim_temporada` | Temporada | → `dim_rodada` |
| `dim_rodada` | Rodada, turno | → `fato_partidas`, `fato_desempenho_clube`, `fato_classificacao` |
| `dim_calendario` | Tabela de datas (marcada) | → `fato_partidas`, `fato_desempenho_clube` |
| `dim_clube` | Clube da linha | → `fato_desempenho_clube`, `fato_classificacao` |
| `dim_adversario` | Cópia de `dim_clube` no papel de adversário | → `fato_desempenho_clube[adversario_id]` |
| `fato_partidas` | 1 linha por partida | Sem relação com clubes (evita dois caminhos de filtro) |
| `fato_desempenho_clube` | Clube × partida | Base das medidas |
| `fato_classificacao` | Snapshot acumulado clube × rodada | **Semiaditivo:** as medidas devem ler a última rodada do contexto |

- **Hierarquias:** Temporada > Turno > Rodada (`dim_rodada`) e Ano > Mês > Dia (`dim_calendario`).
- **Medidas implícitas desativadas** (`discourageImplicitMeasures`). As colunas numéricas dos fatos ficam ocultas, e toda agregação vai passar por medidas explícitas, o que impede somar a classificação entre rodadas.
- **Fora desta versão:** jogadores e eventos (API-Football, cobertura parcial).
- **Decisões e motivos:** em `docs/data_dictionary/gold.md`, seção "Revisão do modelo".

## Validação feita (2026-12-09, DAX no modelo aberto no Desktop)
- As contagens de linhas das 8 tabelas são iguais às da Gold (4, 152, 1.461, 29, 29, 1.520, 3.040 e 3.040).
- Nenhuma linha órfã nas relações com clube, adversário, data e rodada.
- O filtro temporada → rodada → fato devolve o mesmo total de pontos que a Gold.

## Relatório (BI-003)
- **Tema:** `Cruzeiro2026.Report/StaticResources/RegisteredResources/Cruzeiro2026.json` (azul-escuro e branco, cartões com borda suave).
- **Em toda página (16:9, 1920 × 1080):** faixa de título, segmentadores de Clube e Temporada sincronizados (padrão: Cruzeiro, 2026) e rodapé com a fonte e o aviso de projeto independente e não oficial.

| Página | Conteúdo |
|---|---|
| Visão Geral | Cartões de posição, pontos, resultados, gols e forma; posição por rodada (1º no alto); aproveitamento por turno × liga |
| Evolução da Campanha | Pontos acumulados e posição por rodada; forma dos últimos 5 jogos por data real; tabela rodada a rodada |
| Ataque e Defesa | Gols, médias e jogos sem sofrer/marcar; gols marcados × sofridos por tempo de jogo; gols marcados e sofridos por jogo × liga |
| Adversários e Mando | Aproveitamento como mandante e visitante × liga; tabela por adversário |
| Comparação Histórica | Aproveitamento por temporada × liga; pontos acumulados por rodada em cada temporada; resumo 2023–2026 |
| Capacidade de Reação | Situação no intervalo, pontos recuperados/perdidos e resultado final por situação no intervalo (não equivale a "sofrer o primeiro gol") |

- **Polimento P1 (BI-004):** títulos dinâmicos (medidas da pasta "9. Títulos") nos gráficos de posição, turno, gols por tempo, reação e histórico; eixo de posição invertido; linhas retas; sem subtítulos automáticos.
- **Como foi feito:** os arquivos PBIR foram escritos fora do Desktop, validados contra os esquemas JSON oficiais da Microsoft e depois abertos e conferidos no Desktop. O Desktop regravou os arquivos no próprio formato ao salvar.

## O que o MCP faz e o que não faz
O servidor `powerbi-authoring-local` edita o **modelo semântico**: tabelas, Power Query, parâmetros, relações, colunas, medidas, hierarquias e atualização. Ele também roda consultas DAX.
Ele **não** cria páginas nem visuais. As páginas foram feitas nos arquivos PBIR.

## Atribuição
Football data provided by the Football-Data.org API. Projeto independente e não oficial.
