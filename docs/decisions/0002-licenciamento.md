# ADR 0002 — Licenciamento

- **Status:** Aceito para o código (Gate 01). Dados de terceiros **em investigação** (DATA-013, 2026-12-09).
- **Data:** 2026-12-06 · revisado em 2026-12-09.

## Contexto
O repositório é público e combina código autoral com dados de terceiros.
**A licença MIT cobre apenas o código autoral. Ela não licencia os dados das fontes.**

## Decisão
- **Código, SQL, DAX e documentação autorais:** licença **MIT**. É permissiva e amplamente reconhecida.
- **Dados de terceiros:** fora do escopo da licença MIT.
  - Ficam só na máquina do autor (`data/` ignorado no Git) até cada permissão abaixo ser confirmada.
  - Quem quiser reproduzir o projeto executa o pipeline com o próprio acesso às fontes.
- **Escudos, fotos e marcas:** não são usados sem verificar os termos de uso.

## Investigação dos termos (DATA-013, 2026-12-09)
Leitura das páginas públicas, sem login. Não é parecer jurídico.

| Fonte | Documento lido | Situação |
|---|---|---|
| football-data.org | "General Terms and Conditions" (atualizados em 01/06/2018), na página [client/register](https://www.football-data.org/client/register). A página `/terms` devolve 404 | Lido |
| API-Football (api-sports.io) | Nenhum. `api-football.com/terms` e `/documentation-v3` devolvem 403; `api-sports.io/terms` e `dashboard.api-football.com/terms` devolvem 404 | **Não lido** |
| openfootball | [LICENSE.md](https://github.com/openfootball/football.json/blob/master/LICENSE.md) do `football.json` (CC0 1.0) e README do repositório de dados do Brasil | Lido |
| CBF (só conferência) | [Termos de uso](https://www.cbf.com.br/termos-de-uso), seção 6 | Lido no Gate 02 |

### Matriz de permissões
Legenda: ✅ permitido pelo texto · ⚠️ permitido com condição · ❓ o texto não trata do assunto · ❌ proibido · — não se aplica.

| Uso | football-data.org | API-Football | openfootball (CC0) | CBF |
|---|---|---|---|---|
| Acesso aos dados | ⚠️ Com conta e chave; a chave vale para uma única aplicação (2.3); limite de 10 req/min no plano gratuito | ⚠️ Com conta e chave (observado); termos não lidos | ✅ | ✅ Leitura no site |
| Armazenamento local | ❓ | ❓ | ✅ | ❌ Não armazenar (decisão do projeto, pela seção 6) |
| Tratamento | ❓ | ❓ | ✅ | — |
| Exibição de resultados agregados | ⚠️ Exige atribuição (7.1); após cancelar a conta, é proibido referenciar os dados (9.1) | ❓ | ✅ | ❌ Reprodução proibida |
| Screenshots publicados | ❓ Os gráficos e logos pertencem aos titulares (9.2) | ❓ | ✅ | ❌ |
| Redistribuição dos dados brutos | ❓ | ❓ | ✅ | ❌ |
| Redistribuição dos dados tratados | ❓ | ❓ | ✅ | ❌ |
| Power BI público (Publicar na Web) | ⚠️ Mesmo caso da exibição agregada; a carga dos dados no relatório é redistribuição ❓ | ❓ | ✅ | ❌ |
| Compartilhar PBIX/PBIP com dados incorporados | ❓ Equivale a redistribuir os dados | ❓ | ✅ | ❌ |
| Atribuição | ⚠️ Obrigatória: "Football data provided by the Football-Data.org API" (7.1) | ❓ | Não exigida | — |
| Uso comercial | ❓ Não restringe; há planos pagos e uso justo (3) | ❓ | ✅ | ❌ |

Outros pontos do football-data.org: a chave não pode ser gravada em repositório de código aberto (6.1), regra que o projeto já segue; a lei aplicável é a da Holanda (10.1); os termos podem mudar a qualquer momento (11.1).

## Consequências e regras em vigor
1. **Nada muda no Git:** Bronze, Silver, Gold, relatórios locais e qualquer PBIX ou PBIP **com dados** continuam fora do repositório.
2. **PBIP no Git só com a definição** (TMDL, PBIR, Power Query), sem cache de dados (`.pbi/cache.abf` já está ignorado).
3. **Resultados agregados** (posts, README, screenshots) só serão publicados depois de:
   - o autor confirmar os termos da API-Football;
   - o autor aceitar o risco do ❓ do football-data.org ou obter confirmação por escrito;
   - os indicadores passarem pelo Gate 05.

   Toda exibição levará a atribuição do football-data.org.
4. **Publicar na Web (Power BI)**: não será usado até a confirmação dos termos. A alternativa é publicar screenshots com atribuição, se a confirmação permitir.
5. **openfootball (CC0):** pode ser versionado, por exemplo como fixture de teste. Hoje não é necessário.

## Intervenção necessária do autor
| Fonte | Ação | Onde |
|---|---|---|
| API-Football | Ler os termos de uso com a conta logada (ou no fluxo de cadastro) e anotar o que dizem sobre exibição pública, screenshots e redistribuição | dashboard.api-football.com (logado) |
| football-data.org | Opcional: perguntar por e-mail se é permitido exibir resultados agregados num dashboard público e publicar screenshots, citando a cláusula 7.1 | Contato indicado no site |

## Alternativas consideradas
- **Apache 2.0:** proteção explícita de patentes, irrelevante aqui; mais verbosa.
- **CC BY 4.0 para a documentação:** possível no futuro, se os textos analíticos ganharem valor editorial próprio.
