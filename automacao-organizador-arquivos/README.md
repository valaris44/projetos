# Organizador de Arquivos

Script Python para separar arquivos de uma pasta em subpastas por tipo. Ele mostra uma prévia por padrão e só move arquivos quando `--aplicar` é informado.

## Categorias

Imagens, documentos, planilhas, compactados, áudio e vídeo, e outros tipos.

## Como usar

Python 3.10 ou superior, sem dependências externas.

```bash
python organizar_arquivos.py "C:/Users/seu-nome/Downloads"
python organizar_arquivos.py "C:/Users/seu-nome/Downloads" --aplicar
```

A primeira chamada lista os destinos sem alterar nada. A segunda executa as movimentações. Se já existir um arquivo com o mesmo nome no destino, o script escolhe outro nome (`arquivo_2.ext`) sem sobrescrever o original. Arquivos ocultos e links simbólicos são ignorados; apenas os arquivos diretamente na pasta indicada são considerados.

## Testes

```bash
python -m unittest discover -s tests
```

## Segurança e limites

Confira a prévia antes de executar em uma pasta importante. O programa não apaga arquivos e não percorre subpastas. Mantenha cópias de segurança para arquivos relevantes.

## Próximos passos

Adicionar opção para incluir subpastas, regras definidas em configuração e relatório de movimentações em CSV.
