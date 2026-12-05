# -*- coding: utf-8 -*-
"""Poe o bloco "Voce ja foi? Conte como foi" no fim de cada guia de destino.

Pedido do Allan em 05/12/2026. O leitor manda o relato (quando foi, quanto
pagou, o que mudou); NADA aparece no site sozinho. O envio chega por e-mail,
o Allan aprova, e o relato aprovado entra na pagina a mao, marcado como
relato de leitor.

COMO O ENVIO FUNCIONA
---------------------
Formulario comum, POST para o FormSubmit (formsubmit.co), que repassa ao
e-mail de contato do site - o mesmo endereco que ja esta publico em
/contato/, lido de la. E um servico de terceiro: esta declarado em
/privacidade/#formulario. Na primeira vez o FormSubmit manda um e-mail de
ativacao para esse endereco; enquanto ninguem clicar, nenhum relato chega.
O assets/js/relato.js so melhora o envio (sem sair da pagina); sem JS o
formulario funciona igual.

DOIS CONSENTIMENTOS, SEPARADOS (LGPD)
-------------------------------------
    publicar    obrigatorio: autoriza publicar o relato com o nome dado
    novidades   opcional, desmarcado: aceita receber e-mail de destino novo
O e-mail so entra na lista de novidades de quem marcou a segunda caixa.

O bloco fica entre <!-- relato:inicio --> e <!-- relato:fim -->, antes da
secao "Outros destinos" do guia. Idempotente.

Uso
---
    python _build/relato/instala.py            # so mostra
    python _build/relato/instala.py --aplica   # escreve
    python _build/relato/instala.py --remove --aplica
"""
import html as H
import io
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://viagemnalupa.com.br"
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

MARCADO = re.compile(r"<!-- relato:inicio -->.*?<!-- relato:fim -->\n?", re.S)
ANCORA = re.compile(r'<section class="bloco">\s*<div class="bloco-head"><span class="eyebrow">Outros destinos</span>')


def le(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def contato():
    m = re.search(r'mailto:([^"?]+)', le(os.path.join(RAIZ, "contato", "index.html")))
    if not m:
        sys.exit("PARADO: nao achei o e-mail de contato em /contato/")
    return m.group(1)


def bloco(slug, nome, email):
    campo = ('<label>%s\n      <input type="%s" name="%s" required maxlength="%d" autocomplete="%s"%s></label>')
    return (
        '<!-- relato:inicio -->\n'
        '<section class="bloco relato" id="relato">\n'
        '  <div class="bloco-head"><span class="eyebrow">Você já foi?</span><h2>Conte como foi a sua viagem</h2>'
        '<p>Quanto você pagou, o que estava fechado, o que mudou em relação ao que está escrito aqui. '
        '<b>Nada é publicado sozinho</b>: lemos cada relato, e o que entra nesta página entra marcado como relato '
        'de leitor, separado do que nós apuramos.</p></div>\n'
        '  <form class="relato-form" action="https://formsubmit.co/%s" method="POST" '
        'data-ajax="https://formsubmit.co/ajax/%s">\n'
        '    <input type="hidden" name="_subject" value="Relato de leitor: %s">\n'
        '    <input type="hidden" name="destino" value="%s">\n'
        '    <input type="hidden" name="_template" value="table">\n'
        '    <input type="hidden" name="_captcha" value="false">\n'
        '    <input type="hidden" name="_next" value="%s/destinos/%s/#relato">\n'
        '    <input type="text" name="_honey" tabindex="-1" autocomplete="off" hidden>\n'
        '    <div class="relato-linha">\n      %s\n      %s\n      %s\n    </div>\n'
        '    <label>Seu relato\n      <textarea name="relato" required minlength="30" maxlength="3000" rows="6" '
        'placeholder="O que você viu, quanto pagou, o que estava diferente do que está nesta página."></textarea>'
        '</label>\n'
        '    <label class="relato-cx"><input type="checkbox" name="publicar" value="sim" required> '
        '<span>Autorizo a publicação do relato nesta página, com o nome ou apelido acima. '
        '<b>O e-mail não é publicado.</b></span></label>\n'
        '    <label class="relato-cx"><input type="checkbox" name="novidades" value="sim"> '
        '<span>Quero receber um e-mail quando o site publicar um destino novo.</span></label>\n'
        '    <p class="relato-nota">O envio passa pelo FormSubmit, um serviço externo, até o nosso e-mail. '
        '<a href="/privacidade/#formulario">O que fazemos com esses dados</a>.</p>\n'
        '    <button class="btn" type="submit">Enviar relato</button>\n'
        '    <p class="relato-ok" role="status" aria-live="polite" hidden></p>\n'
        '  </form>\n'
        '</section>\n'
        '<script src="/assets/js/relato.js?v=0" defer></script>\n'
        '<!-- relato:fim -->\n'
        % (email, email, H.escape(nome, quote=True), slug, SITE, slug,
           campo % ("Nome ou apelido", "text", "nome", 60, "nickname", ""),
           campo % ("E-mail", "email", "email", 120, "email", ""),
           campo % ("Quando você foi", "text", "quando", 40, "off", ' placeholder="mês e ano"')))


def main():
    aplica, remove = "--aplica" in sys.argv, "--remove" in sys.argv
    email = contato()
    base = os.path.join(RAIZ, "destinos")
    n = falta = 0
    for slug in sorted(os.listdir(base)):
        p = os.path.join(base, slug, "index.html")
        if not os.path.isfile(p):
            continue
        h = le(p)
        # a versao do script e do cachebust: guarda a que esta no ar
        v = re.search(r'relato\.js\?v=(\w+)', h)
        limpo = MARCADO.sub("", h)
        if remove:
            novo = limpo
        else:
            m = ANCORA.search(limpo)
            t = re.search(r"<h1[^>]*>(.*?)</h1>", limpo, re.S)
            if not m or not t:
                print("  !! %s sem a secao 'Outros destinos' ou sem <h1> - pulado" % slug)
                falta += 1
                continue
            nome = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t.group(1))).strip()
            b = bloco(slug, nome, email)
            if v:
                b = b.replace("relato.js?v=0", "relato.js?v=" + v.group(1))
            novo = limpo[:m.start()] + b + limpo[m.start():]
        if novo != h:
            n += 1
            if aplica:
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(novo)
    print("guias %s: %d      sem ancora: %d      %s"
          % ("limpos" if remove else "com o bloco novo ou atualizado", n, falta,
             "escrito" if aplica else "nada alterado, rode com --aplica"))
    if falta:
        sys.exit(1)


if __name__ == "__main__":
    main()
