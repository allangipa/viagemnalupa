# -*- coding: utf-8 -*-
"""Paginas de ingresso: uma atracao por pagina, tirada do guia do destino.

  /destinos/<slug>/<pasta>/      ex.: /destinos/granada/alhambra/

POR QUE EXISTE. O levantamento de 05/12/2026 (docs/buscas-2026-12-05.md)
mostrou que o autocompletar pede o ingresso da atracao pelo nome
("alhambra granada ingressos", "roma ingresso coliseu"), e o guia do
destino responde isso no meio de uma pagina com dez outros pontos. E o
que o Rio e Lisboa ja fazem com Cristo, Pao de Acucar e Pena, a mao; este
gerador faz o mesmo para qualquer ponto de qualquer guia.

NADA E APURACAO NOVA nem texto novo: a pagina e o ponto do guia publicado
- nome, preco, nota, foto e cada campo, com as etiquetas que o guia tem -
mais a lista dos outros pontos da cidade com o preco de cada um. Se o
ponto sumir do guia ou ficar sem preco, o gerador para.

A LIGACAO NO GUIA ("Pagina completa do ingresso...") e posta por
liga_no_ponto. Regerar o guia apaga a ligacao: rode este script de novo
depois de regerar um guia que esteja na lista.

Uso
---
    python _build/cluster/ingresso.py            # so mostra
    python _build/cluster/ingresso.py --aplica   # escreve
"""
import html as H
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comum as C  # noqa: E402
from comum import le, acha, ld, SITE, SOBE, RAIZ  # noqa: E402

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# (slug, id do ponto no guia, pasta, nome curto, "da X", cidade, "em X", "de X")
PAGINAS = [
    ("granada", "alhambra-diurna", "alhambra", "Alhambra", "da Alhambra", "Granada", "em Granada", "de Granada"),
    ("barcelona", "sagrada-familia", "sagrada-familia", "Sagrada Família", "da Sagrada Família",
     "Barcelona", "em Barcelona", "de Barcelona"),
    ("roma", "coliseu", "coliseu", "Coliseu", "do Coliseu", "Roma", "em Roma", "de Roma"),
    ("paris", "louvre", "louvre", "Louvre", "do Louvre", "Paris", "em Paris", "de Paris"),
    ("londres", "torre-de-londres", "torre-de-londres", "Torre de Londres", "da Torre de Londres",
     "Londres", "em Londres", "de Londres"),
    ("sevilha", "real-alcazar", "real-alcazar", "Real Alcázar", "do Real Alcázar",
     "Sevilha", "em Sevilha", "de Sevilha"),
]

ARTIGO = re.compile(r'<article class="ponto" id="([^"]+)">(.*?)</article>', re.S)
CAMPO = re.compile(r'<div class="campo[^"]*"><div class="rot">(.*?)</div><div class="val">(.*?)</div></div>', re.S)


def ponto(art):
    nome = C.limpa(acha(r"<h3[^>]*>(.*?)</h3>", art, "o nome do ponto").group(1))
    tag = re.search(r'<span class="tag">(.*?)</span>', art, re.S)
    val = re.search(r'<span class="preco-val">(.*?)</span>', art, re.S)
    nota = re.search(r'<span class="preco-nota">(.*?)</span>', art, re.S)
    return (nome, C.limpa(tag.group(1)) if tag else "", C.limpa(val.group(1)) if val else "",
            C.limpa(nota.group(1)) if nota else "")


def frases(t, n=2, teto=320):
    """As primeiras frases de um campo, sem etiqueta, para a resposta curta."""
    t = re.sub(r'<span class="flag">.*?</span>', "", t)
    partes = []
    for linha in t.split("<br>"):
        partes += re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú“€£])", C.limpa(linha))
    # A frase da fonte ("Fonte: pagina tal, consultada em...") abre quase todo
    # campo. No campo ela fica; na resposta curta e na descricao, nao: quem
    # perguntou o preco quer o preco, e a fonte esta logo abaixo, inteira.
    partes = [p for p in partes if p and not re.match(r"(Fontes?|Mesma fonte)\b", p)]
    saida = ""
    for p in partes[:n]:
        if saida and len(saida) + len(p) > teto:
            break
        saida = (saida + " " + p).strip()
    return saida


