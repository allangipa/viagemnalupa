# -*- coding: utf-8 -*-
"""Natal: o trigesimo terceiro destino, em sete pontos.

Mesmo molde do porto-de-galinhas/dados.py. Par 3 da fila de 15/11/2026, com
Cidade do Cabo, adiantado a pedido do Allan em 05/12/2026.

O ACHADO PRINCIPAL: O ONIBUS DE NATAL E DE GRACA AOS DOMINGOS
--------------------------------------------------------------------------
Lei no 8.089/2026 e Decreto no 13.713/2026: gratuidade integral aos domingos
desde 26/04/2026, "desde que utilizem os cartoes do sistema de bilhetagem
eletronica". Nos outros dias, R$ 5,20 desde 29/03/2026 (imprensa).

O SEGUNDO: O PARQUE DAS DUNAS CUSTA R$ 1,00
--------------------------------------------------------------------------
Idema, 02/06/2026. O Cajueiro de Pirangi, R$ 10,00, na mesma pagina.

O TERCEIRO: O BUGGY NAO TEM TABELA OFICIAL
--------------------------------------------------------------------------
So agencias: R$ 180 a R$ 200 por pessoa no compartilhado, R$ 828 por buggy
no privativo, e balsa e dunas (R$ 60 cada) por fora. Fora do total.

O QUE FICOU SEM RESPOSTA
--------------------------------------------------------------------------
    forte dos reis magos   so pela imprensa (portaria de 25/01/2025)
    buggy                  sem tabela oficial
    diaria media           a ABIH-RN publica ocupacao, nao diaria
    taxa de turismo        nao achamos; o Fumtur e fundo, nao taxa

Fontes em _build/natal/fontes/. Apuracao de 5 de dezembro de 2026.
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


NATAL = {
    "slug": "natal",
    "nome": "Natal",
    "pais": "Brasil",
    "regiao": "brasil",
    "titulo": "Natal: 7 pontos com preço e horário verificados",
    "descricao": ("Preço, horário e fonte de 7 pontos de Natal, com o ônibus que é de graça aos "
                  "domingos, o Parque das Dunas a R$ 1,00 e o buggy de Genipabu, que não tem "
                  "tabela oficial."),
    "abertura": ("Sete pontos de Natal com preço, horário e fonte conferidos em 5 de dezembro "
                 "de 2026 — e duas coisas que os guias não dizem: <b>o ônibus de Natal é de "
                 "graça aos domingos desde 26 de abril de 2026</b>, para quem usa o cartão "
                 "eletrônico, e <b>o passeio de buggy em Genipabu não tem tabela oficial</b>: "
                 "as agências cobram de R$ 180 por pessoa a R$ 828 por buggy, com balsa e "
                 "entrada nas dunas por fora."),
    "busca": ("natal rio grande do norte rn brasil ponta negra morro do careca genipabu buggy "
              "dunas parque das dunas bosque dos namorados cajueiro de pirangi forte dos reis "
              "magos fortaleza onibus domingo gratis pipa"),
    "grupos": [
        {"id": "g1", "titulo": "Com preço publicado",
         "intro": ("O parque de R$ 1,00, o cajueiro de R$ 10,00 e o forte que não cobra de "
                   "quem mora em Natal.")},
        {"id": "g2", "titulo": "A praia e as dunas",
         "intro": ("O morro que só se vê de baixo, e o passeio que todo mundo faz sem tabela "
                   "oficial.")},
        {"id": "g3", "titulo": "Andar e dormir",
         "intro": ("O ônibus que não cobra aos domingos, e a hospedagem, que não tem diária "
                   "oficial.")},
    ],
    "pontos": [
        {
            "id": "parque-das-dunas",
            "foto": {"arq": "natal/parque-das-dunas.webp",
                     "alt": "Uma trilha de terra entre árvores e cipós no Parque das Dunas",
                     "cred": "thimhz from Brasil · CC BY-SA 2.0 · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Parque das Dunas (Bosque dos Namorados)",
            "tag": "Parque estadual",
            "preco_val": "R$ 1,00",
            "preco_nota": "das 7h30 às 17h; fecha na segunda, segundo a imprensa",
            "campos": [
                ("Valor da entrada",
                 "Fonte: <b>Idema</b>, o órgão do governo do estado que administra o parque, "
                 "em nota de 2/jun/2026 (idema.rn.gov.br), consultada em 5/dez/2026.<br>"
                 "<b>Entrada: R$ 1,00.</b>"),
                ("Dias e horários",
                 "<b>Das 7h30 às 17h</b>, pela nota do Idema.<br>" +
                 SEC +
                 "terça a domingo, inclusive feriados; <b>fecha na segunda para "
                 "manutenção</b> (Tribuna do Norte). Em 30/out/2026, três trilhas estavam "
                 "fechadas — Perobinha, Peroba e Ubaia Doce (Agora RN). Pergunte na entrada "
                 "quais estão abertas."),
                ("Onde fica",
                 mapa("Parque das Dunas, Bosque dos Namorados, Natal, RN")),
            ],
        },
        {
            "id": "cajueiro-de-pirangi",
            "foto": {"arq": "natal/cajueiro-de-pirangi.webp",
                     "alt": "A copa do Cajueiro de Pirangi vista de cima, um tapete verde contínuo até as casas ao fundo",
                     "cred": "MTur Destinos · Public domain · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Cajueiro de Pirangi",
            "tag": "Monumento natural",
            "preco_val": "R$ 10,00",
            "preco_nota": "meia para 7 a 12 anos, estudante, professor e idoso",
            "campos": [
                ("Valor da entrada",
                 "Fonte: <b>Idema</b>, nota de 2/jun/2026 (idema.rn.gov.br), consultada em "
                 "5/dez/2026.<br>"
                 "<b>Entrada: R$ 10,00.</b> Pagam meia crianças de 7 a 12 anos, estudantes, "
                 "professores e idosos, com documento.<br>" +
                 SEC +
                 "o pagamento é só eletrônico, por Pix ou cartão, segundo a imprensa."),
                ("Dias e horários",
                 "<b>Das 8h às 17h30</b>, pela nota do Idema. Fica em Parnamirim, na praia de "
                 "Pirangi do Norte, a caminho do litoral sul."),
                ("Onde fica",
                 mapa("Cajueiro de Pirangi, Parnamirim, RN")),
            ],
        },
        {
            "id": "forte-dos-reis-magos",
            "foto": {"arq": "natal/forte-dos-reis-magos.webp",
                     "alt": "A muralha branca do Forte dos Reis Magos, vista do mar, sob céu azul",
                     "cred": "Alexanderps · Public domain · via Wikimedia Commons · recortada"},
            "grupo": "g1",
            "nome": "Forte dos Reis Magos",
            "tag": "Fortaleza",
            "preco_val": "R$ 10",
            "preco_nota": "morador de Natal não paga; fecha na segunda",
            "campos": [
                ("Valor da entrada",
                 FLAG % "Tarifa oficial noticiada pela imprensa" +
                 "<b>R$ 10 desde 1º de fevereiro de 2025</b>, por portaria publicada no "
                 "Diário Oficial do Estado em 25/jan/2025; antes, R$ 5 (Agora RN, "
                 "27/jan/2025). Não lemos a portaria nem página oficial da Fundação José "
                 "Augusto, que administra o forte.<br>"
                 "<b>Morador de Natal não paga</b>, com comprovante de residência. Meia para "
                 "estudante, professor, idoso a partir de 60 e pessoa com deficiência."),
                ("Dias e horários",
                 "<b>Terça a domingo, das 8h às 16h</b>, segundo a mesma reportagem. "
                 "<b>Fecha na segunda.</b>"),
                ("Onde fica",
                 mapa("Fortaleza dos Reis Magos, Natal, RN")),
            ],
        },
        {
            "id": "morro-do-careca",
            "foto": {"arq": "natal/morro-do-careca.webp",
                     "alt": "O Morro do Careca, uma duna de areia clara entre a mata, sobre a praia de Ponta Negra",
                     "cred": "Luiz Antonio Mendes · CC BY-SA 2.0 · via Wikimedia Commons · recortada"},
            "grupo": "g2",
            "nome": "Morro do Careca",
            "tag": "Regra",
            "preco_val": "grátis",
            "preco_nota": "só de baixo: subir na duna é proibido",
            "campos": [
                ("O que não pode",
                 SEC +
                 "<b>subir no Morro do Careca é proibido</b>: a duna é área de preservação "
                 "desde 1997, e a subida é infração ambiental, sujeita a multa pelo art. 73 "
                 "do Decreto Federal 6.514/2008 (Agora RN). A cerca foi reinstalada a partir "
                 "de julho de 2025; em abril de 2026, um grupo filmado no topo reabriu a "
                 "discussão sobre a fiscalização.<br>"
                 "<b>Não achamos o valor da multa.</b>"),
                ("O que pode",
                 "Ver da areia da praia de Ponta Negra, que é pública e não cobra."),
                ("Onde fica",
                 mapa("Morro do Careca, Ponta Negra, Natal, RN")),
            ],
        },
        {
            "id": "buggy-genipabu",
            "foto": {"arq": "natal/buggy-genipabu.webp",
                     "alt": "Três buggies sobre a areia das dunas de Genipabu, com o mar ao fundo",
                     "cred": "Jjunoo · CC BY-SA 4.0 · via Wikimedia Commons · recortada"},
            "grupo": "g2",
            "nome": "Buggy em Genipabu e no litoral norte",
            "tag": "Passeio",
            "preco_val": "sem tabela oficial",
            "preco_nota": "agências: de R$ 180 por pessoa a R$ 828 por buggy",
            "campos": [
                ("O preço que ninguém publica",
                 SEC +
                 "<b>não achamos tabela oficial do passeio de buggy</b> — nem da Secretaria "
                 "de Turismo do estado, nem de sindicato de bugueiros. O que existe são "
                 "preços de agência, que divergem: <b>a partir de R$ 180 e R$ 200 por "
                 "pessoa</b> no buggy compartilhado; <b>R$ 828 por buggy</b>, de até quatro "
                 "pessoas, no privativo — <b>R$ 880 de 18/dez/2026 a 31/jan/2027</b>. Fora do "
                 "total da ficha de custos."),
                ("O que vem por fora",
                 SEC +
                 "uma agência avisa que <b>a balsa e a entrada nas dunas custam R$ 60 "
                 "cada</b>, por buggy, divididos entre os passageiros, e não estão no preço. "
                 "Pergunte antes de fechar o que está incluído."),
                ("Onde fica",
                 mapa("Dunas de Genipabu, Extremoz, RN")),
            ],
        },
        {
            "id": "onibus",
            "grupo": "g3",
            "nome": "Ônibus urbano: grátis aos domingos",
            "tag": "Transporte",
            "preco_val": "R$ 5,20",
            "preco_nota": "domingo é de graça, com o cartão eletrônico",
            "campos": [
                ("O domingo sem tarifa",
                 "Fonte: <b>Decreto nº 13.713, de 23/abr/2026</b>, da Prefeitura do Natal, "
                 "que regulamenta a Lei nº 8.089/2026, lido em 5/dez/2026 num repositório de "
                 "legislação.<br>"
                 "<b>Gratuidade integral aos domingos, desde 26 de abril de 2026</b>, nas "
                 "viagens iniciadas entre 00h00 e 23h59, em qualquer linha — <i>“desde que "
                 "utilizem os cartões do sistema de bilhetagem eletrônica”</i>. <b>Sem o "
                 "cartão, paga.</b> Não apuramos como o visitante consegue o cartão."),
                ("A tarifa dos outros dias",
                 SEC +
                 "<b>R$ 5,20 desde 29 de março de 2026</b>; antes, R$ 4,90 (Diário do "
                 "Transporte, 28/mar/2026). Não lemos o decreto da tarifa."),
                ("Onde fica",
                 mapa("Via Costeira, Natal, RN")),
            ],
        },
        {
            "id": "hospedagem",
            "grupo": "g3",
            "nome": "Hospedagem",
            "tag": "Conta, não lugar",
            "preco_val": "sem dado oficial",
            "preco_nota": "a associação dos hotéis publica ocupação, não diária",
            "campos": [
                ("Por que não há diária nesta ficha",
                 FLAG % "Lacuna declarada" +
                 "<b>Não achamos diária média de Natal em fonte oficial.</b> A associação dos "
                 "hotéis do estado divulga a taxa de ocupação, não o preço. <b>A regra desta "
                 "casa é não estimar.</b> A ficha de custos mostra o total sem a hospedagem, "
                 "e diz isso no rótulo."),
                ("Taxa de turismo",
                 FLAG % "Lacuna declarada" +
                 "<b>não achamos taxa de turismo em Natal.</b> A lei municipal de 2026 que "
                 "criou o Fundo Municipal do Turismo trata de um fundo, não de cobrança ao "
                 "hóspede. Ausência não se prova com documento; se aparecer na conta do "
                 "hotel, pergunte com base em quê."),
            ],
        },
    ],
}

DESTINOS = [NATAL]
