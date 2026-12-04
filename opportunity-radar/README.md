# Opportunity Radar

Agregador de oportunidades de estágio, bolsas e editais a partir de feeds RSS, com deduplicação em SQLite, filtro por palavras-chave e alertas opcionais via webhook.

## Problema e solução

Oportunidades ficam espalhadas por fontes diferentes e podem expirar rapidamente. O radar consulta um feed RSS permitido pela fonte, normaliza seus itens, guarda cada URL uma única vez e permite pesquisar o conteúdo coletado.

## Arquitetura

`feed RSS -> parser XML -> SQLite (URL única) -> CLI / API FastAPI -> webhook opcional`

## Requisitos e instalação

Python 3.10 ou superior.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e .
```

## Como usar

```bash
opportunity-radar --database data/radar.sqlite3 sync --feed https://example.org/feed.xml
opportunity-radar --database data/radar.sqlite3 list --keyword python estágio
uvicorn radar.api:app --app-dir src --reload
```

Opcionalmente, defina `RADAR_WEBHOOK_URL` para notificar um endpoint HTTP após a sincronização. O projeto não envia e-mails nem coleta dados por scraping.

## Exemplo de saída

```text
Fetched 12 items; inserted 8 new opportunities.
2026-12-01 | Estágio em automação Python | https://example.org/opportunity/42
```

A API oferece `GET /opportunities?keyword=python`. A resposta contém título, URL, data publicada e resumo.

## Testes

```bash
python -m unittest discover -s tests
```

## Confiabilidade e limitações

URLs são chaves únicas, então sincronizar novamente não duplica oportunidades. Falhas de webhook são registradas como aviso. O MVP aceita RSS 2.0; feeds Atom e paginação de fontes não estão incluídos. Configure apenas fontes cujos termos permitam o consumo automatizado.

## Próximos passos

- Suporte a Atom e múltiplos feeds definidos em configuração.
- Preferências de usuário e alertas por e-mail.
- Métricas de sincronização e execução agendada.
