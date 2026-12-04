from __future__ import annotations

import argparse
import logging
import shutil
from pathlib import Path


EXTENSOES = {
    "Imagens": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"},
    "Documentos": {".pdf", ".doc", ".docx", ".txt", ".odt"},
    "Planilhas": {".csv", ".xls", ".xlsx", ".ods"},
    "Compactados": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Audio e video": {".mp3", ".wav", ".mp4", ".mov", ".mkv"},
}


def categoria_do(arquivo: Path) -> str:
    extensao = arquivo.suffix.casefold()
    return next((categoria for categoria, extensoes in EXTENSOES.items() if extensao in extensoes), "Outros")


def planejar_organizacao(pasta: Path) -> list[tuple[Path, Path]]:
    raiz = pasta.expanduser().resolve()
    if not raiz.exists() or not raiz.is_dir():
        raise ValueError(f"A pasta informada não existe ou não é uma pasta: {pasta}")

    plano = []
    destinos_reservados: set[Path] = set()
    for arquivo in sorted(raiz.iterdir(), key=lambda item: item.name.casefold()):
        if arquivo.is_symlink() or not arquivo.is_file() or arquivo.name.startswith("."):
            continue
        diretorio_destino = raiz / categoria_do(arquivo)
        destino = diretorio_destino / arquivo.name
        indice = 2
        while destino.exists() or destino in destinos_reservados:
            destino = diretorio_destino / f"{arquivo.stem}_{indice}{arquivo.suffix}"
            indice += 1
        destinos_reservados.add(destino)
        plano.append((arquivo, destino))
    return plano


def organizar(pasta: Path, aplicar: bool = False) -> list[tuple[Path, Path]]:
    plano = planejar_organizacao(pasta)
    for origem, destino in plano:
        if aplicar:
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(origem), str(destino))
            logging.info("Movido: %s -> %s", origem.name, destino.relative_to(pasta.resolve()))
        else:
            logging.info("Prévia: %s -> %s", origem.name, destino.relative_to(pasta.resolve()))
    return plano


def main() -> None:
    parser = argparse.ArgumentParser(description="Organiza arquivos por tipo. Por padrão, apenas mostra uma prévia.")
    parser.add_argument("pasta", type=Path, help="Pasta cujos arquivos serão organizados")
    parser.add_argument("--aplicar", action="store_true", help="Executa as movimentações; sem esta opção nada é movido")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        plano = organizar(args.pasta, args.aplicar)
    except (OSError, ValueError) as erro:
        parser.error(str(erro))
    acao = "Movidos" if args.aplicar else "Arquivos na prévia"
    print(f"{acao}: {len(plano)}. {'Concluído.' if args.aplicar else 'Use --aplicar para executar.'}")


if __name__ == "__main__":
    main()
