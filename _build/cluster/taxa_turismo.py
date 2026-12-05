# -*- coding: utf-8 -*-
"""A serie "X tem taxa de turismo?": uma pagina por destino.

  /destinos/<slug>/taxa-de-turismo/

POR QUE EXISTE. O levantamento de 05/12/2026 (docs/buscas-2026-12-05.md)
achou "tem taxa de turismo" / "cobra taxa de turismo" no autocompletar de
21 dos 34 destinos. A resposta ja estava apurada na ficha de custos de
cada um e resumida em /taxas/; faltava a pagina que responde so isso.

NADA E APURACAO NOVA, e nada e escrito a mao por cidade:

  a resposta e o resumo   vem do _build/recortes/taxas.py (COBRAM e
                           NAO_COBRAM), que ja confere cada frase e cada
                           numero contra a ficha publicada
  o texto longo            e a propria linha data-tipo="taxa" da ficha de
                           custos, com as etiquetas que ela tem
  a conta por noites       sai de data-noite e data-teto da mesma linha;
                           ficha sem data-noite nao ganha tabela

Se a ficha mudar, o taxas.py para (provas); se a linha de taxa sumir da
ficha, este para. Cidade so entra aqui se estiver nas duas listas: a
CIDADES abaixo (que so tem as preposicoes) e o taxas.py.

As respostas sao diferentes entre si (cobra, nao existe, foi revogada,
ainda nao existe), entao nao sao paginas repetidas com o nome trocado.

Uso
---
    python _build/cluster/taxa_turismo.py            # so mostra
    python _build/cluster/taxa_turismo.py --aplica   # escreve
"""
import html as H
import importlib.util
import io
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comum as C  # noqa: E402
from comum import le, acha, ld, SITE, SOBE, RAIZ  # noqa: E402