def gera(cfg):
    slug, pid, pasta, curto, da, cidade, onde, de = cfg
    base = os.path.join(RAIZ, "destinos", slug)
    guia = le(os.path.join(base, "index.html"))
    molde = os.path.join(base, "quanto-custa", "index.html")
    artigos = ARTIGO.findall(guia)
    art = dict(artigos).get(pid)
    if art is None:
        sys.exit("PARADO: o guia de %s nao tem mais o ponto %s" % (slug, pid))
    nome, tag, preco, nota = ponto(art)
    campos = CAMPO.findall(art)
    if not preco or not campos:
        sys.exit("PARADO: o ponto %s/%s ficou sem preco ou sem campos" % (slug, pid))

    url = "%s/destinos/%s/%s/" % (SITE, slug, pasta)
    titulo = "Ingresso %s em 2026: %s" % (da, preco)
    if nota and len(titulo) + len(nota) + 2 <= 62:
        titulo += ", " + nota
    primeiro = frases(campos[0][1], 2, 150)
    descricao = "Quanto custa o ingresso %s em 2026: %s%s. %s" % (da, preco, (" — " + nota) if nota else "", primeiro)
    resposta = "%s%s. %s" % (preco, (", " + nota) if nota else "", frases(campos[0][1]))

    fig = re.search(r'<figure class="foto">.*?</figure>', art, re.S)
    if fig:
        figura = fig.group(0).replace("../../assets/", SOBE + "assets/").replace(
            '<figure class="foto">', '<figure class="hero-capa">').replace(' loading="lazy"', ' fetchpriority="high"')
        img = SITE + "/" + acha(r' src="(?:\.\./)+(assets/[^"]+)"', fig.group(0), "a foto").group(1)
        alt = H.unescape(acha(r' alt="([^"]*)"', fig.group(0), "o alt").group(1))
    else:
        f = le(molde)
        figura = ""
        img = acha(r'<meta property="og:image" content="([^"]*)"', f, "a imagem da ficha").group(1)
        alt = H.unescape(acha(r'<meta property="og:image:alt" content="([^"]*)"', f, "o alt da ficha").group(1))
    cabeca, pe = C.esqueleto(molde, titulo, descricao, url, img, alt)

    perguntas = [("Quanto custa o ingresso %s em 2026?" % da, resposta)]
    for rot, val in campos:
        if re.search(r"hor[áa]rio", C.limpa(rot), re.I):
            perguntas.append(("Qual é o horário %s?" % da, frases(val)))
            break

    outros = "".join(
        '<tr><td><a href="../#%s">%s</a></td><td class="n">%s</td><td>%s</td></tr>'
        % (i, H.escape(p[0]), H.escape(p[2]) or "—", H.escape(p[3]))
        for i, p in ((i, ponto(a)) for i, a in artigos) if i != pid)

    roteiro = sorted(d for d in os.listdir(base) if re.match(r"roteiro-\d+-dias$", d))
    irmas = [("", "Guia %s" % de), (pasta + "/", curto), ("quanto-custa/", "Quanto custa")]
    irmas += [(r + "/", "Roteiro de %s dias" % r.split("-")[1]) for r in roteiro]

    painel = (
        '<div class="painel">'
        '<div class="pcel"><span class="rotp">Ingresso</span><span class="big c">%s</span>'
        '<span class="sub">%s</span></div>'
        '<div class="pcel"><span class="rotp">O que é</span><span class="big">%s</span>'
        '<span class="sub">%s, no guia %s.</span></div>'
        '</div>' % (H.escape(preco), H.escape(nota), H.escape(tag or curto), H.escape(nome), de))

    partes = [
        '<main id="conteudo">\n<div class="faixa"><div class="wrap wrap-estreito">\n',
        '<p class="migalhas"><a href="%s">Início</a> › <a href="../../">Destinos</a> › '
        '<a href="../">%s</a> › %s</p>\n' % (SOBE, cidade, curto),
        '<div class="hero">\n  <span class="eyebrow">O ingresso</span>\n  <h1>Ingresso %s: preço e regras em 2026</h1>\n'
        '  <p>%s</p>\n%s</div>\n' % (da, resposta, C.assinatura()),
        figura, "\n", painel, '\n<div style="height:clamp(1.4rem,3vw,2.2rem)"></div>\n</div></div>\n\n',
        '<div class="wrap wrap-estreito">\n',
    ]
    for k, (rot, val) in enumerate(campos):
        partes.append(C.campo(rot.strip(), "campo-%d" % (k + 1), nome if k == 0 else "No guia %s" % de,
                              C.paragrafos(val)))
    partes += [
        '<section class="bloco" id="outros">\n  <div class="bloco-head"><span class="eyebrow">Na mesma viagem</span>'
        '<h2>Os outros pontos %s, com o preço de cada um</h2></div>\n'
        '  <div class="tabwrap"><table><thead><tr><th>Ponto</th><th>Preço</th><th>Nota</th></tr></thead>'
        '<tbody>%s</tbody></table></div>\n</section>\n\n' % (de, outros),
        C.faq_html(perguntas, "o ingresso %s" % da), "\n",
        C.continua(irmas, de, pasta),
        C.reserva(guia, slug, onde, pasta, ""),
        '</div>\n',
    ]
    fonte = C.limpa(guia) + " 2026"
    for q, a in perguntas:
        C.confere_numeros(a, fonte, "%s/%s: %s" % (slug, pasta, q))
    cabeca = cabeca.replace("</head>", ld(C.faq_ld(perguntas)) + ld(C.migalhas(slug, cidade, curto, url)) + "</head>", 1)
    return os.path.join(base, pasta, "index.html"), cabeca + "".join(partes) + pe


def main(aplica):
    for cfg in PAGINAS:
        slug, pid, pasta, curto, da = cfg[:5]
        alvo, pagina = gera(cfg)
        mudou = (not os.path.isfile(alvo)) or le(alvo) != pagina
        print("   %-46s %6d bytes  %s" % (os.path.relpath(alvo, RAIZ).replace(os.sep, "/"), len(pagina.encode("utf-8")),
                                          "escrito" if (aplica and mudou) else ("ja igual" if not mudou else "SO MOSTRANDO")))
        if aplica and mudou:
            os.makedirs(os.path.dirname(alvo), exist_ok=True)
            C.escreve(alvo, pagina)
        g = os.path.join(RAIZ, "destinos", slug, "index.html")
        h = le(g)
        h2 = C.liga_no_ponto(h, pid, pasta + "/", "Página completa do ingresso %s: preço, regras e os outros pontos "
                             "da cidade" % da)
        if h2 != h:
            print("      guia de %s: ligação nova  %s" % (slug, "escrito" if aplica else "SO MOSTRANDO"))
            if aplica:
                C.escreve(g, h2)
    if not aplica:
        print("Nada foi alterado. Rode com --aplica.")


if __name__ == "__main__":
    main("--aplica" in sys.argv)
