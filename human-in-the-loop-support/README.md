# Human-in-the-Loop Support Triage

API e workflow n8n para receber solicitações, sugerir categoria e prioridade com regras simples e encaminhar cada caso para revisão humana.

## Problema e solução

Solicitações repetidas podem ser organizadas automaticamente, mas uma classificação inicial não deve virar uma decisão irreversível. Este MVP registra a sugestão, mantém o chamado em `pending_review` e permite que uma pessoa confirme ou corrija a categoria.

## Arquitetura

`Webhook n8n -> FastAPI -> classificador determinístico -> SQLite -> endpoint de revisão humana`

A classificação atual é baseada em regras locais, não em um LLM. A interface de classificação permite substituir o mecanismo sem mudar o contrato da API.

## Requisitos e instalação

Python 3.10 ou superior.

```bash
python -m venv .venv
python -m pip install -e .
uvicorn support_triage.api:app --app-dir src --reload
```

## Como usar

```bash
curl -X POST http://127.0.0.1:8000/tickets -H "Content-Type: application/json" -d '{"ticket_id":"demo-1","message":"Meu acesso está bloqueado e preciso de ajuda"}'
curl -X POST http://127.0.0.1:8000/tickets/demo-1/review -H "Content-Type: application/json" -d '{"category":"access","status":"reviewed"}'
```

Importe `n8n/workflows/support-triage.json` no n8n e ajuste a URL da API conforme sua rede. Com n8n em Docker e a API no host, `host.docker.internal` pode ser usado no Windows/macOS.

## Exemplo de resposta

```json
{"id":"demo-1","category":"access","priority":"normal","confidence":0.8,"status":"pending_review","reviewer_category":null}
```

## Testes

```bash
python -m unittest discover -s tests
```

## Privacidade e limitações

O MVP usa SQLite local e não envia conteúdo a serviços externos. Em produção, inclua autenticação, retenção e controle de acesso; não armazene dados pessoais sem justificativa. As regras de classificação são demonstrativas e precisam ser avaliadas com exemplos representativos antes de uso operacional.

## Próximos passos

- Provider de LLM opcional com resposta JSON validada e avaliação de precisão.
- Fila, autenticação e trilha de auditoria de revisões.
- Métricas de confiança e revisão de falsos positivos.
