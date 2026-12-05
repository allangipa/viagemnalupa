# -*- coding: utf-8 -*-
"""Escreve o cabecalho (a barra do topo) em todas as paginas do site.

O QUE ELE POE
-------------
    marca (icone de 40 px + "Viagem na Lupa")
    botao de menu (so aparece no celular)
    Destinos · Ingressos e taxas · Sobre · Buscar · [Calculadora]

Nasceu em 5/dez/2026, da comparacao visual com os concorrentes: o cabecalho
antigo tinha um icone de 30 px e tres palavras em letra de maquina; no
celular o nome sumia e o "Sobre" saia cortado na borda da tela. O Allan
aprovou refazer.

O MENU DO CELULAR NAO USA JAVASCRIPT
------------------------------------
E uma caixa de marcar (input.menu-ck) escondida e um <label> que a aciona;
o CSS mostra a <nav> quando a caixa esta marcada. O site nao tem um script
comum a todas as paginas, e o cabecalho nao e motivo para criar um.

E POS-PROCESSADOR, COMO O assinatura.py, DE PROPOSITO
-----------------------------------------------------
O cabecalho esta escrito em cinco geradores (novos/gera.py, gera_custos.py,
gera_roteiro.py, lisboa/build.py, rio/build.py) e em paginas feitas a mao.
Regerar uma pagina devolve o cabecalho antigo; este script, na cadeia do
regera_ficha.py, repoe. Idempotente: rodar duas vezes nao muda nada.

O que ele preserva de cada pagina: o prefixo relativo (./, ../../ ...), tirado
do link da marca, e qualquer link externo que a <nav> ja tivesse (o YouTube
da pagina Sobre). O item marcado como pagina atual sai do caminho do arquivo.

Uso
---
    python _build/layout/cabecalho.py            # so mostra
    python _build/layout/cabecalho.py --aplica   # escreve
"""
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# (pasta, rotulo). A Calculadora vai por ultimo, como botao de destaque.
ITENS = [("destinos", "Destinos"),
         ("respostas", "Ingressos e taxas"),
         ("sobre", "Sobre")]

LUPA = ('<svg width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
        '<circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2.4"></circle>'
        '<path d="M16.5 16.5 L21 21" stroke="currentColor" stroke-width="2.4" '
        'stroke-linecap="round"></path></svg>')

BARRA = re.compile(r'<header class="bar">.*?</header>', re.S)
MARCA = re.compile(r'<a class="marca" href="([^"]*)"')
EXTERNO = re.compile(r'<a class="externo".*?</a>', re.S)


def le(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def escreve(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def monta(prefixo, secao, externos):
    def atual(pasta):
        return ' aria-current="page"' if pasta == secao else ""
    links = "".join('<a href="%s%s/"%s>%s</a>' % (prefixo, p, atual(p), r) for p, r in ITENS)
    links += "".join(externos)
    links += '<a class="nav-busca" href="%s#busca">%sBuscar</a>' % (prefixo, LUPA)
    links += ('<a class="nav-cta" href="%scalculadora/"%s>Calculadora</a>'
              % (prefixo, atual("calculadora")))
    return ('<header class="bar"><div class="wrap bar-in">\n'
            '<a class="marca" href="%s"><img src="%sassets/img/marca-cabecalho-128.png" '
            'width="40" height="40" alt="" decoding="async"><span>Viagem na Lupa</span></a>\n'
            '<input class="menu-ck" type="checkbox" id="menu-ck" aria-label="Abrir o menu">'
            '<label class="menu-bt" for="menu-ck" aria-hidden="true"><span></span></label>\n'
            '<nav aria-label="Principal">%s</nav>\n'
            '</div></header>' % (prefixo, prefixo, links))


def paginas():
    for base, pastas, arquivos in os.walk(RAIZ):
        pastas[:] = [d for d in pastas if not d.startswith((".", "_"))
                     and d not in ("node_modules", "Claude outputs")]
        for a in arquivos:
            if a.endswith(".html"):
                yield os.path.join(base, a)


def main():
    aplica = "--aplica" in sys.argv
    mudou = sem = 0
    for p in sorted(paginas()):
        rel = os.path.relpath(p, RAIZ).replace(os.sep, "/")
        h = le(p)
        m = BARRA.search(h)
        if not m:
            sem += 1
            print("  sem cabecalho: %s" % rel)
            continue
        mm = MARCA.search(m.group(0))
        if not mm:
            sem += 1
            print("  cabecalho sem marca: %s" % rel)
            continue
        prefixo = mm.group(1)
        if rel == "404.html":
            secao = ""
        else:
            secao = rel.split("/")[0] if "/" in rel else ""
        novo = monta(prefixo, secao, EXTERNO.findall(m.group(0)))
        if novo != m.group(0):
            mudou += 1
            if aplica:
                escreve(p, h[:m.start()] + novo + h[m.end():])
    print("cabecalho: %d pagina(s) %s, %d sem cabecalho"
          % (mudou, "reescritas" if aplica else "a reescrever", sem))


if __name__ == "__main__":
    main()
