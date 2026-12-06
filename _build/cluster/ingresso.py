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
    # Segunda leva (05/12/2026), pelas atracoes que o autocompletar sugere.
    ("barcelona", "park-guell", "park-guell", "Park Güell", "do Park Güell", "Barcelona", "em Barcelona", "de Barcelona"),
    ("roma", "panteao", "panteao", "Panteão", "do Panteão", "Roma", "em Roma", "de Roma"),
    ("roma", "fontana-di-trevi", "fontana-di-trevi", "Fontana di Trevi", "da Fontana di Trevi",
     "Roma", "em Roma", "de Roma"),
    ("roma", "museus-vaticanos", "museus-vaticanos", "Museus Vaticanos", "dos Museus Vaticanos",
     "Roma", "em Roma", "de Roma"),
    ("sevilha", "catedral-giralda", "catedral-e-giralda", "Catedral e Giralda", "da Catedral de Sevilha e da Giralda",
     "Sevilha", "em Sevilha", "de Sevilha"),
    ("sevilha", "setas-de-sevilla", "setas-de-sevilla", "Setas de Sevilla", "das Setas de Sevilla",
     "Sevilha", "em Sevilha", "de Sevilha"),
    ("foz-do-iguacu", "parque-nacional-do-iguacu", "cataratas", "Cataratas", "das Cataratas do Iguaçu",
     "Foz do Iguaçu", "em Foz do Iguaçu", "de Foz do Iguaçu"),
    ("foz-do-iguacu", "itaipu", "itaipu", "Itaipu", "de Itaipu", "Foz do Iguaçu", "em Foz do Iguaçu", "de Foz do Iguaçu"),
    ("nova-york", "summit", "summit", "SUMMIT", "do SUMMIT One Vanderbilt", "Nova York", "em Nova York", "de Nova York"),
    ("lisboa", "oceanario", "oceanario", "Oceanário", "do Oceanário de Lisboa", "Lisboa", "em Lisboa", "de Lisboa"),
    ("bariloche", "cerro-catedral", "cerro-catedral", "Cerro Catedral", "do Cerro Catedral",
     "Bariloche", "em Bariloche", "de Bariloche"),
    ("bariloche", "cerro-campanario", "cerro-campanario", "Cerro Campanario", "do Cerro Campanario",
     "Bariloche", "em Bariloche", "de Bariloche"),
    ("gramado", "snowland", "snowland", "Snowland", "do Snowland", "Gramado", "em Gramado", "de Gramado"),
    ("paris", "torre-eiffel", "torre-eiffel", "Torre Eiffel", "da Torre Eiffel", "Paris", "em Paris", "de Paris"),
    # Terceira leva (05/12/2026).
    ("paris", "versalhes", "versalhes", "Versalhes", "do Palácio de Versalhes", "Paris", "em Paris", "de Paris"),
    ("paris", "catacumbas", "catacumbas", "Catacumbas", "das Catacumbas de Paris", "Paris", "em Paris", "de Paris"),
    ("londres", "london-eye", "london-eye", "London Eye", "da London Eye", "Londres", "em Londres", "de Londres"),
    ("londres", "abadia-westminster", "abadia-de-westminster", "Abadia de Westminster", "da Abadia de Westminster", "Londres", "em Londres", "de Londres"),
    ("barcelona", "casa-batllo", "casa-batllo", "Casa Batlló", "da Casa Batlló", "Barcelona", "em Barcelona", "de Barcelona"),
    ("madri", "museo-del-prado", "museu-do-prado", "Museu do Prado", "do Museu do Prado", "Madri", "em Madri", "de Madri"),
    ("madri", "palacio-real", "palacio-real", "Palácio Real", "do Palácio Real de Madri", "Madri", "em Madri", "de Madri"),
    ("roma", "galleria-borghese", "galleria-borghese", "Galleria Borghese", "da Galleria Borghese", "Roma", "em Roma", "de Roma"),
    ("lisboa", "mosteiro-jeronimos", "mosteiro-dos-jeronimos", "Mosteiro dos Jerónimos", "do Mosteiro dos Jerónimos", "Lisboa", "em Lisboa", "de Lisboa"),
    ("lisboa", "torre-de-belem", "torre-de-belem", "Torre de Belém", "da Torre de Belém", "Lisboa", "em Lisboa", "de Lisboa"),
    ("nova-york", "empire", "empire-state", "Empire State", "do Empire State Building", "Nova York", "em Nova York", "de Nova York"),
    ("nova-york", "liberdade", "estatua-da-liberdade", "Estátua da Liberdade", "da Estátua da Liberdade", "Nova York", "em Nova York", "de Nova York"),
    ("cancun", "chichen-itza", "chichen-itza", "Chichén Itzá", "de Chichén Itzá", "Cancún", "em Cancún", "de Cancún"),
    ("cancun", "tulum", "tulum", "Tulum", "de Tulum", "Cancún", "em Cancún", "de Cancún"),
    ("porto", "livraria-lello", "livraria-lello", "Livraria Lello", "da Livraria Lello", "Porto", "no Porto", "do Porto"),
    ("cidade-do-cabo", "table-mountain", "table-mountain", "Table Mountain", "do bondinho da Table Mountain", "Cidade do Cabo", "na Cidade do Cabo", "da Cidade do Cabo"),
    ("gramado", "mini-mundo", "mini-mundo", "Mini Mundo", "do Mini Mundo", "Gramado", "em Gramado", "de Gramado"),
    ("granada", "catedral", "catedral", "Catedral", "da Catedral de Granada", "Granada", "em Granada", "de Granada"),
    ("cancun", "xcaret", "xcaret", "Xcaret", "do Xcaret", "Cancún", "em Cancún", "de Cancún"),
    # Reapurados em 05/12/2026 antes de ganhar pagina.
    ("fernando-de-noronha", "ingresso-do-parque", "ingresso-do-parque", "Ingresso do parque", "do Parque Nacional de Noronha", "Fernando de Noronha", "em Fernando de Noronha", "de Fernando de Noronha"),
    ("foz-do-iguacu", "parque-das-aves", "parque-das-aves", "Parque das Aves", "do Parque das Aves", "Foz do Iguaçu", "em Foz do Iguaçu", "de Foz do Iguaçu"),
    ("barcelona", "la-pedrera", "la-pedrera", "La Pedrera", "de La Pedrera", "Barcelona", "em Barcelona", "de Barcelona"),
    ("buenos-aires", "teatro-colon", "teatro-colon", "Teatro Colón", "do Teatro Colón", "Buenos Aires", "em Buenos Aires", "de Buenos Aires"),
    ("santiago", "sky-costanera", "sky-costanera", "Sky Costanera", "do Sky Costanera", "Santiago", "em Santiago", "de Santiago"),
]

