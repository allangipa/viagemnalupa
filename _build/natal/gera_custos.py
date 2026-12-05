# -*- coding: utf-8 -*-
"""Ficha de custos de Natal: 4 dias, 1 pessoa, real. SEM HOSPEDAGEM.

Mesmo molde do toquio/gera_custos.py.

    Parque das Dunas       1,00   Idema, 02/06/2026
    Cajueiro de Pirangi   10,00   Idema, 02/06/2026
    Forte dos Reis Magos  10,00   portaria de 25/01/2025, pela imprensa
    Onibus, 2 por dia     10,40   x 4 dias = 41,60 (tipo "dia"); R$ 5,20
                                  pela imprensa; domingo e gratis com cartao
    total                 62,60

O buggy fica FORA: nao ha tabela oficial.

Uso
---
    python _build/natal/gera_custos.py
    python _build/natal/gera_custos.py --aplica
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "_build", "novos"))
import gera_custos as base      # noqa: E402

_s = importlib.util.spec_from_file_location(
    "dados_natal_custos", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)
base.APURACAO = _d.APURACAO

TARIFA = 5.20
ONIBUS_DIA = round(2 * TARIFA, 2)
assert ONIBUS_DIA == 10.40

SEC = '<span class="flag">Só em fonte secundária</span> '

FICHAS = {
    "natal": {
        "nome": "Natal", "dias": 4, "moeda": "R$", "dec": 2,
        "titulo": "Quanto custa 4 dias em Natal em 2026",
        "descricao": ("O custo de 4 dias em Natal, por pessoa: o Parque das Dunas, o Cajueiro "
                      "de Pirangi, o Forte dos Reis Magos e o ônibus. Sem a hospedagem, que não "
                      "tem diária oficial, e sem o buggy, que não tem tabela."),
        "abertura": ("A conta do que foi apurado, por pessoa, conferida em 5 de dezembro de "
                     "2026. <b>Sem a hospedagem</b>, que não tem diária oficial, e <b>sem o "
                     "buggy de Genipabu</b>, que não tem tabela oficial: as agências cobram de "
                     "R$ 180 por pessoa a R$ 828 por buggy."),
        "hosp": [],
        "hospPadrao": None,
        "intro": ("A tabela abaixo é a nossa apuração: 4 dias, 1 pessoa, valores em real. "
                  "Mude as datas e o número de pessoas, desmarque o que você não vai fazer, "
                  "e a conta se refaz na hora."),
        "nota_calc": (
            "<b style=\"color:var(--gelo)\">Esta ficha não tem hospedagem, e isso é "
            "deliberado.</b> Não achamos diária média oficial de Natal, e a regra desta casa "
            "é não estimar.<br>"
            "<b>O buggy também está fora</b>: não há tabela oficial. <b>O ônibus entra a "
            "R$ 5,20, duas viagens por dia</b> — aos domingos ele é de graça com o cartão "
            "eletrônico."),
        "linhas": [
            ("ingresso", 1.00, "Parque das Dunas", "R$ 1,00",
             "Fonte: Idema, nota de 2/jun/2026, consultada em 5/dez/2026. Das 7h30 às 17h. "
             "Fecha na segunda, segundo a imprensa."),
            ("ingresso", 10.00, "Cajueiro de Pirangi", "R$ 10,00",
             "Fonte: Idema, nota de 2/jun/2026, consultada em 5/dez/2026. Meia para crianças "
             "de 7 a 12 anos, estudantes, professores e idosos. Das 8h às 17h30."),
            ("ingresso", 10.00, "Forte dos Reis Magos", "R$ 10,00",
             "<span class=\"flag\">Tarifa oficial noticiada pela imprensa</span> R$ 10 desde "
             "1º/fev/2025, por portaria no Diário Oficial do Estado (Agora RN, 27/jan/2025). "
             "<b>Morador de Natal não paga.</b> Terça a domingo, das 8h às 16h."),
            ("ingresso", None, "Buggy em Genipabu e no litoral norte", "sem tabela oficial",
             SEC + "não achamos tabela oficial. Agências: a partir de R$ 180 por pessoa no "
             "compartilhado; R$ 828 por buggy no privativo, R$ 880 de 18/dez/2026 a "
             "31/jan/2027. Balsa e entrada nas dunas, R$ 60 cada, por fora. <b>Fora do "
             "total.</b>"),
            ("dia", ONIBUS_DIA, "Ônibus urbano, duas viagens por dia", "R$ 10,40 por dia",
             SEC + "tarifa de <b>R$ 5,20</b> desde 29/mar/2026 (Diário do Transporte, "
             "28/mar/2026).<br>"
             "<b>Aos domingos é de graça</b> para quem usa o cartão eletrônico, pelo Decreto "
             "nº 13.713/2026 da Prefeitura do Natal, desde 26/abr/2026. A conta abaixo cobra "
             "os quatro dias."),
            ("taxa", None, "Taxa de turismo", "não achada",
             "<span class=\"flag\">Lacuna declarada</span> não achamos taxa de turismo em "
             "Natal; o fundo municipal de turismo criado em 2026 não é cobrança ao hóspede. "
             "<b>Fora do total.</b>"),
        ],
        "rodape_tabela": (
            "Valores em real, por pessoa, conferidos em 5 de dezembro de 2026. <b>Sem a "
            "hospedagem</b>, que não tem diária oficial, e <b>sem o buggy</b>, que não tem "
            "tabela oficial.<br>"
            "<b>O ônibus de Natal não cobra aos domingos</b> de quem usa o cartão "
            "eletrônico."),
        "parceiros": [
            ("https://www.booking.com/", "Booking.com", "hotéis e pousadas"),
            ("https://www.getyourguide.com/", "GetYourGuide", "passeios"),
        ],
        "fontes": (
            "Cada linha traz a fonte e a data no próprio campo. O Parque das Dunas e o "
            "Cajueiro de Pirangi vêm de nota do Idema, o órgão estadual que os administra; a "
            "gratuidade do ônibus aos domingos, de decreto da Prefeitura do Natal. <b>Vêm da "
            "imprensa</b> o ingresso do Forte dos Reis Magos e a tarifa de R$ 5,20, "
            "marcados. <b>O buggy só aparece em agências</b> e fica fora da soma. As páginas "
            "lidas estão guardadas com data."),
    },
}

base.CIDADES = base.CIDADES + [
    ("bariloche", "Bariloche"), ("punta-cana", "Punta Cana"),
    ("porto", "Porto"), ("sevilha", "Sevilha"), ("miami", "Miami"),
    ("salvador", "Salvador"), ("madri", "Madri"), ("roma", "Roma"),
    ("paris", "Paris"), ("granada", "Granada"), ("barcelona", "Barcelona"),
    ("gramado", "Gramado"), ("londres", "Londres"), ("florianopolis", "Florianópolis"),
    ("sao-paulo", "São Paulo"), ("aruba", "Aruba"),
    ("porto-de-galinhas", "Porto de Galinhas"), ("toquio", "Tóquio"),
    ("natal", "Natal"), ("cidade-do-cabo", "Cidade do Cabo"),
]
_vistos, _limpo = set(), []
for _slug, _nome in base.CIDADES:
    if _slug not in _vistos:
        _vistos.add(_slug)
        _limpo.append((_slug, _nome))
base.CIDADES = _limpo

base.FICHAS = FICHAS

if __name__ == "__main__":
    base.main("--aplica" in sys.argv)
