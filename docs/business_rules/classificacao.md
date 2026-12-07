# Regra de negócio: classificação por rodada (MODEL-002)

Implementação: `sql/gold/03_classificacao.sql` → `fato_classificacao` (grão: clube × rodada).

## Acumulação
- A tabela da rodada N soma os jogos encerrados das rodadas 1 a N, **pelo número da rodada**, mesmo os disputados depois por remarcação (decisão do autor, 2026-12-07).
- Por isso, uma tabela intermediária pode diferir da que a CBF publicou na época. A tabela da última rodada não muda.

## Desempate (Regulamento Específico da Competição, art. 15)
Ordem: pontos → vitórias → saldo de gols → gols pró → confronto direto → menos cartões vermelhos → menos cartões amarelos → sorteio.

| Critério | Implementação |
|---|---|
| 1–3 (vitórias, saldo, gols pró) | Aplicados a todos os clubes. |
| 4. Confronto direto | Só quando **exatamente 2 clubes** seguem empatados depois dos critérios 1 a 3. Com 3 ou mais clubes ainda empatados, ele não se aplica (art. 15, § 2º, na leitura adotada pela CBF em 2026). Medida: pontos obtidos nos jogos entre os dois até a rodada. |
| 5–7 (cartões e sorteio) | **Indisponíveis**: não há fonte de cartões para a liga inteira, e o sorteio não é um dado. |

- Quando só os critérios 5 a 7 resolveriam o empate, os clubes ficam com a **mesma posição** e `desempate_indisponivel = TRUE` (decisão do autor, 2026-12-07). Nenhuma ordem é inventada.
- Assume-se que os critérios de 2023 a 2025 são os mesmos de 2026. Os sete critérios de 2025 conferem com os de 2026; os de 2023 e 2024 não foram conferidos no regulamento.

## Casos nos dados atuais
- 2026, rodada 38: Grêmio e Mirassol empatam até no confronto direto e dividem o 15º lugar, como relatou a imprensa (a decisão ficou para cartões ou sorteio).
- Rodadas com empate sem fonte: 2023: 5 · 2024: 3 · 2025: 6 · 2026: 6. Quase todas no início do campeonato.

## Conferência pendente
A tabela final calculada ainda precisa ser conferida pelo autor com a tabela oficial da CBF.
