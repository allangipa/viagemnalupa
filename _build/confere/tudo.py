# -*- coding: utf-8 -*-
"""Confere o que uma revisao humana nao pega: numero que envelhece sozinho.

Duas familias de erro, as duas ja aconteceram de verdade neste site:

1. Contador defasado. A home ja anunciou "8 destinos" com 6 cartoes. A ficha
   de Montevideu ja anunciou "8 pontos" com 9 secoes apuradas - no titulo,
   na descricao, no og:title, no texto de abertura e nos dois indices. Cada
   ponto novo que entra deixa cinco frases erradas para tras, e nenhuma
   delas da erro em lugar nenhum.

2. Dado estruturado apontando para o vazio. JSON-LD nao quebra a pagina
   quando cita uma URL ou uma imagem que nao existe: fica so errado, em
   silencio, ate o Search Console reclamar semanas depois.

Uso:
    python _build/confere/tudo.py

Sai com codigo 1 se achar problema, para poder virar passo de workflow.
"""
import io
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://viagemnalupa.com.br"

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# Numero por extenso, porque o site escreve "oito pontos", nao "8 pontos".
EXTENSO = {"um": 1, "dois": 2, "tres": 3, "três": 3, "quatro": 4, "cinco": 5,
           "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11,
           "doze": 12, "treze": 13, "catorze": 14, "quinze": 15,
           "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19,
           "vinte": 20, "vinte e um": 21, "vinte e uma": 21,
           "vinte e dois": 22, "vinte e duas": 22,
           "vinte e tres": 23, "vinte e três": 23,
           "vinte e quatro": 24, "vinte e cinco": 25, "vinte e seis": 26,
           "vinte e sete": 27, "vinte e oito": 28,
           "vinte e nove": 29, "trinta": 30,
           "trinta e um": 31, "trinta e uma": 31,
           "trinta e dois": 32, "trinta e duas": 32,
           "trinta e tres": 33, "trinta e três": 33,
           "trinta e quatro": 34}

# Tipos que descendem de CreativeWork e portanto aceitam inLanguage.
# Qualquer outro que a traga esta errado - ver a anotacao no confere_schema.
SO_CRIATIVO = {"WebPage", "ContactPage", "WebSite", "WebApplication", "Article",
               "NewsArticle", "BlogPosting", "CreativeWork", "SoftwareApplication"}

PROBLEMAS = []


def anota(x):
    PROBLEMAS.append(x)


