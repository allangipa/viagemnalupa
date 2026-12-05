# -*- coding: utf-8 -*-
"""O bloco "As respostas mais procuradas" na home e o indice /respostas/.

As paginas de uma pergunta so (Cristo, Pena, o que fecha cada dia,
descontos, aeroporto...) so eram alcancadas a partir do guia de cada
cidade, a dois cliques da raiz. Este bloco as poe a um clique.

DESDE 05/12/2026 SAO DUAS SAIDAS. Com 89 paginas, o bloco da home tinha
virado uma parede de botoes - varias telas de rolagem no celular. Agora:

  - a HOME mostra so uma linha de destaques (DESTAQUES, abaixo, escolhidos
    a mao pelo que o Search Console e o autocompletar mostram), os atalhos
    por tema com a contagem e o link para o indice;
  - /respostas/ lista TODAS, por cidade, cada cidade num <details> que abre
    ao toque. Os filtros por tema sao links de ancora (#ingressos, #taxas,
    #metro, #outras) que um script pequeno le; sem JavaScript a pagina
    continua inteira, so sem filtro.

NADA DA LISTA E ESCRITO A MAO: ela sai do disco. Pagina de cluster e toda
destinos/<cidade>/<pasta>/index.html que nao seja quanto-custa nem
roteiro-N-dias. O rotulo e o ultimo item das migalhas da propria pagina
("Cristo Redentor", "O que fecha cada dia"); a ordem e a do sitemap.xml;
o nome da cidade vem do DESTINOS do schema/gera.py, como no /gratis/.
Cidade nova com cluster entra sozinha na proxima rodada. O TEMA sai do
nome da pasta (TAXAS, OUTRAS, metro; o resto e ingresso).

O bloco fica entre <!-- cluster:inicio --> e <!-- cluster:fim -->, logo
depois do cartao de /gratis/. Idempotente. A cabeca e o rodape de
/respostas/ sao emprestados do sobre/, como no gratis.py e no taxas.py.

Uso
---
    python _build/cluster/home.py            # so mostra
    python _build/cluster/home.py --aplica   # escreve
"""
import html as H
import io
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comum as C  # noqa: E402
from comum import le, escreve, limpa, RAIZ, SITE  # noqa: E402

if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INI, FIM = "<!-- cluster:inicio -->", "<!-- cluster:fim -->"
FORA = re.compile(r"^(quanto-custa|roteiro-\d+-dias)$")

# O tema de cada pagina, pelo nome da pasta. O que nao esta aqui e ingresso.
TAXAS = {"taxa-de-turismo", "tpa", "tca", "taxas-2026"}
OUTRAS = {"o-que-fecha-cada-dia", "descontos", "quando-ir", "aeroporto", "onde-ficar",
          "lado-brasileiro-ou-argentino", "preco-para-estrangeiro"}
TEMAS = [("ingressos", "Ingressos"), ("taxas", "Taxas de turismo"), ("metro", "Metrô"), ("outras", "Outras")]

# A linha de destaques da home: (slug, pasta, rotulo). Escolha a mao, pelo
# levantamento de 05/12/2026 (docs/buscas-2026-12-05.md). Pagina que sumir
# do disco para o gerador.
DESTAQUES = [
    ("rio-de-janeiro", "cristo-redentor", "Cristo Redentor"),
    ("rio-de-janeiro", "aeroporto", "Aeroporto do Rio"),
    ("lisboa", "o-que-fecha-cada-dia", "Lisboa: o que fecha cada dia"),
    ("granada", "alhambra", "Alhambra"),
    ("barcelona", "sagrada-familia", "Sagrada Família"),
    ("roma", "coliseu", "Coliseu"),
    ("paris", "torre-eiffel", "Torre Eiffel"),
    ("foz-do-iguacu", "cataratas", "Cataratas do Iguaçu"),
    ("fernando-de-noronha", "tpa", "Taxa de Noronha"),
    ("machu-picchu", "entrada", "Entrada de Machu Picchu"),
]


def tema_de(pasta):
    if pasta in TAXAS:
        return "taxas"
    if pasta == "metro":
        return "metro"
    if pasta in OUTRAS:
        return "outras"
    return "ingressos"


