# -*- coding: utf-8 -*-
"""Cidade do Cabo: o trigesimo quarto destino, em seis pontos.

Mesmo molde do toquio/dados.py. Par 3 da fila de 15/11/2026, com Natal,
adiantado a pedido do Allan em 05/12/2026. Primeiro destino da regiao "africa".

O ACHADO PRINCIPAL: O ESTRANGEIRO PAGA ATE CINCO VEZES O PRECO DO MORADOR
--------------------------------------------------------------------------
Tabelas oficiais, lidas em 05/12/2026 (internacional / sul-africano):
    Cape Point     R592 / R115   5,1 vezes   (SANParks, 01/11/2026 a 31/10/2027)
    Boulders       R282 / R57    4,9 vezes   (idem)
    Kirstenbosch   R270 / R110   2,5 vezes   (SANBI, 2026-2027)
    Robben Island  R600 / R400   1,5 vez     (Robben Island Museum)
"The standard rate is automatically applied to all visitors at the gate."
O bondinho da Table Mountain cobra o mesmo de todos: R475 online, R530 na
bilheteria (01/07/2026 a 30/06/2027).

O SEGUNDO: NADA DISSO SE PAGA EM DINHEIRO
--------------------------------------------------------------------------
Cape Point e Boulders: "cash-free environment". Kirstenbosch: "Cash payments
are no longer accepted". Em Cape Point, "one payment per vehicle".

O QUE FICOU SEM RESPOSTA
--------------------------------------------------------------------------
    diaria media       nenhuma fonte oficial achada
    taxa de turismo    TOMSA, 1% voluntario: so fonte secundaria
    bondinho so online a partir de 15/12/2026: so imprensa (Time Out)
    MyCiTi             pagina de tarifas deu 404

Cambio: BCB, boletim de 23/10/2026, ZAR venda 0,3036.
Fontes em _build/cidade-do-cabo/fontes/. Apuracao de 5 de dezembro de 2026.
"""

APURACAO = "5 de dezembro de 2026"
APURACAO_CURTA = "5/dez/2026"

FLAG = '<span class="flag">%s</span> '
SEC = FLAG % "Só em fonte secundária"


def mapa(consulta):
    """Link para o Google Maps no padrao da casa."""
    import urllib.parse
    q = urllib.parse.quote(consulta)
    return ('<a class="mapa" href="https://www.google.com/maps/search/?api=1&query=%s"'
            ' target="_blank" rel="noopener" aria-label="Abrir %s no Google Maps">'
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
            '<path d="M12 21s7-5.5 7-11a7 7 0 1 0-14 0c0 5.5 7 11 7 11Z" stroke="currentColor"'
            ' stroke-width="1.8" stroke-linejoin="round"></path><circle cx="12" cy="10" r="2.5"'
            ' stroke="currentColor" stroke-width="1.8"></circle></svg><span>Ver no mapa</span></a>'
            % (q, consulta.split(",")[0]))


