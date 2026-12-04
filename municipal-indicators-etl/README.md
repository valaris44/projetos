# Municipal Indicators ETL

Pipeline para coletar indicadores municipais em JSON, validar os registros, armazená-los em SQLite e consultá-los por uma API REST.

## Problema e escopo

Dados públicos frequentemente exigem tratamento antes de poderem ser comparados. O MVP aceita uma fonte configurável que retorna o esquema abaixo. O adaptador para cada fonte pública deve mapear sua resposta original para esse formato e registrar a procedência.

```json
[{"municipality_id":"3106200","municipality":"Belo Horizonte","indicator":"population","period":"2022","value":2315560}]
```

## Arquitetura

`API JSON -> validação/normalização -> upsert SQLite -> consulta FastAPI`

Chave de idempotência: município + indicador + período.

## Requisitos e instalação

Python 3.10 ou superior.

```bash
python -m venv .venv
python -m pip install -e .
```

## Como rodar

Configure uma URL que retorne o formato JSON documentado e execute:

```bash
municipal-indicators --source-url https://example.org/indicators.json --database data/indicators.sqlite3
uvicorn indicators.api:app --app-dir src --reload
```

Consulte `GET /indicators` ou filtre com `GET /indicators?municipality_id=3106200`.

## Exemplo de resposta

```json
[{"municipality_id":"3106200","municipality":"Belo Horizonte","indicator":"population","period":"2022","value":2315560.0,"updated_at":"2026-12-04 12:00:00"}]
```

## Testes

```bash
python -m unittest discover -s tests
```

Os testes cobrem validação, valores não numéricos e repetição idempotente do mesmo registro.

## Confiabilidade e limitações

A coleta tem timeout e falha explicitamente para HTTP não bem-sucedido ou payload inválido. O formato atual exige que o adaptador da fonte normalize seus dados; não assume que qualquer API pública usa esse esquema. Registre nome da fonte, licença, data de coleta e transformações ao adicionar um adaptador real.

## Próximos passos

- Adaptador para uma API pública escolhida e documentada.
- Histórico de versões e relatório de qualidade dos dados.
- Agendamento de coleta e retry com backoff.
