# -*- coding: utf-8 -*-
"""Ficha de custos da Cidade do Cabo: 5 dias, 1 pessoa, real. SEM HOSPEDAGEM.

Mesmo molde do toquio/gera_custos.py: linhas em rand numa ficha em real, pela
taxa de venda do boletim de fechamento do BCB de 23/10/2026 (ZAR 0,3036).

    R475 x 0,3036 = 144,21   bondinho da Table Mountain, ida e volta, online
    R592 x 0,3036 = 179,73   Cape Point, estrangeiro
    R282 x 0,3036 =  85,62   Boulders, estrangeiro
    R600 x 0,3036 = 182,16   Robben Island, estrangeiro
    R270 x 0,3036 =  81,97   Kirstenbosch, adulto de fora da Africa
    soma                    673,69

O rand nao entrou como moeda do site: a ficha e em real, como a de Toquio.

Uso
---
    python _build/cidade-do-cabo/gera_custos.py
    python _build/cidade-do-cabo/gera_custos.py --aplica
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "_build", "novos"))
import gera_custos as base      # noqa: E402

_s = importlib.util.spec_from_file_location(
    "dados_cabo_custos", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)
base.APURACAO = _d.APURACAO

ZAR_VENDA = 0.3036              # BCB, boletim de fechamento de 23/10/2026
BONDE, POINT, BOULD, ROBBEN, KIRST = (round(v * ZAR_VENDA, 2) for v in (475, 592, 282, 600, 270))
assert (BONDE, POINT, BOULD, ROBBEN, KIRST) == (144.21, 179.73, 85.62, 182.16, 81.97)

SEC = '<span class="flag">Só em fonte secundária</span> '

FICHAS = {
    "cidade-do-cabo": {
        "nome": "Cidade do Cabo", "dias": 5, "moeda": "R$", "dec": 2,
        "titulo": "Quanto custa 5 dias na Cidade do Cabo em 2026",
        "descricao": ("O custo de 5 dias na Cidade do Cabo, por pessoa, em real: Table "
                      "Mountain, Cape Point, Boulders, Robben Island e Kirstenbosch, pelo "
                      "preço de estrangeiro. Sem a hospedagem, porque não há diária oficial."),
        "abertura": ("A conta do que foi apurado, por pessoa, conferida em 5 de dezembro de "
                     "2026. Os preços são em rand, pela tarifa de estrangeiro, convertidos "
                     "pela taxa de venda do Banco Central de 23 de outubro. <b>Sem a "
                     "hospedagem</b>, que não tem diária oficial."),
        "hosp": [],
        "hospPadrao": None,
        "intro": ("A tabela abaixo é a nossa apuração: 5 dias, 1 pessoa, valores em real. "
                  "Mude as datas e o número de pessoas, desmarque o que você não vai fazer, "
                  "e a conta se refaz na hora."),
        "nota_calc": (
            "<b style=\"color:var(--gelo)\">Esta ficha não tem hospedagem, e isso é "
            "deliberado.</b> Não achamos diária média oficial da Cidade do Cabo, e a regra "
            "desta casa é não estimar.<br>"
            "<b>Os preços são em rand</b>, convertidos pela taxa de venda do boletim de "
            "fechamento do Banco Central de 23/out/2026 (R 1 = R$ 0,3036). <b>É a tarifa de "
            "estrangeiro</b>: o sul-africano paga menos em quatro das cinco linhas."),
        "linhas": [
            ("ingresso", BONDE, "Table Mountain, bondinho ida e volta", "R 475 · R$ 144,21",
             "Fonte: página oficial de preços do Table Mountain Aerial Cableway, consultada "
             "em 5/dez/2026; tabela de 1º/jul/2026 a 30/jun/2027. <b>Preço online; na "
             "bilheteria, R 530.</b> Criança de 4 a 17: R 230. Menor de 4 não paga.<br>"
             "Fecha com vento. O bilhete vale 7 dias."),
            ("ingresso", POINT, "Cape Point e Cabo da Boa Esperança", "R 592 · R$ 179,73",
             "Fonte: SANParks, tabela de 1º/nov/2026 a 31/out/2027, consultada em "
             "5/dez/2026. Criança de 2 a 11: R 288. <b>O sul-africano paga R 115.</b> Só "
             "cartão; um pagamento por veículo."),
            ("ingresso", BOULD, "Boulders, a praia dos pinguins", "R 282 · R$ 85,62",
             "Fonte: SANParks, a mesma tabela, consultada em 5/dez/2026. Criança de 2 a 11: "
             "R 138. <b>O sul-africano paga R 57.</b> Só cartão."),
            ("ingresso", ROBBEN, "Robben Island, com o barco", "R 600 · R$ 182,16",
             "Fonte: site oficial do Robben Island Museum, consultado em 5/dez/2026. Menor "
             "de 18: R 310. O sul-africano paga R 400. Saídas às 9h, 11h, 13h e 15h; 3 horas "
             "e meia."),
            ("ingresso", KIRST, "Jardim Botânico de Kirstenbosch", "R 270 · R$ 81,97",
             "Fonte: SANBI, tarifas de 2026-2027, consultadas em 5/dez/2026. Criança de 6 a "
             "17: R 40. O morador paga R 110. <b>Não aceita dinheiro.</b>"),
            ("taxa", None, "Taxa de turismo (TOMSA)", "1% da diária, voluntária",
             SEC + "hotéis podem acrescentar 1% à diária; segundo fontes do setor, é "
             "voluntária. Depende da diária: <b>fora do total.</b>"),
        ],
        "rodape_tabela": (
            "Valores em real, por pessoa, conferidos em 5 de dezembro de 2026, com o rand "
            "pela taxa de venda do Banco Central de 23 de outubro. <b>Sem a hospedagem</b>, "
            "que não tem diária oficial.<br>"
            "<b>É o preço de estrangeiro</b>: em Cape Point e em Boulders, cerca de cinco "
            "vezes o que paga o sul-africano."),
        "parceiros": [
            ("https://www.booking.com/", "Booking.com", "hotéis"),
            ("https://www.getyourguide.com/", "GetYourGuide", "ingressos e passeios"),
        ],
        "fontes": (
            "Cada linha traz a fonte e a data no próprio campo: o site oficial do bondinho "
            "da Table Mountain, a tabela da SANParks para Cape Point e Boulders, o site do "
            "Robben Island Museum e a página da SANBI para Kirstenbosch. O câmbio é o do "
            "boletim de fechamento do Banco Central do Brasil. <b>A taxa de turismo vem só "
            "de fontes do setor</b>, marcada. As páginas lidas estão guardadas com data."),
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
