"""Estima cortes e oclusões retangulares. Verifique a arte e a leitura no destino.
O código 0 só confirma o cálculo. Python 3.9+, sem leitura de imagens."""
import argparse
import json
from fractions import Fraction as F


def _valores(dados, n, campo):
    try:
        if isinstance(dados, (str, bytes)):
            raise ValueError
        seq = tuple(F(str(v)) for v in dados)
        if len(seq) == n:
            return seq
    except (ValueError, ZeroDivisionError, TypeError):
        pass
    raise ValueError(f"{campo} requer {n} números finitos")


def _caixa(dados, campo):
    x, y, w, h = _valores(dados, 4, campo)
    if min(w, h) <= 0:
        raise ValueError(f"{campo} requer largura e altura positivas")
    return x, y, x + w, y + h  # só internamente usamos os dois cantos


def _inter(a, b):
    x, y = max(a[0], b[0]), max(a[1], b[1])
    u, v = min(a[2], b[2]), min(a[3], b[3])
    return (x, y, u, v) if x < u and y < v else None


def _expandir(r, d):
    x, y, u, v = r
    return x - d, y - d, u + d, v + d


def _area(r):
    return (r[2] - r[0]) * (r[3] - r[1]) if r else F(0)


def _livre(r, tela, mascaras, margem):
    # Teste favorável com margem +1 e desfavorável com -1. Geometria real com 0.
    parte = _inter(r, _expandir(tela, margem))
    if not parte:
        return F(0)
    blocos = [b for m in mascaras if (b := _inter(parte, _expandir(m, -margem)))]
    # Em cada faixa vertical, unir os intervalos de y sem duplicar sobreposições.
    xs = sorted({v for x, _, u, _ in blocos for v in (x, u)})
    livre = _area(parte)
    for a, b in zip(xs, xs[1:]):
        fim = parte[1]
        for y, v in sorted((y, v) for x, y, u, v in blocos if x < b and u > a):
            livre -= (b - a) * max(0, v - max(y, fim))
            fim = max(fim, v)
    return livre


def _xywh(r):
    if r:
        x, y, u, v = r
        return [float(t) for t in (x, y, u - x, v - y)]
    return None


def calcular(arquivo, janela, modo, alinhar=(50, 50), essenciais=(), oclusoes=()):
    """Tamanhos (L,A). Essenciais no arquivo, oclusões na janela. Caixas (x,y,L,A)."""
    w, h = _valores(arquivo, 2, "arquivo")
    W, H = _valores(janela, 2, "janela")
    px, py = _valores(alinhar, 2, "alinhamento")
    if min(w, h, W, H) <= 0 or modo not in ("contain", "cover"):
        raise ValueError("Use dimensões positivas e modo contain ou cover")
    if not (0 <= px <= 100 and 0 <= py <= 100):
        raise ValueError("Alinhamento fora de 0 a 100")
    foto = (0, 0, w, h)
    mascaras = [_caixa(m, f"oclusão {i}") for i, m in enumerate(oclusoes, 1)]

    def ajuste(a, b):
        s = (min if modo == "contain" else max)(a/w, b/h)
        return s, (a-s*w)*px/100, (b-s*h)*py/100, (0, 0, a, b)

    base = ajuste(W, H)
    s, dx, dy, tela = base
    vizinhas = [ajuste(a, b) for a in (W, W-1, W+1) for b in (H, H-1, H+1)
                if min(a, b) > 0 and (a, b) != (W, H)]
    avisos = [f"Oclusão {i} fora da janela. Confira origem e unidade."
              for i, m in enumerate(mascaras, 1) if not _inter(m, tela)]

    def medir(origem):
        x, y, u, v = origem

        def projetar(config):
            k, a, b, _ = config
            return (a+k*x, b+k*y, a+k*u, b+k*v)

        r = projetar(base)
        parte = _inter(r, tela)
        total, dentro = _area(r), _area(parte)
        livre = _livre(r, tela, mascaras, 0)
        bordas = [_livre(r, tela, mascaras, d) for d in (-1, 1)]
        # Outra hipótese: a própria janela muda. Máscaras ficam em coordenadas locais.
        cenarios = [(livre/total, W, H)]
        for config in vizinhas:
            caixa, j = projetar(config), config[3]
            cenarios.append((_livre(caixa, j, mascaras, 0)/_area(caixa), j[2], j[3]))
        pior, a, b = min(cenarios, key=lambda t: t[0])
        return dict(arquivo=_xywh(origem), projetado=_xywh(r), na_janela=_xywh(parte),
                    corte_pct=float(100 * (total - dentro) / total),
                    oclusao_pct=float(100 * (dentro - livre) / total),
                    livre_pct=float(100 * livre / total), inteiro_livre=livre == total,
                    teste_1px_pct=[float(100*t/total) for t in bordas],
                    teste_1px_inteiro_livre=[t == total for t in bordas],
                    janela_1px=dict(min_livre_pct=float(100*pior),
                                     pior_janela=[float(a), float(b)],
                                     inteiro_livre_em_todas=pior == 1))

    itens = []
    for i, e in enumerate(essenciais, 1):
        r = _caixa(e, f"essencial {i}")
        if _inter(r, foto) != r:
            raise ValueError(f"Essencial {i} fora do arquivo")
        itens.append(dict(indice=i, **medir(r)))
    if not itens:
        avisos.append("Essenciais não avaliados. Só foi calculada a geometria geral.")
    trecho = _inter(foto, (-dx/s, -dy/s, (W-dx)/s, (H-dy)/s))
    x, y, u, v = trecho
    return dict(escopo="Geometria retangular. Confira a arte e a leitura no destino.",
                modo=modo, janela=[float(W), float(H)], alinhamento_pct=[float(px), float(py)],
                escala=float(s), trecho_arquivo=_xywh(trecho),
                corte_arquivo_etdb=[float(t) for t in (x, y, w-u, h-v)],
                imagem=medir(foto), essenciais=itens, avisos=avisos)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
        epilog="Caixas X Y largura altura. na_janela antecede as oclusões. "
               "teste_1px_pct varia bordas, janela_1px recalcula a projeção.")
    p.add_argument("arquivo", help="largura x altura em pixels, ex. 1200x800")
    p.add_argument("janela", help="largura x altura de exibição, ex. 320x240")
    p.add_argument("modo", choices=["contain", "cover"])
    p.add_argument("--alinhar", nargs=2, action="append", default=[], metavar=("X", "Y"),
                   help="uma vez, de 0 a 100 por eixo. Padrão 50 50. Não centraliza um ponto focal.")
    for arg, onde in [("essencial", "no arquivo"), ("oclusao", "na janela")]:
        p.add_argument("--" + arg, nargs=4, action="append", default=[],
                       metavar=("X", "Y", "L", "A"), help=f"retângulo {onde}, repetível")
    a = p.parse_args()
    if len(a.alinhar) > 1:
        p.error("Use --alinhar uma única vez por execução.")
    try:
        resultado = calcular(a.arquivo.lower().split("x"), a.janela.lower().split("x"),
                             a.modo, a.alinhar[0] if a.alinhar else (50, 50), a.essencial, a.oclusao)
    except ValueError as erro:
        p.error(str(erro))
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
