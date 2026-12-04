from __future__ import annotations

import argparse
import csv
import html
import logging
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path


CAMPOS_OBRIGATORIOS = {"data", "produto", "quantidade", "preco_unitario"}


def converter_data(valor: str) -> str:
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(valor.strip(), formato).date().isoformat()
        except ValueError:
            continue
    raise ValueError("data inválida; use AAAA-MM-DD ou DD/MM/AAAA")


def converter_valor(valor: str) -> Decimal:
    texto = valor.strip().replace("R$", "").replace(" ", "")
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        numero = Decimal(texto)
    except InvalidOperation as erro:
        raise ValueError("preço unitário inválido") from erro
    if not numero.is_finite() or numero < 0:
        raise ValueError("preço unitário deve ser um valor não negativo")
    return numero.quantize(Decimal("0.01"))


def carregar_vendas(caminho: Path) -> list[dict[str, object]]:
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(4096)
        arquivo.seek(0)
        try:
            delimitador = csv.Sniffer().sniff(amostra, delimiters=";,\t").delimiter
        except csv.Error:
            delimitador = ";"
        leitor = csv.DictReader(arquivo, delimiter=delimitador)
        campos = {campo.strip().lower() for campo in (leitor.fieldnames or [])}
        if not CAMPOS_OBRIGATORIOS.issubset(campos):
            raise ValueError("CSV deve conter data, produto, quantidade e preco_unitario")
        vendas = []
        for numero_linha, linha in enumerate(leitor, start=2):
            normalizada = {chave.strip().lower(): (valor or "").strip() for chave, valor in linha.items() if chave}
            try:
                produto = normalizada["produto"]
                quantidade = int(normalizada["quantidade"])
                preco = converter_valor(normalizada["preco_unitario"])
                data = converter_data(normalizada["data"])
                if not produto or quantidade < 1:
                    raise ValueError("produto obrigatório e quantidade maior que zero")
                vendas.append({"data": data, "produto": produto, "quantidade": quantidade, "preco_unitario": preco, "total": (preco * quantidade).quantize(Decimal("0.01"))})
            except (KeyError, ValueError) as erro:
                raise ValueError(f"linha {numero_linha}: {erro}") from erro
    return vendas


def resumir_vendas(vendas: list[dict[str, object]]) -> dict[str, object]:
    por_produto: dict[str, dict[str, object]] = defaultdict(lambda: {"quantidade": 0, "total": Decimal("0.00")})
    por_data: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    total = Decimal("0.00")
    unidades = 0
    for venda in vendas:
        produto = str(venda["produto"])
        quantidade = int(venda["quantidade"])
        valor = Decimal(venda["total"])
        por_produto[produto]["quantidade"] = int(por_produto[produto]["quantidade"]) + quantidade
        por_produto[produto]["total"] = Decimal(por_produto[produto]["total"]) + valor
        por_data[str(venda["data"])] += valor
        total += valor
        unidades += quantidade
    produtos = [{"nome": nome, **dados} for nome, dados in sorted(por_produto.items(), key=lambda item: Decimal(item[1]["total"]), reverse=True)]
    return {"total": total, "unidades": unidades, "quantidade_vendas": len(vendas), "produtos": produtos, "por_data": dict(sorted(por_data.items()))}


def formatar_reais(valor: Decimal) -> str:
    formatado = f"{valor:,.2f}"
    return "R$ " + formatado.replace(",", "#").replace(".", ",").replace("#", ".")