# METRO E TRANSPORTE (05/12/2026). Mesmo gerador, duas diferencas:
#   - o titulo, o h1 e a pergunta sao escritos aqui, porque o preco de capa
#     do ponto nem sempre e a tarifa do metro (em Londres e o trem de Heathrow);
#     todo numero deles e conferido contra a pagina de origem;
#   - a origem pode ser a FICHA de custos (linhas da tabela, pelo rotulo),
#     quando o guia nao tem um ponto de transporte: Barcelona e Lisboa.
# So entram cidades com tarifa apurada. Santiago e Rio tem uma frase so na ficha.
METRO = [
    dict(slug="londres", pasta="metro", guia="metro-e-aeroporto", curto="Metrô", cidade="Londres",
         onde="em Londres", de="de Londres", sobre="o metrô de Londres",
         titulo="Metrô de Londres em 2026: Heathrow a £ 15,50 e o teto diário",
         h1="Metrô de Londres: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Londres em 2026?"),
    dict(slug="porto", pasta="metro", guia="metro-do-porto", curto="Metro", cidade="Porto",
         onde="no Porto", de="do Porto", sobre="o metro do Porto",
         titulo="Metro do Porto em 2026: € 1,40 a viagem, Andante Tour € 7,75",
         h1="Metro do Porto: quanto custa em 2026",
         pergunta="Quanto custa o metro do Porto em 2026?"),
    dict(slug="sao-paulo", pasta="metro", guia="transporte", curto="Metrô", cidade="São Paulo",
         onde="em São Paulo", de="de São Paulo", sobre="o metrô de São Paulo",
         titulo="Metrô de São Paulo em 2026: R$ 5,40 e ônibus grátis no domingo",
         h1="Metrô de São Paulo: quanto custa em 2026",
         pergunta="Quanto custa o metrô de São Paulo em 2026?"),
    dict(slug="barcelona", pasta="metro", ficha=[r"T-casual", r"Metrô do aeroporto"], curto="Metrô",
         cidade="Barcelona", onde="em Barcelona", de="de Barcelona", sobre="o metrô de Barcelona",
         nome="Metrô de Barcelona", tag="Transporte", preco="€ 13", nota="T-casual, 10 viagens; aeroporto, € 5,90",
         titulo="Metrô de Barcelona em 2026: T-casual € 13, aeroporto € 5,90",
         h1="Metrô de Barcelona: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Barcelona em 2026?"),
    dict(slug="lisboa", pasta="metro", ficha=[r"Transporte", r"Cartão Navegante"], curto="Metrô",
         cidade="Lisboa", onde="em Lisboa", de="de Lisboa", sobre="o metrô de Lisboa",
         nome="Metrô e elétrico de Lisboa", tag="Transporte", preco="€ 1,72",
         nota="a viagem no zapping; o cartão custa € 0,50",
         titulo="Metrô de Lisboa em 2026: € 1,72 a viagem no zapping",
         h1="Metrô de Lisboa: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Lisboa em 2026?"),
    # Apurados em 5/dez/2026 e postos na linha "Transporte urbano" da ficha (fora do total).
    dict(slug="paris", pasta="metro", ficha=[r"Transporte urbano"], curto="Metrô",
         cidade="Paris", onde="em Paris", de="de Paris", sobre="o metrô de Paris",
         nome="Metrô de Paris", tag="Transporte", preco="€ 2,55", nota="a viagem; aeroporto, € 14",
         titulo="Metrô de Paris em 2026: € 2,55 a viagem, aeroporto € 14",
         h1="Metrô de Paris: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Paris em 2026?"),
    dict(slug="madri", pasta="metro", ficha=[r"Transporte urbano"], curto="Metrô",
         cidade="Madri", onde="em Madri", de="de Madri", sobre="o metrô de Madri",
         nome="Metrô de Madri", tag="Transporte", preco="€ 1,50 a € 2,00", nota="a viagem; 10 viagens, € 7,30",
         titulo="Metrô de Madri em 2026: € 1,50 a € 2,00; 10 viagens, € 7,30",
         h1="Metrô de Madri: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Madri em 2026?"),
    dict(slug="roma", pasta="metro", ficha=[r"Transporte urbano"], curto="Metrô",
         cidade="Roma", onde="em Roma", de="de Roma", sobre="o metrô de Roma",
         nome="Metrô de Roma", tag="Transporte", preco="€ 1,50", nota="o bilhete de 100 minutos; 24 horas, € 8,50",
         titulo="Metrô de Roma em 2026: € 1,50 o bilhete, € 8,50 por 24 horas",
         h1="Metrô de Roma: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Roma em 2026?"),
    # Nova York: a ficha e feita a mao; a linha do metro foi atualizada em 5/dez/2026
    # (US$ 3 desde 4/jan/2026, pela imprensa: os sites da MTA recusaram o acesso).
    dict(slug="nova-york", pasta="metro", ficha=[r"Metrô, semana inteira"], curto="Metrô",
         cidade="Nova York", onde="em Nova York", de="de Nova York", sobre="o metrô de Nova York",
         nome="Metrô de Nova York", tag="Transporte", preco="US$ 3", nota="a viagem; teto de US$ 35 em sete dias",
         titulo="Metrô de Nova York em 2026: US$ 3 a viagem, teto de US$ 35",
         h1="Metrô de Nova York: quanto custa em 2026",
         pergunta="Quanto custa o metrô de Nova York em 2026?"),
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
    # etiqueta seguida de minuscula ("Fonte nao oficial este e o unico...") e
    # ressalva da frase: fica, com dois-pontos. As outras saem.
    t = re.sub(r'<span class="flag">(.*?)</span>\s*(?=(?:<[^>]+>)*[a-zà-ú])', r"\1: ", t)
    t = re.sub(r'<span class="flag">(.*?)</span>(?=\s*:)', r"\1", t)
    t = re.sub(r'<span class="flag">.*?</span>', "", t)
    partes = []
    for linha in t.split("<br>"):
        # o guia do Porto traz as aspas como entidade (&#8220;): sem o unescape
        # a descricao saia com &amp;#8220; no meta
        partes += re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú“€£])", H.unescape(C.limpa(linha)))
    # A frase da fonte ("Fonte: pagina tal, consultada em...") abre quase todo
    # campo. No campo ela fica; na resposta curta e na descricao, nao: quem
    # perguntou o preco quer o preco, e a fonte esta logo abaixo, inteira.
    partes = [p for p in partes if p and not re.match(r"(Fontes?|Mesma fonte)\b(?! não oficial)", p)]
    saida = ""
    for p in partes[:n]:
        if saida and len(saida) + len(p) > teto:
            break
        saida = (saida + " " + p).strip()
    return saida


