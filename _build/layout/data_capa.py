# -*- coding: utf-8 -*-
"""Mantem em dia a "Ultima apuracao" do placar da capa (index.html).

Em 5/dez/2026 a capa dizia "17 set 2026" com paginas apuradas no proprio
dia: o numero tinha sido escrito a mao e ninguem voltou la. E o primeiro
sinal de site vivo ou parado que o leitor ve.

DE ONDE SAI A DATA: do nome dos arquivos de fonte. Toda apuracao deixa um
arquivo em alguma pasta fontes/ de _build com a data no nome
(snowland-20261205.txt). A data mais recente entre eles, sem passar de hoje,
e a ultima apuracao. Nada e estimado: sem arquivo novo, a data nao anda.

Uso
---
    python _build/layout/data_capa.py            # so mostra
    python _build/layout/data_capa.py --aplica   # escreve
"""
import datetime
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(AQUI)
RAIZ = os.path.dirname(BUILD)

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()
ALVO = re.compile(r'(<span class="r">Última apuração</span><span class="v">)([^<]*)(</span>)')


def ultima():
    hoje = datetime.date.today()
    melhor = None
    for base, _, arquivos in os.walk(BUILD):
        if os.path.basename(base) != "fontes":
            continue
        for a in arquivos:
            for s in re.findall(r"(?<!\d)(20\d{6})(?!\d)", a):
                try:
                    d = datetime.date(int(s[:4]), int(s[4:6]), int(s[6:]))
                except ValueError:
                    continue
                if d <= hoje and (melhor is None or d > melhor):
                    melhor = d
    return melhor


def main():
    d = ultima()
    if d is None:
        print("data_capa: nenhum arquivo de fonte com data no nome; nada feito")
        return
    texto = "%d %s %d" % (d.day, MESES[d.month - 1], d.year)
    p = os.path.join(RAIZ, "index.html")
    with open(p, encoding="utf-8", newline="") as f:
        h = f.read()
    m = ALVO.search(h)
    if not m:
        print("data_capa: PARADO, nao achei o placar 'Última apuração' na capa")
        sys.exit(1)
    if m.group(2) == texto:
        print("data_capa: a capa ja diz %s" % texto)
        return
    print("data_capa: %s -> %s" % (m.group(2), texto))
    if "--aplica" in sys.argv:
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(h[:m.start(2)] + texto + h[m.end(2):])


if __name__ == "__main__":
    main()
