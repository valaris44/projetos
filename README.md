# Portfolio de Engenharia de Software e IA

Nove projetos independentes para demonstrar sites, gerenciamento, automação, ingestão e qualidade de dados, APIs, persistência, testes e uso responsável de IA. Cada pasta pode ser publicada como um repositório GitHub separado.

## Projetos

| Ordem | Projeto | Demonstra |
| --- | --- | --- |
| 1 | [document-reconciliation](document-reconciliation/) | CLI, parsing, validação e conciliação de arquivos |
| 2 | [opportunity-radar](opportunity-radar/) | RSS, deduplicação, SQLite, webhook e FastAPI |
| 3 | [municipal-indicators-etl](municipal-indicators-etl/) | ingestão, normalização, upsert e API REST |
| 4 | [human-in-the-loop-support](human-in-the-loop-support/) | n8n, webhook, classificação e revisão humana |
| 5 | [grounded-docs-assistant](grounded-docs-assistant/) | recuperação de documentos, citações e LLM opcional |
| 6 | [site-agendamento-oficina](site-agendamento-oficina/) | site responsivo e formulário de agendamento demonstrativo |
| 7 | [gerenciador-estoque](gerenciador-estoque/) | sistema PHP/MySQL de produtos e movimentações |
| 8 | [automacao-organizador-arquivos](automacao-organizador-arquivos/) | organização local de arquivos com prévia segura |
| 9 | [automacao-relatorio-vendas](automacao-relatorio-vendas/) | validação de CSV e geração de relatório HTML |

## Executar e testar

O site pode ser aberto diretamente pelo `index.html`. O gerenciador de estoque requer PHP com `pdo_mysql` e MySQL; consulte o README da pasta para configurar o banco. As automações Python não exigem dependências externas. Exemplo no PowerShell:

```powershell
Push-Location automacao-organizador-arquivos
python -m unittest discover -s tests
Pop-Location
```

Repita nos diretórios `automacao-relatorio-vendas`, `document-reconciliation`, `opportunity-radar`, `municipal-indicators-etl`, `human-in-the-loop-support` e `grounded-docs-assistant`, seguindo as instruções específicas de cada um. Os projetos com API usam FastAPI e iniciam com `uvicorn`, conforme seus READMEs.

## Publicar no GitHub

Cada subpasta tem um README e os arquivos necessários para seu próprio fluxo de execução. Para transformar uma pasta em repositório separado, inicialize o Git dentro dela e publique-a como repositório independente. Este diretório raiz serve como índice do portfólio.

## Ordem de evolução

Para começar rápido, experimente o site, o organizador de arquivos ou o relatório de vendas. Depois, evolua o gerenciador de estoque e os projetos de API/IA. Registre resultados medidos, não estimativas.