def nomes_dos_destinos():
    s = le(os.path.join(RAIZ, "_build", "schema", "gera.py"))
    m = re.search(r"(?s)^DESTINOS = \{(.*?)^\}", s, re.M)
    return dict(re.findall(r'"([^"]+)":\s*"([^"]+)"', m.group(1)))


def paginas_de_cluster():
    """{slug: [(pasta, rotulo)]}, na ordem do sitemap."""
    mapa = le(os.path.join(RAIZ, "sitemap.xml"))
    ordem = re.findall(r"<loc>%s/destinos/([^/<]+)/([^/<]+)/</loc>" % re.escape(SITE), mapa)
    saida = {}
    for slug, pasta in ordem:
        if FORA.match(pasta):
            continue
        arq = os.path.join(RAIZ, "destinos", slug, pasta, "index.html")
        if not os.path.isfile(arq):
            continue
        mig = re.search(r'<p class="migalhas">(.*?)</p>', le(arq), re.S)
        rotulo = limpa(mig.group(1).split("›")[-1]) if mig else ""
        if not rotulo:
            sys.exit("PARADO: %s sem migalhas para dar o rotulo" % arq)
        saida.setdefault(slug, []).append((pasta, rotulo))
    # pagina de cluster que existe em disco mas nao esta no sitemap: avisa
    for slug in os.listdir(os.path.join(RAIZ, "destinos")):
        d = os.path.join(RAIZ, "destinos", slug)
        if not os.path.isdir(d):
            continue
        for pasta in os.listdir(d):
            if os.path.isfile(os.path.join(d, pasta, "index.html")) and not FORA.match(pasta) \
                    and pasta not in [p for p, _ in saida.get(slug, [])]:
                print("   AVISO: destinos/%s/%s/ fora do sitemap - nao entra no bloco" % (slug, pasta))
    return saida


def contagem(cluster):
    c = dict((t, 0) for t, _ in TEMAS)
    for itens in cluster.values():
        for pasta, _ in itens:
            c[tema_de(pasta)] += 1
    return c


def cruzadas(base):
    todas = [(p, r) for p, r in (("comparar", "Comparar os destinos"), ("gratis", "Pontos grátis"),
                                   ("taxas", "Taxas de turismo"))
             if os.path.isfile(os.path.join(RAIZ, p, "index.html"))]
    if not todas:
        return ""
    return ('  <nav class="calc-cidades" aria-label="Páginas de todos os destinos"><span class="cc-rot">'
            'Todos os destinos</span>%s</nav>'
            % "".join('<a class="cc" href="%s%s/">%s</a>' % (base, p, r) for p, r in todas))


def bloco(cluster, nomes):
    n = sum(len(v) for v in cluster.values())
    cont = contagem(cluster)
    for slug, pasta, _ in DESTAQUES:
        if pasta not in [p for p, _ in cluster.get(slug, [])]:
            sys.exit("PARADO: o destaque %s/%s nao existe mais; tire-o de DESTAQUES" % (slug, pasta))
    destaques = "".join('<a class="cc" href="./destinos/%s/%s/">%s</a>' % (s, p, H.escape(r)) for s, p, r in DESTAQUES)
    temas = "".join('<a class="cc" href="./respostas/#%s">%s · %d</a>' % (t, H.escape(r), cont[t])
                    for t, r in TEMAS if cont[t])
    linhas = [
        '  <nav class="calc-cidades" aria-label="As mais procuradas"><span class="cc-rot">Mais procuradas</span>%s</nav>'
        % destaques,
        '  <nav class="calc-cidades" aria-label="Respostas por tema"><span class="cc-rot">Por tema</span>%s'
        '<a class="cc atual" href="./respostas/">Todas as %d, por cidade</a></nav>' % (temas, n),
    ]
    x = cruzadas("./")
    if x:
        linhas.append(x)
    return ('%s\n<section class="bloco" id="respostas">\n  <div class="bloco-head">\n'
            '    <span class="eyebrow">Uma pergunta, uma página</span>\n'
            '    <h2>As respostas mais procuradas</h2>\n'
            '    <p>%d páginas que respondem uma pergunta só — o ingresso, a taxa, o metrô, o que fecha em cada '
            'dia —, com o número, a fonte e a data, em %d cidades.</p>\n  </div>\n%s\n'
            '</section>\n%s' % (INI, n, len(cluster), "\n".join(linhas), FIM))


