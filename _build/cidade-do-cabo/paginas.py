# -*- coding: utf-8 -*-
"""Pagina derivada da Cidade do Cabo, no molde de bonito/paginas.py.

  /destinos/cidade-do-cabo/preco-para-estrangeiro/
        quanto o estrangeiro paga em cada atracao, ao lado do preco do
        sul-africano

DE ONDE SAI TUDO: de fontes/leituras-20261205.txt, as paginas oficiais lidas
em 05/12/2026 (SANParks, Table Mountain Aerial Cableway, Robben Island
Museum, SANBI). Cada preco e lido de la por regex; se um sumir, o gerador
para. O cambio e o do boletim do BCB de 23/10/2026, o mesmo da ficha.

Uso
---
    python _build/cidade-do-cabo/paginas.py            # so mostra
    python _build/cidade-do-cabo/paginas.py --aplica   # escreve
"""
import html as H
import importlib.util
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "cluster"))

import comum as C  # noqa: E402
from comum import le, acha, ld, SITE, SOBE, RAIZ  # noqa: E402

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

_s = importlib.util.spec_from_file_location("dados_cabo_paginas", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)

SLUG = "cidade-do-cabo"
NOME = "Cidade do Cabo"
GUIA = os.path.join(RAIZ, "destinos", SLUG, "index.html")
MOLDE = os.path.join(RAIZ, "destinos", SLUG, "quanto-custa", "index.html")
FONTE = le(os.path.join(AQUI, "fontes", "leituras-20261205.txt"))
CREDITOS = json.loads(le(os.path.join(AQUI, "fotos-creditos.json")))
PONTOS = {p["id"]: p for p in _d.CABO["pontos"]}

IRMAS = [
    ("", "Guia dos 6 pontos"),
    ("preco-para-estrangeiro/", "Preço para estrangeiro"),
    ("quanto-custa/", "Quanto custa 5 dias na Cidade do Cabo"),
    ("roteiro-5-dias/", "Roteiro de 5 dias"),
]


def reais(v):
    i, _, c = ("%.2f" % v).partition(".")
    return "R$ %s,%s" % ("{:,}".format(int(i)).replace(",", "."), c)


def capa(img_id):
    cred = CREDITOS[img_id]
    alt = PONTOS[img_id]["foto"]["alt"]
    b = SOBE + "assets/img/%s/%s" % (SLUG, img_id)
    autor, lic = cred["cred"].split(" · ")[:2]
    figura = ('<figure class="hero-capa">\n  <img fetchpriority="high" srcset="%s-400.webp 400w, %s-640.webp 640w, '
              '%s-820.webp 820w, %s.webp 1200w" sizes="(min-width:1080px) 820px, 100vw" src="%s.webp" alt="%s" '
              'width="1200" height="675" decoding="async">\n  <figcaption><p class="foto-cred">Foto: %s · %s · '
              '<a href="%s" target="_blank" rel="noopener">Wikimedia Commons</a> · recortada</p></figcaption>\n'
              '</figure>' % (b, b, b, b, b, H.escape(alt, quote=True), H.escape(autor), lic, cred["pagina"]))
    return figura, "%s/assets/img/%s/%s.webp" % (SITE, SLUG, img_id), alt


def abre_pagina(migalha, eyebrow, h1, lead, figura, painel=""):
    return [
        '<main id="conteudo">\n<div class="faixa"><div class="wrap wrap-estreito">\n',
        '<p class="migalhas"><a href="%s">Início</a> › <a href="../../">Destinos</a> › '
        '<a href="../">%s</a> › %s</p>\n' % (SOBE, NOME, migalha),
        '<div class="hero">\n  <span class="eyebrow">%s</span>\n  <h1>%s</h1>\n  <p>%s</p>\n%s</div>\n'
        % (eyebrow, h1, lead, C.assinatura()),
        figura, "\n", painel, '\n<div style="height:clamp(1.4rem,3vw,2.2rem)"></div>\n</div></div>\n\n',
        '<div class="wrap wrap-estreito">\n',
    ]


def pagina(pasta, titulo, descricao, img, alt, blocos_ld, partes):
    url = "%s/destinos/%s/%s/" % (SITE, SLUG, pasta)
    cabeca, pe = C.esqueleto(MOLDE, titulo, descricao, url, img, alt)
    cabeca = cabeca.replace("</head>", "".join(ld(b) for b in blocos_ld) + "</head>", 1)
    return os.path.join(RAIZ, "destinos", SLUG, pasta, "index.html"), cabeca + "".join(partes) + pe


