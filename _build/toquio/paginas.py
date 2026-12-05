# -*- coding: utf-8 -*-
"""Pagina derivada de Toquio, no molde de bonito/paginas.py.

  /destinos/toquio/taxas-2026/
        as quatro cobrancas do turista que mudaram em 2026: taxa de saida,
        passe de metro, tax-free e taxa de hospedagem

DE ONDE SAI TUDO: de fontes/leituras-20261127.txt (JNTO, Governo
Metropolitano de Toquio e, para o tax-free, imprensa). Cada numero e lido de
la por regex; se um sumir, o gerador para. O cambio e o do boletim do BCB de
23/10/2026, o mesmo da ficha.

Uso
---
    python _build/toquio/paginas.py            # so mostra
    python _build/toquio/paginas.py --aplica   # escreve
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

_s = importlib.util.spec_from_file_location("dados_toquio_paginas", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)

SLUG = "toquio"
NOME = "Tóquio"
GUIA = os.path.join(RAIZ, "destinos", SLUG, "index.html")
MOLDE = os.path.join(RAIZ, "destinos", SLUG, "quanto-custa", "index.html")
FONTE = le(os.path.join(AQUI, "fontes", "leituras-20261127.txt"))
CREDITOS = json.loads(le(os.path.join(AQUI, "fotos-creditos.json")))
PONTOS = {p["id"]: p for p in _d.TOQUIO["pontos"]}

IRMAS = [
    ("", "Guia dos 7 pontos"),
    ("taxas-2026/", "As taxas que mudaram em 2026"),
    ("quanto-custa/", "Quanto custa 5 dias em Tóquio"),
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


JPY = 0.03211     # BCB, boletim de fechamento de 23/10/2026


def iene(v):
    return "¥ %s" % "{:,}".format(int(v)).replace(",", ".")


def n(t):
    return int(t.replace(",", "").replace(".", ""))


# ------------------------------------------------------------ taxas 2026
def taxas(guia):
    m = acha(r"increase from ([\d,]+) JPY to ([\d,]+) JPY", FONTE, "a taxa de saida")
    saida_antes, saida = n(m.group(1)), n(m.group(2))
    acha(r"(As of July 1st, 2026)", FONTE, "a data da taxa de saida")
    acha(r"(automatically factored into passengers' return ticket)", FONTE, "a taxa na passagem")
    m = acha(r"24-hour Ticket ([\d,]+) -> ([\d,]+) ienes;\s*48-hour ([\d,]+) -> ([\d,]+); 72-hour ([\d,]+) -> ([\d,]+)",
             FONTE, "o passe de metro")
    p24a, p24, p48a, p48, p72a, p72 = (n(x) for x in m.groups())
    acha(r"(Precos a partir de 14/03/2026)", FONTE, "a data do passe")
    m = acha(r"isento abaixo de ¥([\d,]+) por pessoa por noite; ¥[\d,]+ a menos de ¥([\d,]+): ¥(\d+); "
             r"¥[\d,]+ ou mais: ¥(\d+)", FONTE, "a taxa de hospedagem em vigor")
    piso, meio, t1, t2 = (n(x) for x in m.groups())
    piso_novo = n(acha(r'"from ¥[\d,]+ to ¥([\d,]+) per person per night"', FONTE, "a isencao nova").group(1))
    pct = int(acha(r'revised to (\d+)%', FONTE, "os 3%").group(1))
    acha(r"(estadias a partir de 1/4/2027)", FONTE, "a data dos 3%")
    minimo = n(acha(r"Minimo de ([\d.]+) ienes sem imposto na mesma loja", FONTE, "o minimo do tax-free").group(1))
    acha(r"(desde 1/11/2026 o turista paga o preco com imposto)", FONTE, "a data do tax-free")
    acha(r"(Nao lemos a pagina da Japan Tourism Agency)", FONTE, "a ressalva do tax-free")
    acha(r"(JPY venda 0,03211)", FONTE, "o cambio")
    if saida != 3 * saida_antes:
        sys.exit("PARADO: a taxa de saida deixou de ser o triplo; o texto diz 'triplicou'")

    def br(v):
        return reais(round(v * JPY, 2))

    url = "%s/destinos/%s/taxas-2026/" % (SITE, SLUG)
    titulo = "Taxa de saída do Japão em 2026: %s, e outras 3 cobranças que mudaram" % iene(saida)
    descricao = ("Quatro cobranças do turista mudaram em Tóquio em 2026: a taxa de saída triplicou para %s, o "
                 "passe de metrô subiu, o tax-free virou reembolso e a taxa de hospedagem vira %d%% da diária em "
                 "abril de 2027." % (iene(saida), pct))
    figura, img, alt = capa("taxa-de-hospedagem")

    tabela = (
        '<tr><td class="n">14/mar/2026</td><td>Tokyo Subway Ticket, 24 horas</td><td class="n">%s</td>'
        '<td class="n"><b>%s</b></td><td>Governo Metropolitano</td></tr>'
        '<tr><td class="n">1º/jul/2026</td><td>Taxa de saída do Japão</td><td class="n">%s</td>'
        '<td class="n"><b>%s</b></td><td>JNTO</td></tr>'
        '<tr><td class="n">1º/nov/2026</td><td>Tax-free nas compras</td><td class="n">isenção na loja</td>'
        '<td class="n"><b>reembolso na saída</b></td><td>só imprensa e guias</td></tr>'
        '<tr><td class="n">1º/abr/2027</td><td>Taxa de hospedagem de Tóquio</td><td class="n">%s ou %s por noite</td>'
        '<td class="n"><b>%d%% da diária</b></td><td>proposta oficial; data pela imprensa</td></tr>'
        % (iene(p24a), iene(p24), iene(saida_antes), iene(saida), iene(t1), iene(t2), pct))

    perguntas = [
        ("Quanto é a taxa de saída do Japão em 2026?",
         "%s por pessoa desde 1º de julho de 2026, cerca de %s; antes, %s. Segundo a JNTO, o órgão oficial de "
         "turismo, na grande maioria dos casos ela já vem embutida na passagem."
         % (iene(saida), br(saida), iene(saida_antes))),
        ("Preciso pagar a taxa de saída no aeroporto?",
         "Em geral, não. A JNTO informa que a taxa é incluída automaticamente no preço da passagem, na compra."),
        ("Quanto custa o passe de metrô de Tóquio para turista?",
         "Desde 14 de março de 2026, o Tokyo Subway Ticket custa %s por 24 horas, %s por 48 horas e %s por 72 "
         "horas. Antes, %s, %s e %s. Criança paga metade."
         % (iene(p24), iene(p48), iene(p72), iene(p24a), iene(p48a), iene(p72a))),
        ("Quanto é a taxa de hospedagem de Tóquio?",
         "Hoje, %s por pessoa por noite em diária de %s até menos de %s, e %s acima disso; abaixo de %s não há "
         "taxa. A proposta do Governo Metropolitano troca isso por %d%% da diária, com isenção abaixo de %s; "
         "segundo a imprensa, vale para estadias a partir de 1º de abril de 2027."
         % (iene(t1), iene(piso), iene(meio), iene(t2), iene(piso), pct, iene(piso_novo))),
        ("O tax-free do Japão acabou?",
         "Não acabou, mudou de forma. Segundo a imprensa e guias de viagem, desde 1º de novembro de 2026 o turista "
         "paga o preço com imposto e recebe o reembolso ao sair do país, com mínimo de %s na mesma loja no mesmo "
         "dia. Não lemos a página do governo japonês sobre a regra." % iene(minimo)),
    ]

    painel = (
        '<div class="painel">'
        '<div class="pcel"><span class="rotp">Taxa de saída, desde 1º/jul</span><span class="big c">%s</span>'
        '<span class="sub">Antes, %s. Vem na passagem.</span></div>'
        '<div class="pcel"><span class="rotp">Passe de metrô, 24 h</span><span class="big">%s</span>'
        '<span class="sub">Antes, %s.</span></div>'
        '<div class="pcel"><span class="rotp">Taxa de hospedagem</span><span class="big">%s ou %s</span>'
        '<span class="sub">Por noite; vira %d%% em abril de 2027.</span></div>'
        '<div class="pcel"><span class="rotp">Tax-free</span><span class="big">reembolso</span>'
        '<span class="sub">Na saída do país, segundo a imprensa.</span></div>'
        '</div>' % (iene(saida), iene(saida_antes), iene(p24), iene(p24a), iene(t1), iene(t2), pct))

    partes = abre_pagina(
        "Taxas que mudaram em 2026", "O que o guia antigo erra",
        "Taxa de saída do Japão e as cobranças que mudaram em 2026",
        "A taxa de saída triplicou, de %s para %s, em 1º de julho. E não foi a única: o passe de metrô subiu, o "
        "tax-free mudou de forma e a taxa de hospedagem de Tóquio tem data para virar percentual."
        % (iene(saida_antes), iene(saida)),
        figura, painel) + [
        '<section class="bloco" id="tabela">\n  <div class="bloco-head"><span class="eyebrow">O calendário</span>'
        '<h2>As quatro mudanças, por data</h2><p>Leituras de %s. A coluna da fonte diz de onde vem cada linha: '
        'duas são de órgão oficial, uma só da imprensa, e uma é proposta oficial com a data noticiada.</p></div>\n'
        '  <div class="tabwrap"><table><thead><tr><th>Desde</th><th>O que mudou</th><th>Antes</th><th>Agora</th>'
        '<th>Fonte</th></tr></thead><tbody>%s</tbody></table></div>\n</section>\n\n' % (_d.APURACAO, tabela),
        '<section class="bloco" id="saida">\n  <div class="bloco-head"><span class="eyebrow">1º de julho de 2026'
        '</span><h2>A taxa de saída: de %s para %s</h2></div>\n'
        '  <p style="color:var(--nevoa)">Fonte: <b>JNTO</b>, o órgão oficial de turismo do Japão: <i>“As of July '
        '1st, 2026, Japan’s international tourist tax will increase from 1,000 JPY to 3,000 JPY.”</i> São cerca '
        'de <b>%s</b> por pessoa, pela taxa de venda do Banco Central de 23/out/2026.</p>'
        '<p style="color:var(--nevoa)"><b>Não se paga no aeroporto</b>: segundo a mesma página, na grande maioria '
        'dos casos a taxa já entra no preço da passagem, na compra. Por isso ela fica fora da ficha de custos '
        'deste site, que não inclui a passagem.</p>\n</section>\n\n' % (iene(saida_antes), iene(saida), br(saida)),
        '<section class="bloco" id="metro">\n  <div class="bloco-head"><span class="eyebrow">14 de março de 2026'
        '</span><h2>O passe de metrô do visitante</h2></div>\n'
        '  <p style="color:var(--nevoa)">Fonte: <b>Governo Metropolitano de Tóquio</b>, comunicado de '
        '30/jan/2026. O Tokyo Subway Ticket vale nas duas redes de metrô da cidade.</p>\n'
        '  <div class="tabwrap"><table><thead><tr><th>Passe</th><th>Antes</th><th>Desde 14/mar/2026</th>'
        '<th>Em real</th></tr></thead><tbody>'
        '<tr><td>24 horas</td><td class="n">%s</td><td class="n"><b>%s</b></td><td class="n">%s</td></tr>'
        '<tr><td>48 horas</td><td class="n">%s</td><td class="n"><b>%s</b></td><td class="n">%s</td></tr>'
        '<tr><td>72 horas</td><td class="n">%s</td><td class="n"><b>%s</b></td><td class="n">%s</td></tr>'
        '</tbody></table></div>\n  <p style="color:var(--nevoa);font-size:.9rem">Criança paga metade.</p>\n'
        '</section>\n\n' % (iene(p24a), iene(p24), br(p24), iene(p48a), iene(p48), br(p48),
                             iene(p72a), iene(p72), br(p72)),
        '<section class="bloco" id="hospedagem">\n  <div class="bloco-head"><span class="eyebrow">1º de abril de '
        '2027</span><h2>A taxa de hospedagem: de valor fixo para %d%%</h2></div>\n'
        '  <p style="color:var(--nevoa)">Fonte: <b>Governo Metropolitano de Tóquio</b>, documento de revisão da '
        'taxa (novembro de 2025). <b>Hoje</b>: isenta abaixo de %s de diária por pessoa; <b>%s</b> de %s até '
        'menos de %s; <b>%s</b> acima disso, por pessoa por noite.</p>'
        '<p style="color:var(--nevoa)"><b>A proposta</b>: a isenção sobe para %s e a taxa passa a ser <b>%d%% da '
        'diária</b>, incluindo hospedagem em casa particular. <span class="flag">Só em fonte secundária</span> a '
        'data: estadias a partir de 1º de abril de 2027, qualquer que seja a data da reserva.</p>\n'
        '</section>\n\n' % (pct, iene(piso), iene(t1), iene(piso), iene(meio), iene(t2), iene(piso_novo), pct),
        '<section class="bloco" id="tax-free">\n  <div class="bloco-head"><span class="eyebrow">1º de novembro de '
        '2026</span><h2>O tax-free virou reembolso</h2></div>\n'
        '  <p style="color:var(--nevoa)"><span class="flag">Só em fonte secundária</span> segundo a imprensa e '
        'guias de viagem, <b>desde 1º de novembro de 2026 o turista paga o preço com imposto</b> e recebe o '
        'reembolso depois da conferência na alfândega, ao sair do Japão. O mínimo é de <b>%s</b>, sem imposto, na '
        'mesma loja no mesmo dia. <b>Não lemos a página do governo japonês</b> sobre a regra: confirme na loja '
        'antes de contar com o reembolso.</p>\n</section>\n\n' % iene(minimo),
        C.faq_html(perguntas, "as taxas do turista em Tóquio"), "\n",
        C.continua(IRMAS, "de Tóquio", "taxas-2026"),
        C.reserva(guia, SLUG, "em Tóquio", "taxas",
                  "A taxa de hospedagem de Tóquio aparece na conta do hotel, por pessoa e por noite. "),
        '</div>\n',
    ]
    contas = " ".join([iene(v) for v in (saida, saida_antes, p24, p48, p72, p24a, p48a, p72a, piso, meio, t1, t2,
                                         piso_novo, minimo)] + [br(saida), "2026", "2027", "1º", "24", "48", "72"])
    for q, a in perguntas:
        C.confere_numeros(a, FONTE + " " + contas, q)
    return pagina("taxas-2026", titulo, descricao, img, alt,
                  [C.faq_ld(perguntas), C.migalhas(SLUG, NOME, "Taxas que mudaram em 2026", url)], partes)


def liga_no_guia(h):
    return C.liga_no_ponto(h, "taxa-de-saida", "taxas-2026/",
                           "Página completa das taxas que mudaram em 2026: taxa de saída, passe de metrô, "
                           "tax-free e taxa de hospedagem, por data")


def main(aplica):
    C.aplica_tudo((taxas,), ((GUIA, liga_no_guia),), GUIA, aplica)


if __name__ == "__main__":
    main("--aplica" in sys.argv)
