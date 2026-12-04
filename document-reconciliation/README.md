# Document Reconciliation

CLI em Python para conferir lançamentos de um CSV com documentos textuais ou PDFs que contenham os campos `Reference`, `Date` e `Amount`.

## Problema e solução

A conferência manual de lançamentos contra comprovantes é repetitiva e sujeita a erros. Esta ferramenta aplica correspondência exata por referência, data e valor, e exporta um relatório auditável. Ela sinaliza divergências; não toma decisões contábeis.

## Arquitetura

`CSV + documentos -> leitura e validação -> correspondência por referência -> relatório CSV`

A regra de negócio está em `src/reconciliation/core.py`; a interface de linha de comando está em `src/reconciliation/cli.py`.

## Requisitos e instalação

Python 3.10 ou superior. A leitura de PDF requer `pdfplumber`.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[test]"
```

## Como usar

```bash
reconcile-documents --transactions samples/transactions.csv --documents samples/documents --output reports/reconciliation.csv
```

O CSV de entrada precisa das colunas `reference,date,amount`. Valores aceitam ponto decimal ou formato brasileiro (`1.234,56`). Documentos precisam conter uma linha para cada campo, por exemplo:

```text
Reference: NF-100
Date: 2026-02-10
Amount: R$ 1.234,56
```

## Exemplo de saída

```text
Processed 3 transactions: {'matched': 1, 'missing_document': 2}
Report written to reports/reconciliation.csv
```

Cada linha do relatório contém referência, data, valor, estado e quantidade de documentos encontrados. Estados possíveis: `matched`, `mismatch`, `missing_document` e `duplicate_documents`.

## Testes

```bash
python -m unittest discover -s tests
```

## Limitações e privacidade

A extração de PDF usa texto embutido; PDF escaneado exige OCR e é ignorado até que o OCR seja implementado. O formato dos campos é intencionalmente explícito. Use dados fictícios nos exemplos e evite compartilhar comprovantes com dados pessoais.

## Próximos passos

- Suporte opcional a OCR e revisão manual de campos extraídos.
- Importação de planilhas XLSX.
- Tolerância configurável e relatório XLSX.