SCRIPT = """<script>
(function(){
  var temas=%s, links=document.querySelectorAll('.resp-cid a.cc[data-tema]'),
      cids=document.querySelectorAll('details.resp-cid'), bts=document.querySelectorAll('.resp-filtros a.cc');
  function aplica(){
    var t=(location.hash||'').slice(1); if(temas.indexOf(t)<0) t='';
    for(var i=0;i<links.length;i++) links[i].hidden=!!t&&links[i].getAttribute('data-tema')!==t;
    for(var j=0;j<cids.length;j++){
      var v=cids[j].querySelectorAll('a.cc[data-tema]:not([hidden])').length;
      cids[j].hidden=!v; if(t) cids[j].open=true;
      var c=cids[j].querySelector('.resp-n'); if(c) c.textContent=v+(v===1?' página':' páginas');
    }
    for(var k=0;k<bts.length;k++){
      var at=bts[k].getAttribute('href')==='#'+(t||'todas');
      bts[k].classList.toggle('atual',at); if(at) bts[k].setAttribute('aria-current','true'); else bts[k].removeAttribute('aria-current');
    }
  }
  window.addEventListener('hashchange',aplica); aplica();
})();
</script>
"""


def pagina(cluster, nomes):
    n = sum(len(v) for v in cluster.values())
    cont = contagem(cluster)
    titulo = "Todas as respostas: ingresso, taxa e metrô, cidade por cidade"
    descricao = ("%d páginas que respondem uma pergunta só, em %d cidades: quanto custa o ingresso, se tem taxa de "
                 "turismo, quanto custa o metrô, o que fecha em cada dia. Cada uma com o número, a fonte e a data."
                 % (n, len(cluster)))
    url = SITE + "/respostas/"
    s = le(os.path.join(RAIZ, "sobre", "index.html"))
    cabeca, pe = s[:s.find('<main id="conteudo">')], s[s.find("</main>"):]
    cabeca = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", cabeca, flags=re.S)
    cabeca = cabeca.replace(' aria-current="page"', "")
    for pad, novo in (
            (r"<title>.*?</title>", "<title>%s — Viagem na Lupa</title>" % H.escape(titulo)),
            (r'<meta name="description" content="[^"]*">',
             '<meta name="description" content="%s">' % H.escape(descricao, quote=True)),
            (r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url),
            (r'<meta property="og:title" content="[^"]*">',
             '<meta property="og:title" content="%s — Viagem na Lupa">' % H.escape(titulo, quote=True)),
            (r'<meta property="og:description" content="[^"]*">',
             '<meta property="og:description" content="%s">' % H.escape(descricao, quote=True)),
            (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url)):
        cabeca, k = re.subn(pad, lambda m: novo, cabeca, count=1, flags=re.S)
        if k != 1:
            sys.exit("PARADO: a cabeca do sobre/ mudou (%s)" % pad[:30])
    migalhas = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Respostas", "item": url}]}
    cabeca = cabeca.replace("</head>", '<script type="application/ld+json">%s</script>\n</head>'
                            % json.dumps(migalhas, ensure_ascii=False, separators=(",", ":")), 1)

    filtros = '<a class="cc atual" href="#todas">Todas · %d</a>' % n + "".join(
        '<a class="cc" href="#%s">%s · %d</a>' % (t, H.escape(r), cont[t]) for t, r in TEMAS if cont[t])
    cidades = []
    import unicodedata
    for slug in sorted(cluster, key=lambda x: unicodedata.normalize("NFD", nomes[x].lower())):
        itens = cluster[slug]
        links = "".join('<a class="cc" data-tema="%s" href="../destinos/%s/%s/">%s</a>'
                        % (tema_de(p), slug, p, H.escape(r)) for p, r in itens)
        cidades.append(
            '<details class="resp-cid" id="%s"><summary><h2>%s</h2><span class="resp-n">%d %s</span></summary>\n'
            '  <nav class="calc-cidades" aria-label="Respostas de %s">%s</nav>\n'
            '  <p class="resp-mais"><a href="../destinos/%s/">Guia</a> · <a href="../destinos/%s/quanto-custa/">'
            'Quanto custa</a></p>\n</details>'
            % (slug, H.escape(nomes[slug]), len(itens), "página" if len(itens) == 1 else "páginas",
               H.escape(nomes[slug]), links, slug, slug))
    partes = [
        '<main id="conteudo">\n<div class="faixa"><div class="wrap wrap-estreito">\n',
        '<p class="migalhas"><a href="../">Início</a> › Respostas</p>\n',
        '<div class="hero">\n  <h1>%s</h1>\n' % H.escape(titulo),
        '  <p>%d páginas que respondem uma pergunta só, em %d cidades. Toque na cidade para abrir, ou filtre pelo '
        'tema.</p>\n%s</div>\n</div></div>\n\n' % (n, len(cluster), C.assinatura().replace(C.SOBE, "../")),
        '<div class="wrap wrap-estreito">\n',
        '<section class="bloco" id="lista">\n'
        '  <nav class="calc-cidades resp-filtros" aria-label="Filtrar por tema"><span class="cc-rot">Tema</span>%s</nav>\n'
        '%s\n</section>\n\n' % (filtros, "\n".join(cidades)),
        '<section class="bloco">\n%s\n</section>\n' % cruzadas("../"),
        '</div>\n',
        SCRIPT % json.dumps([t for t, _ in TEMAS]),
    ]
    return cabeca + "".join(partes) + pe