def linhas_da_ficha(ficha, rotulos, slug):
    """[(rotulo da linha + o que ela mostra, texto da linha)] das linhas da ficha cujo 1o campo casa."""
    saida = []
    for pad in rotulos:
        for m in re.finditer(r"<tr[^>]*>\s*<td>(.*?)</td>\s*<td[^>]*>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", ficha, re.S):
            if re.match(pad, C.limpa(m.group(1))):
                saida.append(("%s: %s" % (C.limpa(m.group(1)), C.limpa(m.group(2))),
                              re.sub(r"\s+", " ", m.group(3)).strip()))
                break
        else:
            sys.exit("PARADO: a ficha de %s nao tem mais a linha '%s'" % (slug, pad))
    return saida


def gera(cfg):
    if isinstance(cfg, dict):
        m = cfg
        slug, pasta, curto, cidade, onde, de = m["slug"], m["pasta"], m["curto"], m["cidade"], m["onde"], m["de"]
        pid = m.get("guia")
    else:
        m = None
        slug, pid, pasta, curto, da, cidade, onde, de = cfg
    base = os.path.join(RAIZ, "destinos", slug)
    # o layout/respiro.py poe um <span class="pausa"> vazio depois de cada <br>
    # dos campos do guia; aqui ele sai, para a pagina do ingresso nao o herdar
    guia = le(os.path.join(base, "index.html")).replace('<span class="pausa"></span>', "")
    molde = os.path.join(base, "quanto-custa", "index.html")
    artigos = ARTIGO.findall(guia)
    art = ""
    if pid:
        art = dict(artigos).get(pid)
        if art is None:
            sys.exit("PARADO: o guia de %s nao tem mais o ponto %s" % (slug, pid))
        nome, tag, preco, nota = ponto(art)
        campos = CAMPO.findall(art)
        origem = C.limpa(guia)
    else:
        ficha = le(molde)
        nome, tag, preco, nota = m["nome"], m["tag"], m["preco"], m["nota"]
        campos = linhas_da_ficha(ficha, m["ficha"], slug)
        origem = C.limpa(ficha)
    if not preco or not campos:
        sys.exit("PARADO: %s/%s ficou sem preco ou sem campos" % (slug, pasta))

    url = "%s/destinos/%s/%s/" % (SITE, slug, pasta)
    primeiro = frases(campos[0][1], 2, 150)
    resposta = "%s%s. %s" % (preco, (", " + nota) if nota else "", frases(campos[0][1]))
    if m:
        titulo, h1, pergunta, sobre, olho = m["titulo"], m["h1"], m["pergunta"], m["sobre"], "O transporte"
        descricao = "%s %s%s. %s" % (pergunta, preco, (" — " + nota) if nota else "", primeiro)
        # titulo, h1, preco e nota escritos a mao: cada numero tem de estar na origem
        C.confere_numeros(" ".join((titulo, h1, preco, nota)), origem + " 2026", "%s/%s: titulo" % (slug, pasta))
    else:
        titulo = "Ingresso %s em 2026: %s" % (da, preco)
        if nota and len(titulo) + len(nota) + 2 <= 62:
            titulo += ", " + nota
        h1, pergunta, sobre, olho = ("Ingresso %s: preço e regras em 2026" % da,
                                     "Quanto custa o ingresso %s em 2026?" % da, "o ingresso %s" % da, "O ingresso")
        descricao = "Quanto custa o ingresso %s em 2026: %s%s. %s" % (da, preco, (" — " + nota) if nota else "", primeiro)

    fig = re.search(r'<figure class="foto">.*?</figure>', art, re.S) if art else None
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

    perguntas = [(pergunta, resposta)]
    for rot, val in campos:
        if not m and re.search(r"hor[áa]rio", C.limpa(rot), re.I):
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
        '<div class="pcel"><span class="rotp">%s</span><span class="big c">%s</span>'
        '<span class="sub">%s</span></div>'
        '<div class="pcel"><span class="rotp">O que é</span><span class="big">%s</span>'
        '<span class="sub">%s, %s.</span></div>'
        '</div>' % ("Tarifa" if m else "Ingresso", H.escape(preco), H.escape(nota), H.escape(tag or curto),
                    H.escape(nome), ("na ficha de custos %s" if (m and not pid) else "no guia %s") % de))

    partes = [
        '<main id="conteudo">\n<div class="faixa"><div class="wrap wrap-estreito">\n',
        '<p class="migalhas"><a href="%s">Início</a> › <a href="../../">Destinos</a> › '
        '<a href="../">%s</a> › %s</p>\n' % (SOBE, cidade, curto),
        '<div class="hero">\n  <span class="eyebrow">%s</span>\n  <h1>%s</h1>\n'
        '  <p>%s</p>\n%s</div>\n' % (olho, h1, resposta, C.assinatura()),
        figura, "\n", painel, '\n<div style="height:clamp(1.4rem,3vw,2.2rem)"></div>\n</div></div>\n\n',
        '<div class="wrap wrap-estreito">\n',
    ]
    for k, (rot, val) in enumerate(campos):
        partes.append(C.campo(rot.strip(), "campo-%d" % (k + 1),
                              nome if k == 0 else ("Na ficha de custos %s" if (m and not pid) else "No guia %s") % de,
                              C.paragrafos(val)))
    partes += [
        '<section class="bloco" id="outros">\n  <div class="bloco-head"><span class="eyebrow">Na mesma viagem</span>'
        '<h2>Os outros pontos %s, com o preço de cada um</h2></div>\n'
        '  <div class="tabwrap"><table><thead><tr><th>Ponto</th><th>Preço</th><th>Nota</th></tr></thead>'
        '<tbody>%s</tbody></table></div>\n</section>\n\n' % (de, outros),
        C.faq_html(perguntas, sobre), "\n",
        C.continua(irmas, de, pasta),
        C.reserva(guia, slug, onde, pasta, ""),
        '</div>\n',
    ]
    fonte = origem + " 2026"
    for q, a in perguntas:
        C.confere_numeros(a, fonte, "%s/%s: %s" % (slug, pasta, q))
    cabeca = cabeca.replace("</head>", ld(C.faq_ld(perguntas)) + ld(C.migalhas(slug, cidade, curto, url)) + "</head>", 1)
    return os.path.join(base, pasta, "index.html"), cabeca + "".join(partes) + pe


