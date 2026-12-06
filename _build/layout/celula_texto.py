# -*- coding: utf-8 -*-
"""Marca os quadros de destaque (.pcel .big) que trazem PALAVRA, nao numero.

A letra de maquina (IBM Plex Mono) ficou reservada a numero em 5/dez/2026:
largura fixa ajuda a comparar preco. Mas o mesmo quadro mostra tambem
"Sitio arqueologico", "Nao existe", "Dezembro" - e ai a letra de maquina
destoa. Este script poe a classe "t" no <span class="big"> cujo conteudo nao
tem nenhum algarismo; o CSS (.pcel .big.t) troca a letra so nesses.

So mexe no atributo class. O texto do quadro nao e tocado.

E pos-processador porque o quadro sai de muitos geradores (cluster/ingresso,
cluster/taxa_turismo, as paginas de cada cidade) e de paginas feitas a mao.
Idempotente; se o quadro ganhar numero, a classe sai.

Uso
---
    python _build/layout/celula_texto.py            # so mostra
    python _build/layout/celula_texto.py --aplica   # escreve
"""
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BIG = re.compile(r'<span class="(big(?: [a-z]+)*)">(.*?)</span>', re.S)


def troca(m):
    classes = [c for c in m.group(1).split() if c != "t"]
    if not re.search(r"\d", re.sub(r"<[^>]*>", "", m.group(2))):
        classes.append("t")
    return '<span class="%s">%s</span>' % (" ".join(classes), m.group(2))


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
        if 'class="pcel"' not in h:
            continue
        novo = BIG.sub(troca, h)
        if novo != h:
            mudou += 1
            if aplica:
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(novo)
    print("celula_texto: %d pagina(s) %s" % (mudou, "marcadas" if aplica else "a marcar"))


if __name__ == "__main__":
    main()
