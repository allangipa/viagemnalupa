# -*- coding: utf-8 -*-
"""Abre um intervalo entre as frases de cada campo do guia (.val).

Dentro do campo as frases sao separadas por <br> e saiam coladas, linha
sobre linha: bloco denso, dificil de ler no celular. O navegador nao aceita
estilo em <br> (testado no Chrome em 6/dez/2026: margem, altura e
line-height sao ignorados), entao o intervalo precisa de um elemento.

O QUE ELE FAZ
-------------
Depois de cada <br> de um <div class="val"> poe um <span class="pausa"></span>
vazio. O CSS (.val .pausa) da a ele a altura do intervalo. O <br> FICA: os
geradores que leem o guia cortam o campo em "<br>" (cluster/ingresso.py,
cluster/comum.py, rio/paginas.py) e continuam cortando igual; o span vazio
some quando eles tiram as etiquetas. Nenhuma palavra e tocada.

Fora do .val o span nao tem estilo nenhum: se algum gerador o copiar para
outra pagina, ele nao aparece.

Pos-processador, na cadeia do regera_ficha.py. Idempotente.

Uso
---
    python _build/layout/respiro.py            # so mostra
    python _build/layout/respiro.py --aplica   # escreve
    python _build/layout/respiro.py --desfaz --aplica   # tira os spans
"""
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PAUSA = '<span class="pausa"></span>'
# o campo nao tem <div> dentro; se um dia tiver, o padrao nao casa e o campo
# fica como esta (melhor sem intervalo do que cortado no lugar errado)
VAL = re.compile(r'(<div class="val">)((?:(?!<div|</div>).)*)(</div>)', re.S)


def poe(m):
    miolo = m.group(2).replace(PAUSA, "")
    if "--desfaz" not in sys.argv:
        miolo = miolo.replace("<br>", "<br>" + PAUSA)
    return m.group(1) + miolo + m.group(3)


def paginas():
    for base, pastas, arquivos in os.walk(RAIZ):
        pastas[:] = [d for d in pastas if not d.startswith((".", "_"))
                     and d not in ("node_modules", "Claude outputs")]
        for a in arquivos:
            if a.endswith(".html"):
                yield os.path.join(base, a)


def main():
    aplica = "--aplica" in sys.argv
    mudou = 0
    for p in sorted(paginas()):
        with open(p, encoding="utf-8", newline="") as f:
            h = f.read()
        if '<div class="val">' not in h:
            continue
        novo = VAL.sub(poe, h)
        if novo != h:
            mudou += 1
            if aplica:
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(novo)
    print("respiro: %d pagina(s) %s" % (mudou, "reescritas" if aplica else "a reescrever"))


if __name__ == "__main__":
    main()
