import tempfile
import unittest
from pathlib import Path

from organizar_arquivos import organizar, planejar_organizacao


class OrganizadorTests(unittest.TestCase):
    def test_previa_nao_move_arquivos(self):
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            arquivo = pasta / "foto.png"
            arquivo.write_bytes(b"imagem de teste")
            plano = organizar(pasta)
            self.assertEqual(len(plano), 1)
            self.assertTrue(arquivo.exists())
            self.assertFalse((pasta / "Imagens").exists())

    def test_move_classifica_e_preserva_arquivo_existente(self):
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            (pasta / "notas.txt").write_text("novo", encoding="utf-8")
            destino = pasta / "Documentos"
            destino.mkdir()
            (destino / "notas.txt").write_text("antigo", encoding="utf-8")
            organizar(pasta, aplicar=True)
            self.assertFalse((pasta / "notas.txt").exists())
            self.assertEqual((destino / "notas.txt").read_text(encoding="utf-8"), "antigo")
            self.assertEqual((destino / "notas_2.txt").read_text(encoding="utf-8"), "novo")

    def test_recusa_caminho_invalido(self):
        with self.assertRaises(ValueError):
            planejar_organizacao(Path("pasta-que-nao-existe-9c4a"))


if __name__ == "__main__":
    unittest.main()
