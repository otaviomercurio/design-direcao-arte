# Direção de Arte e Design

**Edição pública · Direção de arte, criação, revisão e acabamento**

Versão portátil para criação e revisão de design gráfico. Inclui nove módulos de referência, dois medidores e vinte testes. Esta edição contém exercícios originais e referências públicas; não inclui mídia, dados de clientes ou registros privados de estudo. Use uma pasta vazia e preserve sua instalação atual. Os comandos funcionam na raiz extraída com Python 3.9 ou posterior e biblioteca padrão. No Windows, use `py -3` se esse for o inicializador disponível.

## Conferir antes de usar

Baixe o ZIP pelo botão Code > Download ZIP do repositório, ou clone em uma pasta separada. Para conferir o manifesto, extraia o ZIP mantendo a estrutura de diretórios. Confira os 19 arquivos relacionados em `SHA256SUMS` com `sha256sum -c SHA256SUMS`, `shasum -a 256 -c SHA256SUMS` ou com o comando abaixo. O manifesto não inclui a si próprio. Espera-se `19 OK` no teste em Python.

```sh
python3 -I -B -S -c "from pathlib import Path as P; from hashlib import sha256; lst=[p for p in P().rglob('*') if '.git' not in p.parts]; m=P('SHA256SUMS').read_text('ascii').splitlines(); f={p.as_posix():p for p in lst if p.is_file() and p.as_posix()!='SHA256SUMS'}; ok=not any(p.is_symlink() for p in lst) and len(f)==19 and m==[sha256(f[n].read_bytes()).hexdigest()+'  '+n for n in sorted(f)]; print('19 OK' if ok else 'FALHA'); raise SystemExit(not ok)"
```

Na raiz extraída, execute a linha completa. Ela confere os nomes dos 20 testes das duas suítes antes de executá-los.

```sh
python3 -I -B -S -X utf8 -c "import sys, unittest as u; from hashlib import sha256; s=u.defaultTestLoader.discover('tests'); ids=lambda grupo:[i for t in grupo for i in (ids(t) if isinstance(t,u.TestSuite) else [t.id()])]; a=sorted(ids(s)); len(a)==20 and sha256(' '.join(a).encode('utf-8')).hexdigest()=='48f47c7d09c266a0594eb949c57307b0c152c42cd797c4c151f3be0319d284f4' or sys.exit('FALHA. Confira as duas suites e os 20 testes esperados.'); r=u.TextTestRunner(verbosity=2).run(s); r.testsRun==20 and r.wasSuccessful() and not (r.skipped or r.expectedFailures or r.unexpectedSuccesses) or sys.exit('FALHA. Casos ausentes, ignorados ou sem sucesso.'); print('20 OK (7 + 13)')"
```

Exija a linha final `20 OK (7 + 13)` e código de saída zero. São 7 testes de contraste e 13 de enquadramento. Um `OK` isolado não confirma a execução completa. Pare se faltar um teste ou houver caso ignorado. O manifesto interno confere os arquivos e depende de uma origem confiável.

## Experimentar sem instalar

Abra [Direção de Arte e Design](design-direcao-arte/SKILL.md) e [Composição](design-direcao-arte/references/composicao.md). No exemplo abaixo, um retângulo importante cai sob outro elemento da tela.

```sh
python3 -I -B -S -X utf8 design-direcao-arte/scripts/enquadramento.py 1440x900 360x450 cover --essencial 840 150 200 60 --oclusao 280 75 60 30
```

Veja `oclusao_pct` no primeiro item de `essenciais`. Ele começa em 60. Troque apenas `840` por `650` e confira que cai para zero. O resultado estima a área ocultada com as caixas informadas. Para os comandos que começam por `scripts/` nos textos da skill, entre antes em `design-direcao-arte`.

## Instalar e usar

Em um aplicativo compatível com Agent Skills, use o diretório de skills indicado pelo aplicativo. No Codex, também é possível instalar a pasta em um ambiente isolado de teste. Copie só a pasta `design-direcao-arte` para o diretório de skills reconhecido por esse ambiente. Mantenha `agents/`, `assets/`, `references/` e `scripts/` junto de `SKILL.md`. Deixe `README.md`, `CHANGELOG.md`, `TERMOS-DE-USO.md`, `SHA256SUMS` e `tests/` fora da skill. Se o nome já existir, use um ambiente vazio.

No aplicativo que oferece menções, selecione **@Direção de Arte e Design** e descreva a peça. Se o aplicativo usa o nome da pasta para invocar uma skill, use **design-direcao-arte**. Inclua os arquivos vigentes e diga o que deve permanecer igual. A orientação reúne as etapas de trabalho para que você possa se concentrar no pedido.

> @Direção de Arte e Design Crie um cartaz para a mostra de cerâmica do ateliê. Quero destacar o gesto de modelar. Use a identidade e os dados do convite anexo. Entregue a arte em PNG vertical.

Em criação aberta, a orientação pede dois estudos visuais, uma escolha e a conferência do arquivo exportado. Um ajuste pontual preserva o restante da peça e dispensa estudos. Basta pedir, por exemplo, “Mova a data para o alinhamento do título, mantendo todo o resto”.

A execução depende das ferramentas do aplicativo e do acesso aos arquivos. A menção sozinha não comprova a leitura. A entrada atual inclui “Corrija e reteste” em “Começar pela peça em uso”. Em caso de versão antiga, atualize a lista de skills ou abra uma conversa nova.

Consulte [termos de uso](TERMOS-DE-USO.md).

## Limites

Os cálculos cobrem cores sRGB opacas e geometria retangular. Confira a composição, a fidelidade visual e a legibilidade na exportação e no tamanho de uso. A execução destes testes não acessa fontes externas. Abrir as referências na web depende da disponibilidade de cada origem.
