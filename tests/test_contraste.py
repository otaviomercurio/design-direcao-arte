"""Execute com python3 -B test_contraste.py -v."""
import os
import subprocess
import sys
import unittest
from decimal import Decimal as D, FloatOperation, localcontext
from fractions import Fraction
from pathlib import Path

from runpy import run_path

SCRIPT = Path(__file__).absolute().parents[1] / "design-direcao-arte" / "scripts" / "contraste.py"
_modulo = run_path(str(SCRIPT))
avaliar = _modulo["avaliar"]
limiares = _modulo["limiares"]
normalizar = _modulo["normalizar"]


def executar(*args, codificacao="utf-8"):
    return subprocess.run(
        [sys.executable, "-B", "-S", "-X", "utf8", str(SCRIPT), *args],
        env=dict(os.environ, PYTHONIOENCODING=codificacao),
        capture_output=True, encoding="ascii",
    )


class TesteContraste(unittest.TestCase):
    def test_extremos_e_simetria(self):
        self.assertEqual(avaliar("000", "#FFF"), ("#000000", "#FFFFFF", 21.0))
        self.assertEqual(avaliar("#abc", "AaBbCc")[2], 1.0)
        for a, b, esperado in [
            ("1A1A2E", "#e94560", 4.455155063739212),
            ("FF0", "00F", 8.001636661211129),
            ("F00", "0F0", 2.913937547600914),
            ("0A0A0A", "0B0B0B", 1.005869036386094),
        ]:
            self.assertAlmostEqual(avaliar(a, b)[2], esperado, places=12)
            self.assertEqual(avaliar(a, b)[2], avaliar(b, a)[2])

    def test_cores(self):
        self.assertEqual(normalizar("#aB3"), "#AABB33")
        for cor in (None, 123, b"fff", "", "#", "ff", "#1234", "#123456FF",
                    "##ABC", "fff ", " 123456", "0x123456", "GGG", "１２３", "abc\n", "f_f"):
            with self.subTest(cor=cor), self.assertRaises(ValueError):
                avaliar("123", cor)

    def test_razoes_impossiveis(self):
        for x in (None, "7", True, False, 1j, 0.99, 21.01, 22, float("inf"),
                  float("-inf"), float("nan"), D("sNaN"), D("NaN"), D("Infinity")):
            with self.subTest(x=x), self.assertRaises(ValueError):
                limiares(x)

    def test_limites_inclusivos_sem_conversao(self):
        with localcontext() as ctx:
            ctx.traps[FloatOperation] = True
            self.assertEqual(limiares(D("4.499999999999999999")), ["sim", "não", "não"])
        for x, n in [(1, 0), (3, 1), (Fraction(9, 2), 2), (4.5, 2), (7, 3), (21, 3)]:
            self.assertEqual(limiares(x), ["sim"] * n + ["não"] * (3 - n))

    def test_lote_vizinho_aos_limites(self):
        # Referências calculadas com Decimal de 50 dígitos.
        casos = [
            ("989A30", "FFF", 2.999999767991421, 3, 0),
            ("CA8722", "FFF", 3.000000370733141, 3, 1),
            ("5965FA", "FFF", 4.499999604150141, 4.5, 1),
            ("5F8101", "FEFEFE", 4.500000163591724, 4.5, 2),
            ("4A27F9", "FDFDFD", 6.999999675982053, 7, 2),
            ("33642C", "FFF", 7.000000294670113, 7, 3),
        ]
        r = executar(*(cor for caso in casos for cor in caso[:2]))
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        cabecalho, *linhas = r.stdout.splitlines()
        self.assertEqual(cabecalho, "cor_1\tcor_2\trazao\tmin_3\tmin_4.5\tmin_7")
        self.assertEqual(len(linhas), len(casos))
        for linha, (a, b, esperado, limite, n) in zip(linhas, casos):
            x, y, razao, *respostas = linha.split("\t")
            self.assertEqual((x, y), (normalizar(a), normalizar(b)))
            self.assertAlmostEqual(float(razao), esperado, places=12)
            self.assertEqual(round(float(razao), 6), limite)
            self.assertEqual(respostas, ["sim"] * n + ["nao"] * (3 - n))

    def test_ascii_e_utf8(self):
        for args in [("--help",), ("#1A1A2E", "#E94560"), ("000", "FFF", "777", "FFF")]:
            r = executar(*args, codificacao="ascii")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            self.assertEqual(r.stdout, executar(*args).stdout)
            if len(args) == 1:
                self.assertIn("sRGB", r.stdout)
            else:
                linhas = r.stdout.splitlines()
                self.assertEqual(len(linhas), 1 + len(args) // 2)
                self.assertTrue(all(len(l.split("\t")) == 6 for l in linhas))
                self.assertTrue(linhas[-1].endswith("\tsim\tnao\tnao"))

    def test_erros_sem_saida_parcial(self):
        for args in [(), ("fff",), ("fff", "000", "abc"),
                     ("fff", "000", "#0008", "fff"), ("abc", "áéí")]:
            with self.subTest(args=args):
                r = executar(*args, codificacao="ascii")
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertTrue(r.stderr.strip())




def load_tests(loader, suite, pattern):
    if pattern is not None:
        pasta = Path(__file__).absolute().parent
        nomes = {p.name for p in pasta.glob("test*.py") if p.is_file()}
        if nomes != {"test_contraste.py", "test_enquadramento.py"}:
            raise ValueError("A pasta deve conter os dois arquivos de teste esperados.")
    return suite


if __name__ == "__main__":
    unittest.main()
