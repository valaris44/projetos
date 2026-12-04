# Relatório Automático de Vendas

Automação Python que lê um CSV de vendas, valida os dados e gera um relatório HTML com faturamento, unidades, lançamentos, totais por produto e valores por dia.

## Formato do arquivo

O CSV precisa das colunas `data`, `produto`, `quantidade` e `preco_unitario`. Aceita `;` ou `,` como separador, datas `DD/MM/AAAA` ou `AAAA-MM-DD` e valores no formato brasileiro.

## Como executar

Python 3.10 ou superior, sem dependências externas.

```bash
python gerar_relatorio.py amostras/vendas.csv --saida relatorios/vendas.html
```

Abra o HTML gerado no navegador. A demonstração usa valores fictícios. Se uma linha tiver dado inválido, o programa informa o número da linha e não produz um relatório parcial.

## Testes

```bash
python -m unittest discover -s tests
```

## Estrutura

- `gerar_relatorio.py`: leitura, validação, agregação e geração HTML.
- `amostras/vendas.csv`: conjunto pequeno de demonstração.
- `tests/`: testes de parsing, cálculos, erros e escaping HTML.

## Próximos passos

Adicionar comparação entre períodos, filtros de data, exportação CSV e execução agendada. O relatório atual não envia e-mails nem conecta a um sistema de vendas.