def gerar_html(resumo: dict[str, object], caminho_saida: Path) -> None:
    produtos = resumo["produtos"]
    datas = resumo["por_data"]
    maior_dia = max(datas.values(), default=Decimal("0"))
    linhas_produtos = "\n".join(
        f"<tr><td>{html.escape(str(item['nome']))}</td><td>{int(item['quantidade'])}</td><td>{formatar_reais(Decimal(item['total']))}</td></tr>"
        for item in produtos
    ) or '<tr><td colspan="3">Nenhuma venda encontrada.</td></tr>'
    barras = "\n".join(
        f"<div class=\"linha-dia\"><span>{html.escape(data)}</span><div class=\"trilho\"><i style=\"width:{(valor / maior_dia * 100) if maior_dia else 0:.1f}%\"></i></div><b>{formatar_reais(valor)}</b></div>"
        for data, valor in datas.items()
    ) or '<p class="vazio">Sem vendas para exibir.</p>'
    documento = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Relatório de vendas</title>
<style>
:root{{font-family:Arial,sans-serif;color:#24342d;background:#f3f5f0}}*{{box-sizing:border-box}}body{{margin:0}}header{{padding:36px max(22px,calc((100vw - 1060px)/2));color:#fff;background:#294c3a}}header p{{margin:0 0 8px;color:#c8dfca;font-size:11px;letter-spacing:1.5px}}h1{{margin:0;font-size:32px}}main{{max-width:1060px;margin:32px auto;padding:0 22px}}.indicadores{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.indicadores article,section{{padding:20px;background:#fff;border:1px solid #e1e7df}}.indicadores span{{display:block;color:#718077;font-size:10px;font-weight:bold;letter-spacing:1px}}.indicadores strong{{display:block;margin-top:12px;font-size:25px}}.conteudo{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}}h2{{margin:0 0 18px;font-size:18px}}table{{width:100%;border-collapse:collapse;text-align:left}}th,td{{padding:10px 6px;border-bottom:1px solid #e6ebe4;font-size:12px}}th{{color:#718077;font-size:10px}}.linha-dia{{display:grid;grid-template-columns:90px 1fr auto;gap:10px;align-items:center;margin:14px 0;font-size:11px}}.trilho{{height:8px;background:#edf1ec}}.trilho i{{display:block;height:8px;background:#81a45e}}.vazio{{color:#718077;font-size:13px}}footer{{max-width:1060px;margin:25px auto;padding:0 22px 24px;color:#718077;font-size:11px}}@media(max-width:680px){{.indicadores{{grid-template-columns:1fr}}.indicadores article{{padding:15px}}.conteudo{{grid-template-columns:1fr}}.linha-dia{{grid-template-columns:74px 1fr auto;gap:6px;font-size:10px}}h1{{font-size:27px}}}}
</style></head><body><header><p>RESUMO AUTOMÁTICO</p><h1>Relatório de vendas</h1></header><main>
<div class="indicadores"><article><span>FATURAMENTO</span><strong>{formatar_reais(Decimal(resumo['total']))}</strong></article><article><span>ITENS VENDIDOS</span><strong>{int(resumo['unidades'])}</strong></article><article><span>LANÇAMENTOS</span><strong>{int(resumo['quantidade_vendas'])}</strong></article></div>
<div class="conteudo"><section><h2>Vendas por produto</h2><table><thead><tr><th>Produto</th><th>Unidades</th><th>Total</th></tr></thead><tbody>{linhas_produtos}</tbody></table></section><section><h2>Faturamento por dia</h2>{barras}</section></div></main><footer>Gerado automaticamente a partir do arquivo CSV fornecido.</footer></body></html>"""
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    caminho_saida.write_text(documento, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera um resumo HTML a partir de um CSV de vendas.")
    parser.add_argument("arquivo_csv", type=Path)
    parser.add_argument("--saida", type=Path, default=Path("relatorios/relatorio-vendas.html"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        vendas = carregar_vendas(args.arquivo_csv)
        resumo = resumir_vendas(vendas)
        gerar_html(resumo, args.saida)
    except (OSError, ValueError) as erro:
        parser.error(str(erro))
    print(f"Relatório criado: {args.saida}")
    print(f"Faturamento: {formatar_reais(Decimal(resumo['total']))} | Itens: {resumo['unidades']} | Lançamentos: {resumo['quantidade_vendas']}")


if __name__ == "__main__":
    main()