# o recortes/taxas.py, importado abaixo, ja troca o sys.stdout para UTF-8;
# trocar de novo aqui fecha o primeiro e derruba o print.
_s = importlib.util.spec_from_file_location("recorte_taxas", os.path.join(RAIZ, "_build", "recortes", "taxas.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)

PASTA = "taxa-de-turismo"

# slug: (nome, "em X", "de X"). So preposicao; o conteudo vem da ficha.
CIDADES = {
    "lisboa":        ("Lisboa", "em Lisboa", "de Lisboa"),
    "porto":         ("Porto", "no Porto", "do Porto"),
    "barcelona":     ("Barcelona", "em Barcelona", "de Barcelona"),
    "aruba":         ("Aruba", "em Aruba", "de Aruba"),
    "gramado":       ("Gramado", "em Gramado", "de Gramado"),
    "sevilha":       ("Sevilha", "em Sevilha", "de Sevilha"),
    "granada":       ("Granada", "em Granada", "de Granada"),
    "londres":       ("Londres", "em Londres", "de Londres"),
    "florianopolis": ("Florianópolis", "em Florianópolis", "de Florianópolis"),
    "foz-do-iguacu": ("Foz do Iguaçu", "em Foz do Iguaçu", "de Foz do Iguaçu"),
    # Roma e Paris: a taxa esta numa linha comum da tabela (data-tipo="ingresso"),
    # fora da soma. O quarto item e o rotulo da linha, para acha-la.
    "roma":          ("Roma", "em Roma", "de Roma", "Contributo di soggiorno"),
    "paris":         ("Paris", "em Paris", "de Paris", "Taxe de séjour"),
    # Apurados em 5/dez/2026 e postos na ficha de cada um como linha de taxa.
    "cancun":        ("Cancún", "em Cancún", "de Cancún"),
    "punta-cana":    ("Punta Cana", "em Punta Cana", "de Punta Cana"),
    "nova-york":     ("Nova York", "em Nova York", "de Nova York"),
    "bariloche":     ("Bariloche", "em Bariloche", "de Bariloche"),
    "madri":         ("Madri", "em Madri", "de Madri"),
    "santiago":      ("Santiago", "em Santiago", "de Santiago"),
    "miami":         ("Miami", "em Miami", "de Miami"),
}
# Miami entrou em 5/dez/2026, quando a composicao dos impostos da diaria foi
# apurada e virou linha de taxa na ficha.

# o estado do NAO_COBRAM vira a resposta curta
CURTA = {
    "revogada": "Não mais",
    "extinta": "Não mais",
    "não achada": "Não achamos nenhuma",
    "não existe": "Não",
    "ainda não existe": "Ainda não",
    "não existe para hóspede": "Não",
    "sem lei nem valor achados": "Sem lei achada",
}


def entrada(slug):
    """(cobra?, taxa, valor ou estado, resumo) do recortes/taxas.py."""
    rel = slug + "/quanto-custa"
    for l in T.COBRAM:
        if l[1] == rel:
            return True, l[2], l[3], l[4]
    for l in T.NAO_COBRAM:
        if l[1] == rel:
            return False, "", l[2], l[3]
    sys.exit("PARADO: %s nao esta no recortes/taxas.py; registre la antes" % slug)


def outros(slug, n=4):
    """Os primeiros lugares das duas listas que nao sao esta cidade, alternando cobra / nao cobra."""
    a = [(l[0], l[3]) for l in T.COBRAM if not l[1].startswith(slug + "/")]
    b = [(l[0], l[2]) for l in T.NAO_COBRAM if not l[1].startswith(slug + "/")]
    saida = []
    while len(saida) < n and (a or b):
        if a:
            saida.append(a.pop(0))
        if b and len(saida) < n:
            saida.append(b.pop(0))
    return saida


def linha_da_ficha(ficha, slug, rotulo=None):
    onde = r'[^>]*' if rotulo else r'[^>]*data-tipo="taxa"[^>]*'
    primeira = re.escape(H.escape(rotulo, quote=False)) if rotulo else r'.*?'
    m = re.search(r'<tr(%s)>\s*<td>(%s)</td>\s*<td[^>]*>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>' % (onde, primeira),
                  ficha, re.S)
    if not m:
        sys.exit("PARADO: a ficha de %s nao tem mais a linha de taxa" % slug)
    attrs = m.group(1)
    noite = re.search(r'data-noite="([\d.]+)"', attrs)
    teto = re.search(r'data-teto="(\d+)"', attrs)
    item = re.sub(r",\s*\d+ noites?$", "", C.limpa(m.group(2)))
    return (item, C.limpa(m.group(3)), re.sub(r"\s+", " ", m.group(4)).strip(),
            float(noite.group(1)) if noite else None, int(teto.group(1)) if teto else None)


def gera(slug):
    nome, onde, de = CIDADES[slug][:3]
    rotulo = CIDADES[slug][3] if len(CIDADES[slug]) > 3 else None
    base = os.path.join(RAIZ, "destinos", slug)
    molde = os.path.join(base, "quanto-custa", "index.html")
    ficha = le(molde)
    guia = le(os.path.join(base, "index.html"))
    cobra, taxa, valor, resumo = entrada(slug)
    item, mostra, obs, noite, teto = linha_da_ficha(ficha, slug, rotulo)
    cfg = json.loads(acha(r'<script type="application/json" class="calc-cfg">(.*?)</script>', ficha, "o cfg").group(1))
    moeda, dec = cfg["moeda"], cfg.get("dec", 2)

    def din(v):
        i, _, c = ("%.*f" % (dec, v)).partition(".")
        return "%s %s%s" % (moeda, "{:,}".format(int(i)).replace(",", "."), ("," + c) if c else "")

    if cobra:
        curta = "Sim"
        resposta = "Sim: %s. %s" % (valor, resumo)
        titulo = "%s tem taxa de turismo? %s (2026)" % (nome, valor[0].upper() + valor[1:])
    else:
        if valor not in CURTA:
            sys.exit("PARADO: estado novo no taxas.py (%s); diga a resposta curta em CURTA" % valor)
        curta = CURTA[valor]
        resposta = "%s. %s" % (curta, resumo)
        titulo = "%s tem taxa de turismo? Em 2026, %s" % (nome, C.minuscula(curta))
    descricao = "%s tem taxa de turismo? %s" % (nome, resposta)
    url = "%s/destinos/%s/%s/" % (SITE, slug, PASTA)

    img = acha(r'<meta property="og:image" content="([^"]*)"', ficha, "a imagem da ficha").group(1)
    alt = H.unescape(acha(r'<meta property="og:image:alt" content="([^"]*)"', ficha, "o alt da ficha").group(1))
    cabeca, pe = C.esqueleto(molde, titulo, descricao, url, img, alt)

    roteiro = sorted(d for d in os.listdir(base) if re.match(r"roteiro-\d+-dias$", d))
    irmas = [("", "Guia %s" % de), (PASTA + "/", "Taxa de turismo"), ("quanto-custa/", "Quanto custa")]
    irmas += [(r + "/", "Roteiro de %s dias" % r.split("-")[1]) for r in roteiro]

    viz = outros(slug)
    # Uma pergunta so, mais a da conta onde ha conta. A primeira versao tinha
    # "E os outros destinos, cobram?", com a mesma resposta nas dez paginas:
    # texto repetido de pagina em pagina, que e o que a serie nao pode ser.
    perguntas = [
        ("%s tem taxa de turismo?" % nome, resposta),
    ]
    contas = ""
    tabela = ""
    if noite:
        noites = list(range(1, 8))
        def custo(n, p):
            return noite * (min(n, teto) if teto else n) * p
        linhas = "".join(
            '<tr><td class="n">%d</td><td class="n"><b>%s</b></td><td class="n">%s</td><td class="n">%s</td></tr>'
            % (n, din(custo(n, 1)), din(custo(n, 2)), din(custo(n, 4))) for n in noites)
        tabela = (
            '<section class="bloco" id="conta">\n  <div class="bloco-head"><span class="eyebrow">A conta</span>'
            '<h2>Quanto dá, por noites e por pessoas</h2><p>Conta nossa sobre o valor da ficha: <b>%s por pessoa '
            'por noite</b>%s.</p></div>\n'
            '  <div class="tabwrap"><table><thead><tr><th>Noites</th><th>1 pessoa</th><th>2 pessoas</th>'
            '<th>4 pessoas</th></tr></thead><tbody>%s</tbody></table></div>\n</section>\n\n'
            % (din(noite), (", até o teto de %d noites" % teto) if teto else "", linhas))
        perguntas.append((
            "Quanto dá a taxa de turismo %s em 5 noites?" % de,
            "%s por pessoa e %s para duas pessoas, a %s por pessoa por noite. É conta nossa sobre o valor da ficha "
            "de custos." % (din(custo(5, 1)), din(custo(5, 2)), din(noite))))
        contas = " ".join(din(custo(n, p)) for n in noites for p in (1, 2, 4)) + " " + din(noite) + " 5"

    painel = (
        '<div class="painel">'
        '<div class="pcel"><span class="rotp">A resposta</span><span class="big c">%s</span>'
        '<span class="sub">%s</span></div>'
        '<div class="pcel"><span class="rotp">%s</span><span class="big">%s</span>'
        '<span class="sub">Como está na ficha de custos.</span></div>'
        '</div>' % (curta, H.escape(taxa or item), "Quanto" if cobra else "Situação", H.escape(valor)))

    partes = [
        '<main id="conteudo">\n<div class="faixa"><div class="wrap wrap-estreito">\n',
        '<p class="migalhas"><a href="%s">Início</a> › <a href="../../">Destinos</a> › '
        '<a href="../">%s</a> › Taxa de turismo</p>\n' % (SOBE, nome),
        '<div class="hero">\n  <span class="eyebrow">A pergunta</span>\n  <h1>%s tem taxa de turismo?</h1>\n'
        '  <p>%s</p>\n%s</div>\n' % (nome, resposta, C.assinatura()),
        painel, '\n<div style="height:clamp(1.4rem,3vw,2.2rem)"></div>\n</div></div>\n\n',
        '<div class="wrap wrap-estreito">\n',
        '<section class="bloco" id="apurado">\n  <div class="bloco-head"><span class="eyebrow">O que apuramos'
        '</span><h2>%s: %s</h2><p>É a linha da <a href="../quanto-custa/">ficha de custos %s</a>, com a fonte e a '
        'data que ela traz.</p></div>\n  %s\n</section>\n\n' % (
            # com valor por noite, o titulo diz o valor por noite: o "mostra" da ficha e o total das noites dela
            H.escape(item), (din(noite) + " por pessoa por noite") if noite else H.escape(mostra), de,
            C.paragrafos(obs)),
        tabela,
        '<section class="bloco" id="outros">\n  <div class="bloco-head"><span class="eyebrow">Para comparar</span>'
        '<h2>E nos outros destinos</h2></div>\n  <ul class="plain">%s</ul>\n'
        '  <p><a href="%staxas/">A tabela completa das taxas de turismo</a>: quem cobra, quanto, e quem não '
        'cobra.</p>\n</section>\n\n'
        % ("".join("<li><b>%s</b>: %s.</li>" % (n, v if re.match(r"[A-Z]+\$|\W", v) else C.minuscula(v))
                   for n, v in viz), SOBE),
        C.faq_html(perguntas, "a taxa de turismo %s" % de), "\n",
        C.continua(irmas, de, PASTA),
        C.reserva(guia, slug, onde, "taxa", ""),
        '</div>\n',
    ]
    fonte = C.limpa(ficha) + " " + contas + " " + " ".join(v for _, v in viz) + " 1º 11º"
    for q, a in perguntas:
        C.confere_numeros(a, fonte, "%s: %s" % (slug, q))
    cabeca = cabeca.replace("</head>", ld(C.faq_ld(perguntas)) + ld(C.migalhas(slug, nome, "Taxa de turismo", url))
                            + "</head>", 1)
    return os.path.join(base, PASTA, "index.html"), cabeca + "".join(partes) + pe


def main(aplica):
    T.confere(T.COBRAM, True)
    T.confere(T.NAO_COBRAM, False)
    for slug in CIDADES:
        alvo, pagina = gera(slug)
        mudou = (not os.path.isfile(alvo)) or le(alvo) != pagina
        print("   %-44s %6d bytes  %s" % (os.path.relpath(alvo, RAIZ).replace(os.sep, "/"), len(pagina.encode("utf-8")),
                                          "escrito" if (aplica and mudou) else ("ja igual" if not mudou else "SO MOSTRANDO")))
        if aplica and mudou:
            os.makedirs(os.path.dirname(alvo), exist_ok=True)
            C.escreve(alvo, pagina)
    if not aplica:
        print("Nada foi alterado. Rode com --aplica.")


if __name__ == "__main__":
    main("--aplica" in sys.argv)
