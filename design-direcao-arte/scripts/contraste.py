#!/usr/bin/env python3
"""python3 contraste.py COR COR [COR COR ...]
Use pares sRGB opacos em RGB ou RRGGBB, com # opcional.
Experimente python3 contraste.py '#1A1A2E' '#E94560' 000 FFF
TSV com o contraste e os testes de 3, 4.5 e 7 (sim/nao).
Compara antes de arredondar. Mede pares, sem aprovar a arte.
W3C https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio
"""
import re
import sys
from decimal import Decimal
from numbers import Real

LIMITES = (3, 4.5, 7)

def normalizar(texto):
    if not isinstance(texto, str) or not re.fullmatch(r"#?(?:[0-9a-fA-F]{3}){1,2}", texto):
        raise ValueError(f"Cor {texto!a} fora do formato RGB ou RRGGBB com # opcional.")
    valor = texto.lstrip("#").upper()
    return "#" + (valor if len(valor) == 6 else "".join(c * 2 for c in valor))


def _luminancia(hex_rgb):
    def linear(n):
        c = n / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, bytes.fromhex(hex_rgb[1:]))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def avaliar(a, b):
    """Retorna as duas cores normalizadas e a razão sem arredondamento."""
    a, b = normalizar(a), normalizar(b)
    menor, maior = sorted((_luminancia(a), _luminancia(b)))
    return a, b, (maior + 0.05) / (menor + 0.05)


def limiares(razao):
    """Compara uma razão real de 1 a 21 com os mínimos de 3, 4,5 e 7."""
    if (isinstance(razao, bool) or not isinstance(razao, (Real, Decimal))
            or (isinstance(razao, Decimal) and not razao.is_finite())
            or not 1 <= razao <= 21):
        raise ValueError("A razão deve ser um número real finito de 1 a 21.")
    limites = map(Decimal.from_float, LIMITES) if isinstance(razao, Decimal) else LIMITES
    return ["sim" if razao >= limite else "não" for limite in limites]


def main(args):
    if len(args) == 1 and args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if not args or len(args) % 2:
        print("Informe um ou mais pares completos. Consulte --help.", file=sys.stderr)
        return 2
    linhas = ["cor_1\tcor_2\trazao\tmin_3\tmin_4.5\tmin_7"]
    try:
        for x, y in zip(args[::2], args[1::2]):
            a, b, razao = avaliar(x, y)
            campos = [a, b, str(razao), *limiares(razao)]
            linhas.append("\t".join(campos).replace("não", "nao"))
    except ValueError as erro:
        print(erro, file=sys.stderr)
        return 2
    print("\n".join(linhas))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
