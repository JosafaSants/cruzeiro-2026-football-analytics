# Contribuindo

Este é um projeto de portfólio individual, mas sugestões e correções são bem-vindas via *issues* e *pull requests*.

## Ambiente
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env   # preencha apenas se for executar a ingestão
python main.py check-env
```

## Antes de abrir um PR
```powershell
ruff check .
mypy
pytest -m "not network"
```

## Convenções
- **Commits semânticos:** `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `data:`.
- **Python:** tipagem estrita, funções pequenas, logging via `cruzeiro_analytics.utils.logging`.
- **SQL:** palavras-chave em maiúsculas, indentação consistente, CTEs nomeadas, sem linhas em branco desnecessárias.
- **DAX:** medidas explícitas, organizadas em pastas de exibição e documentadas no catálogo de indicadores.
- **Dados:** nunca versionar dados de terceiros sem licença confirmada; nunca usar dados fictícios em análises.
- **Segredos:** nunca versionar `.env`, tokens ou chaves.
- Decisões técnicas relevantes viram ADR em `docs/decisions/`.
