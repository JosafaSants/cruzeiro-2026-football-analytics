# Política de Segurança

## Escopo
Projeto analítico local, sem serviços expostos. Os riscos principais são vazamento de credenciais de APIs e
redistribuição indevida de dados de terceiros.

## Práticas adotadas
- Credenciais apenas em `.env` local (ignorado pelo Git); `.env.example` contém somente nomes de variáveis.
- Segredos carregados como `SecretStr` e nunca registrados em logs.
- CI público executa testes sem rede e sem chaves (`pytest -m "not network"`).
- Teste automatizado verifica ausência de `.env` e de padrões de tokens nos arquivos versionados.
- Workflows do GitHub Actions com permissão mínima (`contents: read`).

## Como reportar uma vulnerabilidade
Não abra *issue* pública. Use o recurso **Private vulnerability reporting** do GitHub
(aba *Security* do repositório). Resposta esperada em até 7 dias.

## Se uma credencial vazar
1. Revogue a chave imediatamente no provedor.
2. Gere uma nova chave e atualize o `.env` local.
3. Remova o segredo do histórico Git antes de qualquer novo push.
