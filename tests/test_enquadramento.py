"""Execute python3 -B -m unittest -v neste diretório."""
import random
import subprocess
import sys
from pathlib import Path
import unittest

from runpy import run_path

SCRIPT = Path(__file__).absolute().parents[1] / "design-direcao-arte" / "scripts" / "enquadramento.py"
_modulo = run_path(str(SCRIPT))
calcular = _modulo["calcular"]


class Geometria(unittest.TestCase):
    def test_contain_desloca_sem_cortar(self):
        r = calcular((900, 1200), (400, 400), "contain", (20, 50),
                     [(0, 0, 60, 90)], [(-20, 0, 40, 120)])
        self.assertAlmostEqual(r["escala"], 1/3)
        self.assertEqual(r["imagem"]["na_janela"], [20, 0, 300, 400])
        self.assertEqual(r["essenciais"][0]["projetado"], [20, 0, 20, 30])
        self.assertEqual(r["trecho_arquivo"], [0, 0, 900, 1200])
        self.assertTrue(r["imagem"]["inteiro_livre"])

    def test_cover_distingue_corte_de_oclusao(self):
        r = calcular((960, 640), (240, 320), "cover", essenciais=[(120, 80, 240, 160)],
                     oclusoes=[(0, 40, 30, 80)])
        self.assertEqual(r["escala"], 0.5)
        self.assertEqual(r["corte_arquivo_etdb"], [240, 0, 240, 0])
        self.assertEqual(r["trecho_arquivo"], [240, 0, 480, 640])
        item = r["essenciais"][0]
        self.assertEqual(item["projetado"], [-60, 40, 120, 80])
        self.assertEqual(item["na_janela"], [0, 40, 60, 80])
        self.assertEqual([item[k] for k in ("corte_pct", "oclusao_pct", "livre_pct")],
                         [50, 25, 25])

    def test_alinhamento_vertical_e_limite_exato(self):
        r = calcular((500, 1000), (500, 500), "cover", (25, 80),
                     [(0, 0, 20, 400), (25, 450, 50, 50)])
        self.assertEqual(r["corte_arquivo_etdb"], [0, 400, 0, 100])
        fora, dentro = r["essenciais"]
        self.assertIsNone(fora["na_janela"])
        self.assertEqual(fora["corte_pct"], 100)
        self.assertTrue(dentro["inteiro_livre"])
        self.assertEqual(dentro["teste_1px_pct"], [100, 100])

    def test_sobreposicoes_repetidas(self):
        a, b, c = (10, 10, 40, 80), (30, 10, 40, 80), (10, 10, 80, 40)
        r = calcular((100, 100), (100, 100), "contain", essenciais=[(10, 10, 80, 80)],
                     oclusoes=[a, b, c, c])
        self.assertEqual(r["essenciais"][0]["oclusao_pct"], 87.5)

    def test_tangencia_e_incerteza(self):
        e = calcular((80, 80), (80, 80), "cover", essenciais=[(10, 10, 20, 10)],
                     oclusoes=[(30, 5, 10, 40)])["essenciais"][0]
        self.assertTrue(e["inteiro_livre"])
        self.assertEqual(e["teste_1px_pct"], [95, 100])

    def test_mesma_proporcao_e_subpixel(self):
        for modo in ("cover", "contain"):
            r = calcular((3, 3), (1, 1), modo, (0, 100), oclusoes=[(0, 0, .2, 1)])
            self.assertEqual(r["corte_arquivo_etdb"], [0]*4)
            self.assertEqual(r["imagem"]["livre_pct"], 80)
            self.assertEqual(r["imagem"]["teste_1px_pct"], [0, 100])

    def test_validacao(self):
        for args in [((0, 1), (1, 2), "cover"), ((1, 1), (1, 1), "preencher"),
                     ((4, 4), (1, float("nan")), "contain")]:
            with self.assertRaises(ValueError):
                calcular(*args)
        for kwargs in [dict(alinhar=(0, 101)), dict(essenciais=[(5, 0, 6, 1)]),
                       dict(oclusoes=[(1, 1, 1, -1)]), dict(essenciais=[(1, 1, 1)])]:
            with self.assertRaises(ValueError):
                calcular((10, 10), (3, 2), "cover", **kwargs)

    def test_janela_recalcula_escala_e_posicao(self):
        def faixa(w, h):
            return calcular((2000, 500), (w, h), "cover", (100, 50),
                            [(10, 100, 120, 100)])["essenciais"][0]
        a = faixa(400, 100)
        self.assertEqual(a["teste_1px_inteiro_livre"], [True, True])
        self.assertAlmostEqual(faixa(400, 101)["corte_pct"], 8.16831683168)
        t = a["janela_1px"]
        self.assertEqual(t["pior_janela"], [399, 101])
        self.assertAlmostEqual(t["min_livre_pct"], 87.70627062706)
        self.assertFalse(t["inteiro_livre_em_todas"])

    def test_janela_contain_e_mascara_fixa(self):
        r = calcular((100, 100), (100, 100), "contain", (100, 50),
                     [(30, 20, 10, 10)], [(40, 0, 10, 80)])["essenciais"][0]
        self.assertTrue(r["inteiro_livre"])
        self.assertEqual(r["janela_1px"]["pior_janela"], [101, 99])
        self.assertAlmostEqual(r["janela_1px"]["min_livre_pct"], 100*83/99)

    def test_avisos_e_coordenadas(self):
        r = calcular((1080, 1920), (360, 640), "cover")
        self.assertIn("não avaliados", r["avisos"][0])
        r = calcular((1080, 1920), (360, 640), "cover",
                     essenciais=[(780, 1560, 210, 150), (0, 0, 1, 1)],
                     oclusoes=[(300, 504, 48, 72), (900, 1512, 144, 216), (-2, 0, 4, 3)])
        self.assertEqual(len(r["avisos"]), 1)
        self.assertIn("Oclusão 2", r["avisos"][0])
        self.assertEqual([e["indice"] for e in r["essenciais"]], [1, 2])
        a, b = r["essenciais"]
        self.assertEqual(a["na_janela"], [260, 520, 70, 50])
        self.assertAlmostEqual(a["oclusao_pct"], 300/7)
        self.assertEqual(b["oclusao_pct"], 100)
        self.assertEqual(b["na_janela"], b["projetado"])

    def test_decisao_exata_mesmo_com_percentual_arredondado(self):
        def medir(x, y):
            return calcular((320, 240), (320, 240), "contain", (50, 50),
                            [(40, 40, 240, 120)], [(x, y, 20, 20)])["essenciais"][0]
        a = medir("279.999999", "159.999999")
        self.assertEqual(a["livre_pct"], 100)
        self.assertFalse(a["inteiro_livre"])
        self.assertFalse(a["janela_1px"]["inteiro_livre_em_todas"])
        b = medir("280.999999", "160.999999")
        self.assertEqual(b["teste_1px_pct"], [100, 100])
        self.assertEqual(b["teste_1px_inteiro_livre"], [False, True])

    def test_alinhamento_duplicado_cli(self):
        cmd = [sys.executable, "-I", "-B", "-S", "-X", "utf8", str(SCRIPT)]
        p = subprocess.run(cmd + "1800x900 360x360 cover --alinhar 0 50 --alinhar 100 50".split(),
                           capture_output=True, encoding="utf-8")
        self.assertEqual((p.returncode, p.stdout), (2, ""))
        self.assertIn("uma única vez", p.stderr)

    def test_uniao_contra_contagem_independente(self):
        gerador = random.Random(72)
        for _ in range(100):
            mascaras = [(gerador.randrange(-3, 10), gerador.randrange(-3, 10),
                         gerador.randint(1, 10), gerador.randint(1, 10)) for _ in range(6)]
            r = calcular((10, 10), (10, 10), "contain", oclusoes=mascaras)["imagem"]
            cobertos = sum(any(x <= i < x+w and y <= j < y+h for x, y, w, h in mascaras)
                           for i in range(10) for j in range(10))
            self.assertEqual(r["oclusao_pct"], cobertos)
            baixo, alto = r["teste_1px_pct"]
            self.assertLessEqual(baixo, r["livre_pct"])
            self.assertGreaterEqual(alto, r["livre_pct"])




def load_tests(loader, suite, pattern):
    if pattern is not None:
        pasta = Path(__file__).absolute().parent
        nomes = {p.name for p in pasta.glob("test*.py") if p.is_file()}
        if nomes != {"test_contraste.py", "test_enquadramento.py"}:
            raise ValueError("A pasta deve conter os dois arquivos de teste esperados.")
    return suite


if __name__ == "__main__":
    unittest.main()
