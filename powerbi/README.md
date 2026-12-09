# Power BI — projeto PBIP (BI-001)

- **Projeto:** `project/Cruzeiro2026.pbip`. O modelo semântico fica em TMDL (`Cruzeiro2026.SemanticModel/definition/`) e o relatório em PBIR (`Cruzeiro2026.Report/definition/`).
- **Status (2026-12-09):** modelo semântico criado e atualizado com dados reais no Power BI Desktop 2.160. As medidas DAX (BI-002) e as páginas (BI-003) ainda não existem. O Gate 06 está pendente.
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

## O que o MCP faz e o que não faz
O servidor `powerbi-authoring-local` edita o **modelo semântico**: tabelas, Power Query, parâmetros, relações, colunas, medidas, hierarquias e atualização. Ele também roda consultas DAX.
Ele **não** cria páginas nem visuais. As páginas serão feitas no Power BI Desktop ou nos arquivos PBIR.

## Atribuição
Football data provided by the Football-Data.org API. Projeto independente e não oficial.