def le(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def paginas():
    for dirp, _, arqs in os.walk(RAIZ):
        if any(x in dirp for x in ("_build", ".git", "Claude outputs", "node_modules")):
            continue
        for a in arqs:
            if a.endswith(".html"):
                p = os.path.join(dirp, a)
                yield "/" + os.path.relpath(p, RAIZ).replace(os.sep, "/"), p


def valor(bruto):
    b = bruto.lower()
    return int(b) if b.isdigit() else EXTENSO[b]


# Como o titulo da calculadora chama cada destino, para saber quantos ele
# nomeia antes do "e mais N".
ROTULO = {
    "buenos-aires":   "Buenos Aires",
    "lisboa":         "Lisboa",
    "maceio":         "Maceió",
    "montevideu":     "Montevidéu",
    "nova-york":      "Nova York",
    "orlando":        "Orlando",
    "rio-de-janeiro": "Rio",
    "santiago":       "Santiago",
}


def rotulo_de(slug):
    return ROTULO.get(slug, slug)


# --------------------------------------------------------------- a verdade

def pontos_reais():
    """Um ponto e uma <article class="ponto" id="...">. E a unica definicao
    que o proprio HTML sustenta, entao e a que vale."""
    d = {}
    base = os.path.join(RAIZ, "destinos")
    for slug in sorted(os.listdir(base)):
        g = os.path.join(base, slug, "index.html")
        if os.path.isfile(g):
            d[slug] = len(re.findall(r'<article class="ponto" id="', le(g)))
    return d


# ------------------------------------------------------------- contadores

def confere_contadores(real):
    print("=== pontos apurados em cada ficha ===")
    for slug, n in real.items():
        print("   %-16s %2d" % (slug, n))
    print("   %-16s %2d destinos" % ("TOTAL", len(real)))
    print()

    # 1. cartao dos indices: "Uruguai - 9 pontos turisticos"
    print("=== cartoes dos indices ===")
    for idx in ("index.html", os.path.join("destinos", "index.html")):
        p = os.path.join(RAIZ, idx)
        if not os.path.isfile(p):
            continue
        h = le(p)
        for m in re.finditer(
                r'href="[^"]*?/?([a-z\-]+)/"[^>]*>([^<]+)</a></h3>'
                r'<span class="pais">([^<]*?)(\d+) pontos', h):
            slug, rotulo, n = m.group(1), m.group(2), int(m.group(4))
            if slug not in real:
                continue
            bate = real[slug] == n
            print("   %-22s %-16s diz %2d  real %2d  %s"
                  % (idx, rotulo, n, real[slug], "ok" if bate else "<<<"))
            if not bate:
                anota("%s: cartao de %s diz %d pontos, a ficha tem %d"
                      % (idx, rotulo, n, real[slug]))

    # 1b. O outro formato de cartao: "Chile - roteiro de 5 dias". O numero
    # tem de bater com a pasta que existe (roteiro-5-dias) e com quantos
    # dias o roteiro de fato descreve.
    print()
    print("=== cartoes que anunciam roteiro ===")
    for idx in ("index.html", os.path.join("destinos", "index.html")):
        p = os.path.join(RAIZ, idx)
        if not os.path.isfile(p):
            continue
        h = le(p)
        for m in re.finditer(
                r'href="[^"]*?/?([a-z\-]+)/"[^>]*>([^<]+)</a></h3>'
                r'<span class="pais">[^<]*?roteiro de (\d+) dias', h):
            slug, rotulo, n = m.group(1), m.group(2), int(m.group(3))
            if slug not in real:
                continue
            pasta = os.path.join(RAIZ, "destinos", slug, "roteiro-%d-dias" % n)
            existe = os.path.isfile(os.path.join(pasta, "index.html"))
            dias = 0
            if existe:
                # Contar <span class="dia-n">, nao <h3>.
                #
                # Contava h3 - um por dia, e funcionava por acaso. Ate o
                # bloco de parceiros entrar no roteiro trazendo o seu
                # proprio h3: a pagina de Nova York passou a "descrever 8
                # dias". O h3 e so o titulo do dia; quem marca o dia e o
                # dia-n, e esse nao aparece em mais lugar nenhum.
                dias = len(re.findall(
                    r'<span class="dia-n">',
                    le(os.path.join(pasta, "index.html"))))
            bate = existe and dias == n
            print("   %-22s %-16s diz %d dias  pasta=%-3s h3=%-3s %s"
                  % (idx, rotulo, n, "ok" if existe else "NAO", dias,
                     "ok" if bate else "<<<"))
            if not existe:
                anota("%s: cartao de %s aponta roteiro de %d dias, mas a pasta "
                      "roteiro-%d-dias nao existe" % (idx, rotulo, n, n))
            elif dias != n:
                anota("%s: cartao de %s diz %d dias, o roteiro descreve %d"
                      % (idx, rotulo, n, dias))

    # 1c. O placar da home: "Pontos apurados". Ja esteve em 86 quando eram
    # 101 - era a conta de antes de Montevideu e Orlando entrarem. E o
    # numero mais visivel do site, o primeiro que o leitor ve.
    print()
    print("=== placar da home ===")
    soma = sum(real.values())
    ph = os.path.join(RAIZ, "index.html")
    if os.path.isfile(ph):
        h = le(ph)
        m = re.search(r'<span class="r">Pontos apurados</span>'
                      r'<span class="v">(\d+)</span>', h)
        if m:
            diz = int(m.group(1))
            print("   pontos apurados: diz %d  real %d  %s"
                  % (diz, soma, "ok" if diz == soma else "<<<"))
            if diz != soma:
                anota("index.html: o placar diz %d pontos apurados, somam %d"
                      % (diz, soma))
        else:
            print("   (placar nao encontrado - o formato mudou?)")

    # 2. numero de destinos que o site diz ter.
    #
    # So conta a frase que declara o acervo inteiro. "Rio, Lisboa, Nova York
    # e mais tres destinos", na calculadora, NAO e isso: e contagem relativa
    # ao que aquela pagina cobre, e tem conferencia propria mais abaixo.
    print()
    print("=== quantos destinos o site diz ter ===")
    alvo = len(real)
    TOTAL_DESTINOS = re.compile(
        r"(?<!mais\s)(\d+|%s)\s+destinos\b(?!\s+(?:que|onde|com\s+o))"
        % "|".join(EXTENSO), re.I)
    for rel, p in paginas():
        h = le(p)
        for m in TOTAL_DESTINOS.finditer(h):
            n = valor(m.group(1))
            bate = n == alvo
            print("   %-44s diz %-10s %s" % (rel, m.group(1), "ok" if bate else "<<<"))
            if not bate:
                anota("%s: fala em %s destinos, existem %d" % (rel, m.group(1), alvo))

    # 3. a calculadora promete no titulo N nomeados + "mais M". Nomeado mais
    # M tem de dar o tanto de destino que ela realmente cobre.
    print()
    print("=== alcance da calculadora ===")
    pc = os.path.join(RAIZ, "calculadora", "index.html")
    if os.path.isfile(pc):
        h = le(pc)
        # Cobertura de fato: cada cidade e um bloco .ficha-calc proprio.
        # Contar "destinos/<slug>/" no HTML inflava a conta, porque o
        # bloco tambem linka a ficha do destino.
        cobre = set(re.findall(r'data-cidade="([a-z\-]+)"', h)) & set(real)
        m = re.search(r"<title>([^<]*)</title>", h)
        titulo = m.group(1) if m else ""
        print("   cobre de fato : %d  (%s)" % (len(cobre), ", ".join(sorted(cobre))))

        # O titulo diz um numero de destinos. Antes ele dizia "Rio,
        # Lisboa, Nova York e mais tres" - formato que so funcionava
        # enquanto a lista fosse pequena, e que ficou mentiroso quando a
        # calculadora passou de seis para nove.
        # "cidades", nao "destinos": o site tem dez destinos e a
        # calculadora cobre nove deles. Com a mesma palavra nos dois
        # lugares, a checagem do total do site lia o titulo da
        # calculadora e acusava contradicao onde nao havia.
        mm = re.search(r"(\d+|%s)\s+cidades" % "|".join(EXTENSO), titulo, re.I)
        if not mm:
            anota("/calculadora/: o titulo nao diz quantas cidades a "
                  "calculadora cobre")
        else:
            prometido = valor(mm.group(1))
            print("   titulo promete: %s = %d  %s"
                  % (mm.group(1), prometido,
                     "ok" if prometido == len(cobre) else "<<<"))
            if prometido != len(cobre):
                anota("/calculadora/: o titulo promete %d destinos, a pagina "
                      "cobre %d" % (prometido, len(cobre)))

        # E os destinos que existem e ficaram de fora: nao e erro, mas
        # tem de estar declarado em sincroniza.py, nao acontecer calado.
        fora = set(real) - cobre
        if fora:
            print("   fora da calculadora: %s" % ", ".join(sorted(fora)))
        faltam = set(real) - cobre
        if faltam:
            print("   fora da calculadora: %s" % ", ".join(sorted(faltam)))

    # 4. a ficha conferindo a si mesma.
    #
    # Prosa fala em "tres pontos que nunca cobram" e "doze pontos pagos", que
    # sao subconjuntos legitimos. Conferir todo "N pontos" faria o verificador
    # gritar a toa - e verificador que grita a toa ninguem le. Entao so as
    # formas que realmente declaram o total da ficha entram aqui.
    print()
    print("=== cada ficha contra o proprio numero ===")
    DECLARA_TOTAL = re.compile(
        r"(\d+|%s)\s+pontos\s+"
        r"(turísticos|turisticos|com\s+preço|com\s+preco|abaixo|certos|de\s+[A-ZÀ-Ý])"
        % "|".join(EXTENSO), re.I)
    achou = False
    for slug, n in real.items():
        h = le(os.path.join(RAIZ, "destinos", slug, "index.html"))
        for m in DECLARA_TOTAL.finditer(h):
            antes = h[max(0, m.start() - 24):m.start()].lower()
            if re.search(r"(dos|das|de)\s*$", antes):
                continue
            if valor(m.group(1)) != n:
                achou = True
                trecho = re.sub(r"<[^>]+>", "", h[max(0, m.start() - 70):m.end() + 30])
                print("   %-16s diz %-10s real %2d   <<<  ...%s..."
                      % (slug, m.group(1), n,
                         re.sub(r"\s+", " ", trecho).strip()[-100:]))
                anota("destinos/%s: declara %s pontos, tem %d"
                      % (slug, m.group(1), n))
    if not achou:
        print("   todas conferem")


# ---------------------------------------------------------- dado estruturado

def caminho_de(url):
    if not url.startswith(SITE):
        return None
    rel = url[len(SITE):].split("#")[0].split("?")[0].lstrip("/")
    if rel == "" or rel.endswith("/"):
        return os.path.join(RAIZ, rel.replace("/", os.sep), "index.html")
    return os.path.join(RAIZ, rel.replace("/", os.sep))


def confere_schema():
    print()
    print("=== dado estruturado ===")
    urls, imgs, tipos = set(), set(), {}
    com, sem = [], []

    def anda(o, pag):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("url", "item") and isinstance(v, str):
                    urls.add((v, pag))
                elif k == "image" and isinstance(v, str):
                    imgs.add((v, pag))
                else:
                    anda(v, pag)
        elif isinstance(o, list):
            for v in o:
                anda(v, pag)

    for rel, p in paginas():
        h = le(p)
        if h.count("<head>") != 1 or h.count("</head>") != 1:
            anota("%s: <head> desbalanceado" % rel)
        if ("tp-drive:inicio" in h) != ("tp-drive:fim" in h):
            anota("%s: marcador do Travelpayouts quebrado" % rel)
        # AdSense: meta de verificacao no <head> e faixa de consentimento
        # antes do </body>. Os geradores de _build/ nao sabem deles - pagina
        # regerada sai sem os dois, sem erro nenhum.
        if (h.count("<!-- adsense:inicio") != 1 or h.count("<!-- adsense:fim -->") != 1
                or h.count("<!-- consentimento:inicio -->") != 1
                or h.count("<!-- consentimento:fim -->") != 1):
            anota("%s: sem AdSense/faixa de consentimento, ou duplicado "
                  "(rode _build/adsense/instala.py --aplica)" % rel)
        # Tag de bloco aberta e fechada em numero diferente.
        #
        # Entrou porque aconteceu: um script de reorganizacao duplicou o
        # </article> de Montevideu (9 abriam, 18 fechavam) e de Orlando
        # (6 e 12). HTML invalido nao da erro em lugar nenhum - o
        # navegador conserta em silencio, cada um do seu jeito, e o
        # estrago so aparece num layout torto que ninguem sabe explicar.
        for tag in ("article", "section", "details", "summary", "figure",
                    "main", "header", "footer", "table"):
            abre = len(re.findall(r"<%s[\s>]" % tag, h))
            fecha = len(re.findall(r"</%s>" % tag, h))
            if abre != fecha:
                anota("%s: <%s> abre %d e fecha %d"
                      % (rel, tag, abre, fecha))

        fim = h.find("</head>")
        achou = 0
        for m in re.finditer(
                r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            achou += 1
            if m.start() > fim:
                anota("%s: bloco JSON-LD fora do <head>" % rel)
            try:
                o = json.loads(m.group(1).replace("<\\/", "</"))
            except Exception as e:
                anota("%s: JSON-LD invalido -> %s" % (rel, e))
                continue
            for x in (o if isinstance(o, list) else [o]):
                if not isinstance(x, dict):
                    continue
                t = x.get("@type", "?")
                tipos[t] = tipos.get(t, 0) + 1
                if "@context" not in x:
                    anota("%s: bloco %s sem @context" % (rel, t))
                # inLanguage e de CreativeWork. Posta num Place ou num
                # Intangible, o validador do schema.org avisa. Ja aconteceu:
                # os blocos originais de Lisboa e do Rio traziam isso e o
                # gerador copiou para mais dez antes de alguem reparar.
                if "inLanguage" in x and t not in SO_CRIATIVO:
                    anota("%s: %s nao aceita inLanguage (e de CreativeWork)"
                          % (rel, t))
            anda(o, rel)
        (com if achou else sem).append(rel)

    for u, pag in sorted(urls):
        c = caminho_de(u)
        if c is not None and not os.path.isfile(c):
            anota("%s: JSON-LD aponta para pagina inexistente -> %s" % (pag, u))
    for u, pag in sorted(imgs):
        c = caminho_de(u)
        if c is not None and not os.path.isfile(c):
            anota("%s: JSON-LD aponta para imagem inexistente -> %s" % (pag, u))

    print("   paginas com dado estruturado : %d" % len(com))
    print("   paginas SEM                  : %d" % len(sem))
    for r in sem:
        print("        %s" % r)
    # Listar nao bastava. As fichas de custo de Cancun e Fortaleza ficaram
    # no ar sem nenhum bloco - o gerador sabia monta-las, so nunca foi
    # rodado depois que as paginas nasceram - e o verificador imprimiu
    # "Nada divergente" com as duas na lista acima. Agora reclama.
    #
    # A 404 e a unica excecao legitima: nao e pagina para indexar.
    for r in sem:
        if os.path.basename(r) != "404.html":
            anota("%s: no ar sem nenhum dado estruturado "
                  "(rode _build/schema/gera.py --aplica)" % r)
    print("   URLs conferidas              : %d" % len(urls))
    print("   imagens conferidas           : %d" % len(imgs))
    print("   por tipo:")
    for t, q in sorted(tipos.items(), key=lambda x: -x[1]):
        print("      %-22s %d" % (t, q))


def confere_itemlist(real):
    """O ItemList do JSON-LD conta os mesmos pontos que a ficha tem?

    O gerador de schema nao reescreve bloco que ja existe - regra boa,
    que protege redacao humana. Mas o ItemList carrega uma CONTAGEM, e
    contagem mente quando a ficha cresce.

    Nova York ganhou o grupo de Friends e passou de 17 para 20 pontos. O
    ItemList continuou anunciando 17 atracoes, com a lista antiga, e nada
    reclamou - nem o validador do schema.org, porque o bloco e valido;
    so esta desatualizado.
    """
    print()
    print("=== ItemList do JSON-LD contra os pontos da ficha ===")
    fora = 0
    for slug in sorted(real):
        p = os.path.join(RAIZ, "destinos", slug, "index.html")
        if not os.path.isfile(p):
            continue
        h = le(p)
        for m in re.finditer(
                r'(?s)<script type="application/ld\+json">(.*?)</script>', h):
            try:
                d = json.loads(m.group(1))
            except Exception:
                continue
            for x in (d if isinstance(d, list) else [d]):
                if not isinstance(x, dict) or x.get("@type") != "ItemList":
                    continue
                n = x.get("numberOfItems")
                itens = len(x.get("itemListElement") or [])
                if n != real[slug] or itens != real[slug]:
                    fora += 1
                    anota("destinos/%s: o ItemList do JSON-LD anuncia %s "
                          "atracoes e lista %d, mas a ficha tem %d "
                          "(rode _build/schema/gera.py --aplica)"
                          % (slug, n, itens, real[slug]))
    print("   %d ficha(s) conferida(s), %d fora de sincronia"
          % (len(real), fora))


def confere_cartoes():
    """Todo cartao de destino abre clicando no retangulo inteiro?

    O CSS poe .dest-link cobrindo o cartao (position:absolute; inset:0),
    e sem esse elemento so os links visiveis clicam. Foi o que aconteceu
    com Bariloche e Punta Cana: o cartao parecia certo na tela, porque o
    elemento que faltava e justamente o invisivel.

    Quem reparou foi o Allan, clicando. Agora reclama aqui antes.
    """
    print()
    print("=== cartoes de destino: o retangulo inteiro clica? ===")
    for rel in ("index.html", os.path.join("destinos", "index.html")):
        p = os.path.join(RAIZ, rel)
        if not os.path.isfile(p):
            continue
        h = le(p)
        cartoes = re.findall(r"(?s)<article class=\"dest\".*?</article>", h)
        sem = []
        for b in cartoes:
            if 'class="dest-link"' in b:
                continue
            nome = re.search(r"<h3><a[^>]*>([^<]+)</a>", b)
            sem.append(nome.group(1) if nome else "?")
        print("   %-22s %d cartao(oes), %d sem o link do retangulo"
              % (rel, len(cartoes), len(sem)))
        for nome in sem:
            anota("%s: o cartao de %s nao abre clicando no retangulo "
                  "(falta <a class=\"dest-link\">; rode "
                  "_build/conserto/dest_link.py --aplica)" % (rel, nome))


def confere_parceiros():
    """A copia do link de parceiro bate com a ficha de custos?

    A ficha de destino e o roteiro trazem uma copia dos links de
    Aviasales e Booking que vivem na ficha de custos. So o sub-id muda,
    para o painel separar de qual pagina veio o clique.

    O coletor de voos reescreve a ficha de custos todo dia. Se o passo de
    propagacao falhar ou for esquecido, as copias apontam para a busca de
    ontem - e nada na pagina denuncia isso. Aqui denuncia.
    """
    print()
    print("=== links de parceiro: a copia bate com a ficha de custos? ===")
    base = os.path.join(RAIZ, "destinos")
    sem_subid = lambda u: re.sub(r"(marker=\d+\.|[?&]sid=)[^&]*", r"\1", u)
    olhadas = 0
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        fonte = os.path.join(d, "quanto-custa", "index.html")
        if not os.path.isfile(fonte):
            continue
        hf = le(fonte)
        alvos = [("ficha", os.path.join(d, "index.html"))]
        for sub in sorted(os.listdir(d)):
            if re.fullmatch(r"roteiro-\d+-dias", sub):
                p = os.path.join(d, sub, "index.html")
                if os.path.isfile(p):
                    alvos.append(("roteiro", p))
        for rotulo, p in alvos:
            h = le(p)
            if "<!-- parceiros:espalhados -->" not in h:
                anota("destinos/%s (%s): sem o bloco de parceiros "
                      "(rode _build/parceiros/espalha.py --aplica)"
                      % (slug, rotulo))
                continue
            for quem, marca in (("Aviasales", "aviasales"),
                                ("Booking", "jdoqocy")):
                na_fonte = re.search(
                    r'<a class="parceiro" href="([^"]*%s[^"]*)"' % marca, hf)
                na_copia = re.search(
                    r'<a class="parceiro" href="([^"]*%s[^"]*)"' % marca, h)
                if not na_fonte:
                    continue
                if not na_copia:
                    anota("destinos/%s (%s): sem o link de %s"
                          % (slug, rotulo, quem))
                    continue
                olhadas += 1
                if sem_subid(na_fonte.group(1)) != sem_subid(na_copia.group(1)):
                    anota("destinos/%s (%s): o link de %s difere do da ficha "
                          "de custos (rode _build/parceiros/espalha.py "
                          "--aplica)" % (slug, rotulo, quem))
    print("   copias conferidas: %d" % olhadas)


def _moeda(t):
    """Le 'US$ 2.181' ou '€ 25,50' e devolve float. None se nao for numero."""
    t = re.sub(r"<[^>]+>", "", t).replace(" ", " ").strip()
    m = re.search(r"([\d][\d.,]*)", t)
    if not m:
        return None
    v = m.group(1)
    if "," in v:                      # pt-BR: virgula decimal
        v = v.replace(".", "").replace(",", ".")
    elif re.search(r"\.\d{3}(?!\d)", v):  # ponto de milhar
        v = v.replace(".", "")
    try:
        return float(v)
    except ValueError:
        return None


def confere_conta_fechada():
    """O bloco "A conta fechada" do roteiro fecha, e bate com a ficha?

    Nasceu de um defeito real, achado pelo Allan em 7/out/2026 e nao por
    este script: o roteiro de 7 dias de Nova York dizia "Ingressos, 9
    pontos pagos US$ 332" e "Total por pessoa US$ 2.181". As parcelas
    somavam 2.167; o total dizia 2.181.

    A causa: o commit 4ffdf08 acrescentou o Vessel (US$ 14) a ficha de
    custos, levando os ingressos de 9/US$ 332 para 10/US$ 346, e no
    roteiro mudou SO O TOTAL. A linha das parcelas ficou para tras, e a
    pagina ficou semanas no ar com a conta errada sem nada denunciar.

    Sao duas conferencias, porque pegam defeitos diferentes:

      1. INTERNA   as parcelas tem de somar o total exibido ao lado.
                   Pega "alguem editou um numero so".

      2. CONTRA A FICHA   a parcela de ingressos tem de bater com a soma
                   dos ingressos da ficha de custos, e a contagem de
                   "N pontos pagos" com quantas linhas de ingresso a
                   ficha tem com valor acima de zero. Pega "a ficha
                   mudou e ninguem tocou no roteiro" - inclusive quando
                   o total foi atualizado junto e a conta interna fecha.

    Hoje so a pagina de Nova York tem esse bloco, porque e a unica
    mantida a mao; os outros 19 roteiros sao gerados e nao tem resumo de
    conta. A conferencia procura a <section> intitulada "A conta fechada"
    em TODAS as paginas, entao cobre sozinha o dia em que outra ganhar
    uma. Nao basta procurar .pcel: essa classe tambem e celula de
    destaque nas fichas e nos guias, onde nao ha total - olhar a pagina
    inteira acusaria dez paginas sas.
    """
    print()
    print("=== bloco \"A conta fechada\": as parcelas somam o total? ===")
    achou = 0
    for url, caminho in paginas():
        pag = le(caminho)
        # A classe .pcel tambem e usada em celula de destaque nas fichas e
        # nos guias, onde NAO ha linha de total. Olhar a pagina inteira
        # acusaria essas como defeito. Entao a conferencia se limita a
        # <section> cujo titulo e "A conta fechada".
        sec = re.search(r'(?s)<section class="bloco">\s*<div class="bloco-head">'
                        r'\s*<h2>\s*A conta fechada\s*</h2>.*?</section>', pag)
        if not sec:
            continue
        h = sec.group(0)
        cel = re.findall(r'<div class="pcel"><span class="rotp">(.*?)</span>'
                         r'<span class="big[^"]*">(.*?)</span></div>', h, re.S)
        if not cel:
            anota("%s: tem o bloco \"A conta fechada\" mas nenhuma celula "
                  "legivel dentro dele" % url)
            continue
        achou += 1
        parcelas, total, ingressos, quantos = 0.0, None, None, None
        for rot, val in cel:
            rot = re.sub(r"<[^>]+>", "", rot).strip()
            v = _moeda(val)
            if v is None:
                continue
            if re.search(r"total", rot, re.I):
                total = v
                continue
            parcelas += v
            if re.search(r"ingresso", rot, re.I):
                ingressos = v
                m = re.search(r"(\d+)\s+pontos?\s+pagos", rot, re.I)
                if m:
                    quantos = int(m.group(1))
        if total is None:
            anota("%s: bloco da conta sem linha de total" % url)
            continue

        # ---------------------------------------- 1. a conta fecha sozinha?
        if abs(parcelas - total) >= 0.005:
            anota("%s: as parcelas do bloco da conta somam %.2f, mas o total "
                  "exibido e %.2f (diferenca de %.2f)"
                  % (url, parcelas, total, total - parcelas))
            print("   %-42s parcelas %9.2f  total %9.2f  <<< DIVERGE"
                  % (url, parcelas, total))
        else:
            print("   %-42s parcelas %9.2f  total %9.2f  ok"
                  % (url, parcelas, total))

        # ---------------------------------------- 2. bate com a ficha?
        slug = url.strip("/").split("/")[1] if url.startswith("/destinos/") else None
        ficha = os.path.join(RAIZ, "destinos", slug or "", "quanto-custa",
                             "index.html")
        if not slug or not os.path.isfile(ficha):
            continue
        vals = [float(x) for x in re.findall(
            r'<tr data-tipo="ingresso"[^>]*data-v="([\d.]+)"', le(ficha))]
        pagos = [x for x in vals if x > 0]
        if not pagos:
            continue
        if ingressos is not None and abs(sum(pagos) - ingressos) >= 0.005:
            anota("%s: o bloco diz %.2f de ingressos, mas a ficha de custos "
                  "soma %.2f (rode a conta de novo: a ficha mudou)"
                  % (url, ingressos, sum(pagos)))
        if quantos is not None and quantos != len(pagos):
            anota("%s: o bloco diz %d pontos pagos, mas a ficha de custos tem "
                  "%d linhas de ingresso com valor" % (url, quantos, len(pagos)))
    if not achou:
        print("   nenhuma pagina tem o bloco")


def confere_calculadora_x_ficha():
    """O total de cada cidade na calculadora bate com o da ficha de custos?

    Entrou em 26/10/2026: o Porto entrou na calculadora sem a taxa turística
    (a linha da ficha nao tem teto de noites, e o sincroniza.py so lia taxa
    com teto). A ficha dizia € 125,25 e a calculadora, € 113,25 - dois totais
    para a mesma viagem, sem erro em lugar nenhum. Compara o numero, nao o
    texto: "US$ 2.181,00" e "US$ 2.181" sao o mesmo total.
    """
    print()
    print("=== calculadora x ficha de custos: o total bate? ===")

    def numero(t):
        t = re.sub(r"[^\d,.]", "", t)
        return float(t.replace(".", "").replace(",", ".")) if t else None
    h = le(os.path.join(RAIZ, "calculadora", "index.html"))
    olhadas = 0
    for m in re.finditer(r'(?s)<div class="ficha-calc" data-cidade="([^"]+)".*?class="n tot-val">([^<]*)<', h):
        slug, calc = m.group(1), m.group(2)
        p = os.path.join(RAIZ, "destinos", slug, "quanto-custa", "index.html")
        if not os.path.isfile(p):
            continue
        f = re.search(r'class="n tot-val">([^<]*)<', le(p))
        if not f:
            continue
        olhadas += 1
        # Ficha que ganhou hospedagem com a nota velha "nao tem hospedagem" na
        # calculadora: aconteceu com Salvador, Madri e Miami em 26/10/2026.
        bloco = h[m.start():h.find('<div class="ficha-calc"', m.end())]
        rot = re.search(r'class="tot-rot">([^<]*)', le(p))
        if rot and "sem a hospedagem" not in rot.group(1) and re.search(r"n[aã]o tem hospedagem", bloco):
            anota("calculadora/index.html: %s tem hospedagem na ficha, e a nota da calculadora "
                  "ainda diz que nao tem (tire o SEM da PROSA e rode --refaz %s)" % (slug, slug))
        if numero(calc) != numero(f.group(1)):
            print("   %-16s calculadora %s  ficha %s  <<<" % (slug, calc, f.group(1)))
            anota("calculadora/index.html: %s soma %s, a ficha de custos publica %s "
                  "(rode _build/calculadora/sincroniza.py --refaz %s)" % (slug, calc, f.group(1), slug))
    print("   cidades conferidas: %d" % olhadas)


def confere_fila():
    """A fila da home ("Os proximos da fila") nao pode anunciar destino ja publicado.

    Entrou em 26/10/2026: o bloco ainda dizia "Proximos destinos: Paris,
    Granada, Foz do Iguacu, Gramado" um mes depois de tres deles estarem no
    ar. O nome publicado sai do DESTINOS do schema/gera.py, o mesmo que o
    /gratis/ usa, e so conta destino com pasta em disco.
    """
    print()
    print("=== fila da home: algum 'proximo' ja esta publicado? ===")
    h = le(os.path.join(RAIZ, "index.html"))
    m = re.search(r'(?s)<div class="breve">(.*?)</div>', h)
    if not m:
        print("   a home nao tem o bloco da fila")
        return
    fila = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r'<span class="bv">([^<]+)</span>', m.group(1))]
    s = le(os.path.join(RAIZ, "_build", "schema", "gera.py"))
    dm = re.search(r"(?s)^DESTINOS = \{(.*?)^\}", s, re.M)
    publicados = {nome.lower(): slug for slug, nome in re.findall(r'"([^"]+)":\s*"([^"]+)"', dm.group(1))
                  if os.path.isfile(os.path.join(RAIZ, "destinos", slug, "index.html"))}
    for nome in fila:
        slug = publicados.get(nome.lower())
        print("   %-22s %s" % (nome, ("JA PUBLICADO em /destinos/%s/ <<<" % slug) if slug else "na fila"))
        if slug:
            anota("index.html: a fila anuncia %s, que ja esta publicado em /destinos/%s/" % (nome, slug))


def main():
    real = pontos_reais()
    confere_contadores(real)
    confere_schema()
    confere_itemlist(real)
    confere_cartoes()
    confere_parceiros()
    confere_conta_fechada()
    confere_calculadora_x_ficha()
    confere_fila()
    print()
    if PROBLEMAS:
        print("!!! %d problema(s):" % len(PROBLEMAS))
        for x in PROBLEMAS:
            print("   " + x)
        return 1
    print("Nada divergente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