def real(t):
    return float(t.replace(".", "").replace(",", "."))


ZAR = 0.3036      # BCB, boletim de fechamento de 23/10/2026


def rand(v):
    return "R %s" % "{:,}".format(int(v)).replace(",", ".")


def vezes(a, b):
    return ("%.1f" % (a / b)).replace(".", ",")


# ------------------------------------------------- preco para estrangeiro
def estrangeiro(guia):
    g = lambda pad, o: int(acha(pad, FONTE, o).group(1))
    point_sa = g(r"Cape Point: South African Citizens and Residents R(\d+) / R\d+", "Cape Point, morador")
    point_sadc = g(r"Cape Point: .*?SADC Nationals R(\d+) / R\d+", "Cape Point, SADC")
    point = g(r"Cape Point: [^\n]*International R(\d+) / R\d+", "Cape Point, estrangeiro")
    point_cr = g(r"Cape Point: [^\n]*International R\d+ / R(\d+)", "Cape Point, crianca")
    bould_sa = g(r"Boulders:\s+South African Citizens and Residents R(\d+) / R\d+", "Boulders, morador")
    bould = g(r"Boulders:[^\n]*International R(\d+) / R\d+", "Boulders, estrangeiro")
    bould_cr = g(r"Boulders:[^\n]*International R\d+ / R(\d+)", "Boulders, crianca")
    robben_sa = g(r"South Africans ZAR(\d+) per adult", "Robben Island, morador")
    robben = g(r"Non South Africans ZAR(\d+) per adult", "Robben Island, estrangeiro")
    robben_cr = g(r"Non South Africans ZAR\d+ per adult, ZAR(\d+) per child", "Robben Island, menor")
    kirst = g(r"outside Africa and SADC: R(\d+)", "Kirstenbosch, estrangeiro")
    kirst_sa = g(r"South African Residents & SADC: R(\d+)", "Kirstenbosch, morador")
    kirst_af = g(r"African nationals: R(\d+)", "Kirstenbosch, africano")
    kirst_cr = g(r"Children 6 to 17: R(\d+)", "Kirstenbosch, crianca")
    bonde = g(r"Online Ticket Adult: Return R(\d+)", "bondinho online")
    bonde_bil = g(r"Ticket Office Adult: Return R(\d+)", "bondinho na bilheteria")
    for prova, o_que in (
            (r"cash-free environment", "o cartao nos portoes"),
            (r"One payment per vehicle when entering at Cape Point", "o pagamento por veiculo"),
            (r"The standard rate is automatically applied to all visitors at the gate", "a tarifa padrao"),
            (r"1 November 2026 - 31 October 2027", "a vigencia da SANParks"),
            (r"1 July 2026 - 30 June 2027", "a vigencia do bondinho"),
            (r"Cash payments are no longer accepted", "Kirstenbosch sem dinheiro"),
            (r"Children under 4 years of age travel free of charge", "o menor de 4 no bondinho"),
            (r"Under 6: Free", "o menor de 6 em Kirstenbosch"),
            (r"ZAR venda 0,3036", "o cambio")):
        acha("(%s)" % prova, FONTE, o_que)
    if not (point > point_sa and bould > bould_sa and kirst > kirst_sa and robben > robben_sa):
        sys.exit("PARADO: alguma tarifa de estrangeiro deixou de ser maior que a do morador; reescreva o texto")
    if vezes(point, point_sa) != "5,1" or vezes(bould, bould_sa) != "4,9":
        sys.exit("PARADO: a razao estrangeiro/morador mudou (Cape Point %s, Boulders %s); o titulo fala em cinco vezes"
                 % (vezes(point, point_sa), vezes(bould, bould_sa)))

    linhas = [("Cape Point e Cabo da Boa Esperança", point, point_sa),
              ("Boulders, os pinguins", bould, bould_sa),
              ("Jardim Botânico de Kirstenbosch", kirst, kirst_sa),
              ("Robben Island, com o barco", robben, robben_sa),
              ("Table Mountain, bondinho online", bonde, bonde)]
    soma, soma_sa = sum(l[1] for l in linhas), sum(l[2] for l in linhas)

    url = "%s/destinos/%s/preco-para-estrangeiro/" % (SITE, SLUG)
    titulo = "Cidade do Cabo: o preço de estrangeiro em cada atração (2026)"
    descricao = ("Na Cidade do Cabo o estrangeiro paga até cinco vezes o preço do morador: %s contra %s em Cape "
                 "Point, %s contra %s em Boulders. A tabela das cinco atrações, em rand e em real."
                 % (rand(point), rand(point_sa), rand(bould), rand(bould_sa)))
    figura, img, alt = capa("boulders")

    tabela = "".join(
        '<tr><td>%s</td><td class="n"><b>%s</b></td><td class="n">%s</td><td class="n">%s</td>'
        '<td class="n">%s</td></tr>'
        % (n, rand(e), rand(m), ("%s vezes" % vezes(e, m)) if e != m else "igual", reais(round(e * ZAR, 2)))
        for n, e, m in linhas)
    tabela += ('<tr><td><b>As cinco</b></td><td class="n"><b>%s</b></td><td class="n">%s</td><td class="n">%s vezes'
               '</td><td class="n"><b>%s</b></td></tr>'
               % (rand(soma), rand(soma_sa), vezes(soma, soma_sa), reais(round(soma * ZAR, 2))))

    perguntas = [
        ("Estrangeiro paga mais caro nas atrações da Cidade do Cabo?",
         "Sim, em quatro das cinco principais. Em Cape Point o estrangeiro paga %s e o sul-africano, %s; em "
         "Boulders, %s contra %s; em Kirstenbosch, %s contra %s; em Robben Island, %s contra %s. Só o bondinho "
         "da Table Mountain cobra o mesmo de todos: %s online."
         % (rand(point), rand(point_sa), rand(bould), rand(bould_sa), rand(kirst), rand(kirst_sa),
            rand(robben), rand(robben_sa), rand(bonde))),
        ("Quanto custa a entrada de Cape Point para brasileiro?",
         "%s por adulto e %s por criança de 2 a 11 anos, pela tabela da SANParks válida de 1º de novembro de 2026 "
         "a 31 de outubro de 2027. São cerca de %s por adulto. O portão só aceita cartão, num pagamento por "
         "veículo." % (rand(point), rand(point_cr), reais(round(point * ZAR, 2)))),
        ("Quanto custa ver os pinguins de Boulders?",
         "%s por adulto estrangeiro, cerca de %s, e %s por criança de 2 a 11 anos. O sul-africano paga %s. Só "
         "cartão." % (rand(bould), reais(round(bould * ZAR, 2)), rand(bould_cr), rand(bould_sa))),
        ("Dá para pagar em dinheiro nos parques da Cidade do Cabo?",
         "Não. Os portões de Cape Point e de Boulders só aceitam cartão de débito ou crédito, e o Jardim Botânico "
         "de Kirstenbosch também deixou de aceitar dinheiro."),
        ("Brasileiro tem desconto por ser de país do Sul?",
         "Não. O desconto intermediário da SANParks é para cidadãos da SADC, a comunidade dos países da África "
         "Austral: %s em Cape Point. O brasileiro paga a tarifa internacional, que é a aplicada por padrão no "
         "portão." % rand(point_sadc)),
    ]

    painel = (
        '<div class="painel">'
        '<div class="pcel"><span class="rotp">Cape Point, estrangeiro</span><span class="big c">%s</span>'
        '<span class="sub">O sul-africano paga %s.</span></div>'
        '<div class="pcel"><span class="rotp">Boulders, estrangeiro</span><span class="big">%s</span>'
        '<span class="sub">O sul-africano paga %s.</span></div>'
        '<div class="pcel"><span class="rotp">As cinco atrações</span><span class="big">%s</span>'
        '<span class="sub">Cerca de %s por adulto.</span></div>'
        '<div class="pcel"><span class="rotp">Em dinheiro</span><span class="big">não</span>'
        '<span class="sub">Parques e jardim só aceitam cartão.</span></div>'
        '</div>' % (rand(point), rand(point_sa), rand(bould), rand(bould_sa), rand(soma),
                    reais(round(soma * ZAR, 2))))

    partes = abre_pagina(
        "Preço para estrangeiro", "A tabela de quem vem de fora",
        "Cidade do Cabo: quanto o estrangeiro paga em cada atração",
        "Em quatro das cinco atrações principais, o preço depende do passaporte. Em Cape Point, %s para o "
        "estrangeiro e %s para o sul-africano: %s vezes. A tabela inteira, em rand e em real."
        % (rand(point), rand(point_sa), vezes(point, point_sa)),
        figura, painel) + [
        '<section class="bloco"><div class="aviso a"><span class="t">A tarifa de estrangeiro é a padrão, não a '
        'exceção</span><p>A página da SANParks: <i>“The standard rate is automatically applied to all visitors at '
        'the gate.”</i> Quem tem de provar alguma coisa é o sul-africano, com documento, para pagar menos. O '
        'brasileiro paga a tarifa internacional, sem desconto regional: o preço intermediário é só para cidadãos '
        'da África Austral (SADC).</p></div></section>\n\n',
        '<section class="bloco" id="tabela">\n  <div class="bloco-head"><span class="eyebrow">A tabela</span>'
        '<h2>Estrangeiro e morador, lado a lado</h2><p>Fontes, consultadas em %s: <b>SANParks</b> (Cape Point e '
        'Boulders, tabela de 1º/nov/2026 a 31/out/2027), <b>SANBI</b> (Kirstenbosch, 2026-2027), <b>Robben Island '
        'Museum</b> e <b>Table Mountain Aerial Cableway</b> (1º/jul/2026 a 30/jun/2027). Preço de adulto, em '
        'rand. O valor em real usa a taxa de venda do Banco Central de 23/out/2026 (R 1 = R$ 0,3036).</p></div>\n'
        '  <div class="tabwrap"><table><thead><tr><th>Atração</th><th>Estrangeiro</th><th>Sul-africano</th>'
        '<th>Diferença</th><th>Em real</th></tr></thead><tbody>%s</tbody></table></div>\n'
        '  <p style="color:var(--nevoa);font-size:.9rem">A soma é conta nossa sobre os cinco preços. Em '
        'Kirstenbosch, a tarifa menor vale para morador da África do Sul e da SADC; outros africanos pagam %s.</p>\n'
        '</section>\n\n' % (_d.APURACAO, tabela, rand(kirst_af)),
        '<section class="bloco" id="criancas">\n  <div class="bloco-head"><span class="eyebrow">Crianças</span>'
        '<h2>O que a criança estrangeira paga</h2></div>\n'
        '  <ul class="plain"><li><b>Cape Point</b>: %s, de 2 a 11 anos.</li><li><b>Boulders</b>: %s, de 2 a 11 '
        'anos.</li><li><b>Robben Island</b>: %s, menor de 18.</li><li><b>Kirstenbosch</b>: %s, de 6 a 17 anos, de '
        'qualquer país; menor de 6 não paga.</li><li><b>Bondinho da Table Mountain</b>: menor de 4 não paga.</li>'
        '</ul>\n</section>\n\n' % (rand(point_cr), rand(bould_cr), rand(robben_cr), rand(kirst_cr)),
        '<section class="bloco" id="pagar">\n  <div class="bloco-head"><span class="eyebrow">Na prática</span>'
        '<h2>Como se paga</h2></div>\n'
        '  <ul class="plain"><li><b>Cape Point e Boulders só aceitam cartão</b>, de débito ou crédito: a página '
        'fala em <i>“cash-free environment”</i>.</li><li><b>Em Cape Point, um pagamento por veículo</b>: não se '
        'paga por pessoa no portão.</li><li><b>Kirstenbosch não aceita dinheiro</b>, e vende o ingresso '
        'online.</li><li><b>O bondinho custa %s online e %s na bilheteria</b>, ida e volta — o único dos cinco em '
        'que o preço muda pelo lugar da compra, e não pelo passaporte.</li></ul>\n</section>\n\n'
        % (rand(bonde), rand(bonde_bil)),
        C.faq_html(perguntas, "o preço de estrangeiro na Cidade do Cabo"), "\n",
        C.continua(IRMAS, "da Cidade do Cabo", "preco-para-estrangeiro"),
        C.reserva(guia, SLUG, "na Cidade do Cabo", "estrangeiro", ""),
        '</div>\n',
    ]
    contas = " ".join([reais(round(v * ZAR, 2)) for v in (point, bould, kirst, robben, bonde, soma)]
                      + [rand(soma), rand(soma_sa), "2026", "2027", "2", "11", "1º"])
    for q, a in perguntas:
        C.confere_numeros(a, FONTE + " " + contas, q)
    return pagina("preco-para-estrangeiro", titulo, descricao, img, alt,
                  [C.faq_ld(perguntas), C.migalhas(SLUG, NOME, "Preço para estrangeiro", url)], partes)


def liga_no_guia(h):
    return C.liga_no_ponto(h, "cape-point", "preco-para-estrangeiro/",
                           "Página completa do preço para estrangeiro: as cinco atrações, lado a lado com o "
                           "preço do morador")


def main(aplica):
    C.aplica_tudo((estrangeiro,), ((GUIA, liga_no_guia),), GUIA, aplica)


if __name__ == "__main__":
    main("--aplica" in sys.argv)