CABO = {
    "slug": "cidade-do-cabo",
    "nome": "Cidade do Cabo",
    "pais": "África do Sul",
    "regiao": "africa",
    "titulo": "Cidade do Cabo: 6 pontos com preço e horário verificados",
    "descricao": ("Preço, horário e fonte de 6 pontos da Cidade do Cabo: Table Mountain, Cape "
                  "Point, os pinguins de Boulders, Robben Island e Kirstenbosch — com o preço "
                  "de estrangeiro, que chega a cinco vezes o do morador."),
    "abertura": ("Seis pontos da Cidade do Cabo com preço, horário e fonte conferidos em 5 de "
                 "dezembro de 2026 — e uma coisa que muda a conta: <b>o estrangeiro paga até "
                 "cinco vezes o preço do sul-africano</b>. Em Cape Point, R 592 contra R 115; "
                 "nos pinguins de Boulders, R 282 contra R 57. <b>E quase nada se paga em "
                 "dinheiro</b>: os parques e o jardim botânico só aceitam cartão. Os preços "
                 "estão em rand, com o valor em real ao lado."),
    "busca": ("cidade do cabo cape town africa do sul south africa rand table mountain "
              "bondinho cableway cape point cabo da boa esperanca boulders pinguins robben "
              "island mandela kirstenbosch jardim botanico sanparks"),
    "grupos": [
        {"id": "g1", "titulo": "A montanha e a península",
         "intro": ("O bondinho que custa menos comprado online, e os dois portões do parque "
                   "nacional onde o estrangeiro paga cinco vezes o preço do morador.")},
        {"id": "g2", "titulo": "A ilha e o jardim",
         "intro": ("A prisão de Mandela, com barco e horário marcado, e o jardim botânico que "
                   "não aceita dinheiro.")},
        {"id": "g3", "titulo": "Dormir",
         "intro": "A hospedagem, sem diária oficial, e a taxa de 1% que pode vir na conta."},
    ],
    "pontos": [
        {
            "id": "table-mountain",
            "foto": {"arq": "cidade-do-cabo/table-mountain.webp",
                     "alt": "O paredão de pedra da Table Mountain visto da encosta, com o topo plano contra o céu",
                     "cred": "Netha Hussain · CC0 · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Table Mountain, de bondinho",
            "tag": "Bondinho",
            "preco_val": "R 475",
            "preco_nota": "cerca de R$ 144, ida e volta, online; na bilheteria, R 530",
            "campos": [
                ("Valor do bilhete",
                 "Fonte: página de preços do site oficial do Table Mountain Aerial Cableway "
                 "(tablemountain.net), consultada em 5/dez/2026. Tabela de <b>1º/jul/2026 a "
                 "30/jun/2027</b>.<br>"
                 "<b>Adulto, ida e volta, online: R 475</b>, cerca de R$ 144,21. Só ida: "
                 "R 300.<br>"
                 "<b>Na bilheteria: R 530</b> a ida e volta, R 330 a ida — R 55 a mais.<br>"
                 "Criança de 4 a 17 anos: R 230 online, R 270 na bilheteria. <b>Menor de 4 "
                 "não paga.</b> Estudante com carteira, só na bilheteria: R 320. Fast Track, "
                 "que fura a fila: R 1.200."),
                ("Só online a partir de 15 de dezembro",
                 SEC +
                 "a partir de 15/dez/2026, todo bilhete, comum ou Fast Track, tem de ser "
                 "comprado online antes de chegar (Time Out Cape Town, 26/nov/2026). A página "
                 "oficial ainda mostrava o preço de bilheteria no dia da consulta."),
                ("O vento manda",
                 "<i>“The Cableway operates weather permitting”</i>: fecha com vento e "
                 "neblina. <b>O bilhete vale 7 dias</b> e só é válido se comprado pela "
                 "Webtickets, a bilheteria oficial. Não marque a montanha para o último "
                 "dia."),
                ("Onde fica",
                 mapa("Table Mountain Aerial Cableway, Cape Town")),
            ],
        },
        {
            "id": "cape-point",
            "foto": {"arq": "cidade-do-cabo/cape-point.webp",
                     "alt": "Pedras claras e ondas quebrando na costa do Cabo da Boa Esperança",
                     "cred": "Dietmar Rabich · CC BY-SA 4.0 · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Cape Point e o Cabo da Boa Esperança",
            "tag": "Parque nacional",
            "preco_val": "R 592",
            "preco_nota": "cerca de R$ 180; o sul-africano paga R 115",
            "campos": [
                ("Valor da entrada",
                 "Fonte: página de tarifas do Table Mountain National Park no site da "
                 "<b>SANParks</b>, o órgão dos parques nacionais (sanparks.org), consultada "
                 "em 5/dez/2026. Tabela de <b>1º/nov/2026 a 31/out/2027</b>.<br>"
                 "<b>Estrangeiro: R 592 o adulto</b>, cerca de R$ 179,73; R 288 a criança de "
                 "2 a 11 anos.<br>"
                 "<b>Sul-africano: R 115.</b> Cidadão de país da África Austral (SADC): "
                 "R 242. <b>O brasileiro paga 5,1 vezes o preço do morador.</b>"),
                ("Como se paga",
                 "<b>Só cartão</b>, de débito ou crédito: o portão não aceita dinheiro. "
                 "<b>Um pagamento por veículo</b> — a página: <i>“no individual payments per "
                 "person are accepted”</i>. A tarifa de estrangeiro é a aplicada por padrão a "
                 "todo visitante."),
                ("Onde fica",
                 mapa("Cape Point, Table Mountain National Park, South Africa")),
            ],
        },
        {
            "id": "boulders",
            "foto": {"arq": "cidade-do-cabo/boulders.webp",
                     "alt": "Dezenas de pinguins na areia branca de Boulders, entre rochas arredondadas e o mar verde",
                     "cred": "Casey Allen westbeach013 · CC0 · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Boulders, a praia dos pinguins",
            "tag": "Parque nacional",
            "preco_val": "R 282",
            "preco_nota": "cerca de R$ 86; o sul-africano paga R 57",
            "campos": [
                ("Valor da entrada",
                 "Fonte: a mesma página da <b>SANParks</b>, consultada em 5/dez/2026. Tabela "
                 "de 1º/nov/2026 a 31/out/2027.<br>"
                 "<b>Estrangeiro: R 282 o adulto</b>, cerca de R$ 85,62; R 138 a criança de 2 "
                 "a 11 anos.<br>"
                 "<b>Sul-africano: R 57.</b> SADC: R 118. <b>Quase cinco vezes.</b>"),
                ("Como se paga",
                 "<b>Só cartão</b>: o portão de Boulders não aceita dinheiro."),
                ("Onde fica",
                 mapa("Boulders Beach Penguin Colony, Simon's Town, South Africa")),
            ],
        },
        {
            "id": "robben-island",
            "foto": {"arq": "cidade-do-cabo/robben-island.webp",
                     "alt": "Robben Island, uma ilha baixa no meio da baía, vista do alto com a costa em primeiro plano",
                     "cred": "M J Hurter · CC0 · via Wikimedia Commons · recortada"},
            "grupo": "g2",
            "nome": "Robben Island",
            "tag": "Museu",
            "preco_val": "R 600",
            "preco_nota": "cerca de R$ 182, com o barco; o sul-africano paga R 400",
            "campos": [
                ("Valor da visita",
                 "Fonte: página de tipos de visita do site oficial do Robben Island Museum "
                 "(robben-island.org.za), consultada em 5/dez/2026.<br>"
                 "<b>Estrangeiro: R 600 o adulto</b>, cerca de R$ 182,16; R 310 o menor de "
                 "18.<br>"
                 "<b>Sul-africano: R 400</b> e R 210."),
                ("Horários e duração",
                 "<b>Todos os dias, às 9h, 11h, 13h e 15h</b>, de 1º de setembro a 30 de "
                 "abril; de maio a agosto, sem a saída das 15h. Conforme o tempo e a "
                 "procura.<br>"
                 "<b>A visita leva 3 horas e meia</b>, com o barco de ida e volta, que sai do "
                 "Nelson Mandela Gateway, no V&amp;A Waterfront."),
                ("Onde fica",
                 mapa("Nelson Mandela Gateway to Robben Island, V&A Waterfront, Cape Town")),
            ],
        },
        {
            "id": "kirstenbosch",
            "foto": {"arq": "cidade-do-cabo/kirstenbosch.webp",
                     "alt": "Canteiros de plantas nativas no Jardim Botânico de Kirstenbosch, com a encosta coberta de mata ao fundo",
                     "cred": "Andrew massyn · Public domain · via Wikimedia Commons · recortada"},
            "grupo": "g2",
            "nome": "Jardim Botânico de Kirstenbosch",
            "tag": "Jardim botânico",
            "preco_val": "R 270",
            "preco_nota": "cerca de R$ 82; o morador paga R 110; não aceita dinheiro",
            "campos": [
                ("Valor da entrada",
                 "Fonte: página de informações de Kirstenbosch no site da <b>SANBI</b>, o "
                 "instituto nacional de biodiversidade (sanbi.org), consultada em 5/dez/2026. "
                 "Tarifas de 2026-2027.<br>"
                 "<b>Adulto de fora da África: R 270</b>, cerca de R$ 81,97.<br>"
                 "<b>Morador da África do Sul e da SADC: R 110.</b> Outros africanos: "
                 "R 150.<br>"
                 "Criança de 6 a 17 anos: R 40, de qualquer país. <b>Menor de 6 não "
                 "paga.</b><br>"
                 "<b>Não aceita dinheiro</b> — <i>“Cash payments are no longer "
                 "accepted”</i>."),
                ("Dias e horários",
                 "<b>Todos os dias.</b> Das 8h às 19h de setembro a março; das 8h às 18h de "
                 "abril a agosto."),
                ("Onde fica",
                 mapa("Kirstenbosch National Botanical Garden, Cape Town")),
            ],
        },
        {
            "id": "hospedagem",
            "grupo": "g3",
            "nome": "Hospedagem",
            "tag": "Conta, não lugar",
            "preco_val": "sem dado oficial",
            "preco_nota": "não achamos diária média oficial",
            "campos": [
                ("Por que não há diária nesta ficha",
                 FLAG % "Lacuna declarada" +
                 "<b>Não achamos diária média oficial da Cidade do Cabo.</b> <b>A regra desta "
                 "casa é não estimar.</b> A ficha de custos mostra o total sem a hospedagem, "
                 "e diz isso no rótulo."),
                ("A taxa de 1% na conta",
                 SEC +
                 "hotéis sul-africanos podem acrescentar à diária <b>1% de taxa de turismo "
                 "(TOMSA)</b>, que financia a promoção do país. Segundo fontes do setor, "
                 "<b>é voluntária</b>: nem todo hotel cobra. Não lemos a página oficial.<br>"
                 "Nas reservas feitas com a SANParks há outro 1%, este em fonte oficial: "
                 "<i>“A community fund of 1% will be added”</i>."),
            ],
        },
    ],
}

DESTINOS = [CABO]
