# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

## [0.1.0] — 2026-12-06
### Adicionado
- Estrutura inicial do repositório com layout `src/` e camadas Medallion documentadas.
- Configuração por variáveis de ambiente (`pydantic-settings`) com segredos mascarados.
- Logging estruturado em JSON.
- Comando `python main.py check-env` para diagnóstico do ambiente.
- Testes de configuração e de higiene do repositório (sem rede, sem segredos).
- Workflow de CI (ruff, mypy, pytest) para Python 3.11 e 3.12.
- README (pt-BR e en), LICENSE (MIT, código autoral), CONTRIBUTING, SECURITY, CLAUDE.md.
- Planejamento: PROJECT_PLAN, BACKLOG, PROGRESS e ADRs 0001–0002.