def main(aplica):
    nomes = nomes_dos_destinos()
    cluster = paginas_de_cluster()
    if not cluster:
        print("   nenhuma pagina de cluster no sitemap")
        return
    novo = bloco(cluster, nomes)
    home = os.path.join(RAIZ, "index.html")
    h = le(home)
    if INI in h:
        h2 = re.sub(r"(?s)%s.*?%s" % (re.escape(INI), re.escape(FIM)), lambda m: novo, h, count=1)
    else:
        m = re.search(r'(?s)<section class="bloco">\s*<div class="destaque">.*?href="\./gratis/".*?</section>\n', h)
        if not m:
            sys.exit("PARADO: nao achei o cartao de /gratis/ na home para encaixar o bloco")
        h2 = h[:m.end()] + "\n" + novo + "\n" + h[m.end():]
    for slug, itens in cluster.items():
        print("   %-16s %d paginas: %s" % (slug, len(itens), ", ".join(r for _, r in itens)))
    if h2 == h:
        print("   home: ja igual")
    else:
        print("   home: %s" % ("escrito" if aplica else "SO MOSTRANDO"))
        if aplica:
            escreve(home, h2)
    # o indice /respostas/. Compara sem o que a cadeia poe depois (cachebust, schema do editor...):
    # se a lista de links nao mudou, nao reescreve, para nao desfazer o pos-processamento.
    alvo = os.path.join(RAIZ, "respostas", "index.html")
    pg = pagina(cluster, nomes)
    miolo = lambda t: re.search(r'(?s)<main id="conteudo">.*?</main>|<main id="conteudo">.*', t).group(0)
    def so_lista(t):
        return re.findall(r'<a class="cc"[^>]*>.*?</a>|<h1>.*?</h1>|<h2>.*?</h2>', miolo(t))
    mudou = (not os.path.isfile(alvo)) or so_lista(le(alvo)) != so_lista(pg)
    print("   /respostas/: %d paginas em %d cidades   %s"
          % (sum(len(v) for v in cluster.values()), len(cluster),
             "escrito" if (aplica and mudou) else ("ja igual" if not mudou else "SO MOSTRANDO")))
    if aplica and mudou:
        os.makedirs(os.path.dirname(alvo), exist_ok=True)
        escreve(alvo, pg)


if __name__ == "__main__":
    main("--aplica" in sys.argv)