def main(aplica):
    for cfg in PAGINAS + METRO:
        if isinstance(cfg, dict):
            slug, pid, pasta = cfg["slug"], cfg.get("guia"), cfg["pasta"]
            texto = "Página completa: %s, com as tarifas e os outros pontos da cidade" % cfg["h1"].split(":")[0]
        else:
            slug, pid, pasta, curto, da = cfg[:5]
            texto = "Página completa do ingresso %s: preço, regras e os outros pontos da cidade" % da
        alvo, pagina = gera(cfg)
        mudou = (not os.path.isfile(alvo)) or le(alvo) != pagina
        print("   %-46s %6d bytes  %s" % (os.path.relpath(alvo, RAIZ).replace(os.sep, "/"), len(pagina.encode("utf-8")),
                                          "escrito" if (aplica and mudou) else ("ja igual" if not mudou else "SO MOSTRANDO")))
        if aplica and mudou:
            os.makedirs(os.path.dirname(alvo), exist_ok=True)
            C.escreve(alvo, pagina)
        g = os.path.join(RAIZ, "destinos", slug, "index.html")
        h = le(g)
        h2 = C.liga_no_ponto(h, pid, pasta + "/", texto) if pid else h
        if h2 != h:
            print("      guia de %s: ligação nova  %s" % (slug, "escrito" if aplica else "SO MOSTRANDO"))
            if aplica:
                C.escreve(g, h2)
    if not aplica:
        print("Nada foi alterado. Rode com --aplica.")


if __name__ == "__main__":
    main("--aplica" in sys.argv)
