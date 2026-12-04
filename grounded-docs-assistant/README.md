# Grounded Docs Assistant

Assistente de perguntas e respostas sobre arquivos Markdown e texto, com recuperação local de trechos e citações. Sem chave de API, responde de forma extrativa; com `OPENAI_API_KEY`, pode sintetizar os trechos usando um modelo compatível com a API de chat da OpenAI.

## Problema e solução

Perguntas sobre documentação interna exigem respostas rastreáveis. O sistema divide documentos em trechos, calcula uma busca lexical BM25 simples e sempre retorna as fontes recuperadas. Sem evidência correspondente, informa que não encontrou conteúdo.

## Arquitetura

`Markdown/TXT -> chunks -> SQLite -> recuperação lexical -> resposta extrativa ou LLM opcional -> citações`

## Requisitos e instalação

Python 3.10 ou superior.

```bash
python -m venv .venv
python -m pip install -e .
```

## Como rodar

Adicione documentos próprios em `documents/` e então:

```bash
grounded-assistant ingest --documents documents --database data/knowledge.sqlite3
grounded-assistant ask "Como redefino minha senha?" --database data/knowledge.sqlite3
uvicorn grounded_assistant.api:app --app-dir src --reload
```

Para geração opcional, configure `OPENAI_API_KEY` diretamente no ambiente e, opcionalmente, `OPENAI_MODEL`. A busca extrativa continua disponível sem essa variável.

## Exemplo de saída

```text
Para redefinir a senha, abra as configurações da conta e escolha redefinir senha.
Source: account-guide.md#0
```

A API recebe `POST /ask` com `{"question":"Como redefino minha senha?"}` e retorna resposta e lista de fontes.

## Avaliação e testes

```bash
python -m unittest discover -s tests
```

O conjunto inicial testa chunking, ingestão idempotente, recuperação com fonte e pergunta sem evidência. Para evoluir a avaliação, mantenha perguntas anotadas e meça recall@k e qualidade das citações.

## Privacidade e limitações

A indexação e recuperação são locais. Com `OPENAI_API_KEY`, os trechos recuperados são enviados ao serviço externo, portanto não use documentos sensíveis sem autorização. A busca lexical não entende sinônimos nem semântica; respostas do LLM dependem do modelo e não substituem validação.

## Próximos passos

- Embeddings locais e banco vetorial para recuperação semântica.
- Avaliação de retrieval com dataset de perguntas anotadas.
- Atualização e remoção explícita de documentos indexados.
