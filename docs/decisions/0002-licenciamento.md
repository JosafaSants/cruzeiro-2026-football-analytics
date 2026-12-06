# ADR 0002 — Licenciamento

- **Status:** Proposto (Gate 01)
- **Data:** 2026-12-06

## Contexto
O repositório será público e combina código autoral com dados de terceiros cujas licenças ainda não foram verificadas.

## Decisão
- **Código, SQL, DAX e documentação autorais:** licença **MIT** — permissiva, amplamente reconhecida por
  recrutadores e compatível com reutilização em outros projetos.
- **Dados de terceiros:** fora do escopo da licença MIT. Não são versionados (`data/` ignorado) até que a
  licença de cada fonte seja confirmada no Gate 02.
- **Escudos, fotos e marcas:** não utilizados sem verificação de termos de uso.

## Alternativas consideradas
- **Apache 2.0:** proteção explícita de patentes, irrelevante para este contexto; mais verbosa.
- **CC BY 4.0 para a documentação:** possível no futuro, caso os textos analíticos ganhem valor editorial próprio.

## Consequências
Qualquer pessoa pode reutilizar o código; a reprodução dos dados exige executar o pipeline com acesso próprio às fontes.
