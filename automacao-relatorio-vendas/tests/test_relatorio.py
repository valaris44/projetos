import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from gerar_relatorio import carregar_vendas, formatar_reais, gerar_html, resumir_vendas


class RelatorioVendasTests(unittest.TestCase):
    def test_carrega_csv_brasileiro_e_calcula_resumo(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "vendas.csv"
            arquivo.write_text("data;produto;quantidade;preco_unitario\n01/03/2026;Caneca;2;35,00\n02/03/2026;Caderno;3;18,50\n", encoding="utf-8")
            resumo = resumir_vendas(carregar_vendas(arquivo))
            self.assertEqual(resumo["total"], Decimal("125.50"))
            self.assertEqual(resumo["unidades"], 5)
            self.assertEqual(resumo["quantidade_vendas"], 2)

    def test_rejeita_linha_invalida_com_numero(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "vendas.csv"
            arquivo.write_text("data;produto;quantidade;preco_unitario\nontem;Caneca;0;abc\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "linha 2"):
                carregar_vendas(arquivo)

    def test_gera_html_com_texto_escapado_e_moeda_formatada(self):
        with tempfile.TemporaryDirectory() as temporario:
            resumo = resumir_vendas([{"data": "2026-03-01", "produto": "Caneca <azul>", "quantidade": 1, "preco_unitario": Decimal("35.00"), "total": Decimal("35.00")}])
            saida = Path(temporario) / "relatorio.html"
            gerar_html(resumo, saida)
            conteudo = saida.read_text(encoding="utf-8")
            self.assertIn("Caneca &lt;azul&gt;", conteudo)
            self.assertIn("R$ 35,00", conteudo)
            self.assertEqual(formatar_reais(Decimal("1234.56")), "R$ 1.234,56")


if __name__ == "__main__":
    unittest.main()
