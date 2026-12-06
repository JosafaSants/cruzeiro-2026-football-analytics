# Camada Bronze — dados brutos

- Cópia fiel do que a fonte retornou (JSON/CSV), sem transformação de conteúdo.
- Particionamento previsto: `bronze/<fonte>/<entidade>/ingestion_date=AAAA-MM-DD/<run_id>.<ext>`.
- Cada arquivo acompanha metadados de linhagem: fonte, endpoint/URL, versão, `run_id` e data/hora UTC da extração.
- **Não versionado no Git**: o conteúdo é regenerado pelo pipeline. Dados de terceiros só serão
  redistribuídos se a licença da fonte permitir (ver `docs/data_sources/`).
