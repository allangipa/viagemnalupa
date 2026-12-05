# -*- coding: utf-8 -*-
"""Roteiro de 5 dias na Cidade do Cabo, montado pelo vento.

O QUE DECIDE A ORDEM
--------------------
    vento     o bondinho da Table Mountain fecha com vento e neblina; o
              bilhete vale 7 dias - por isso a montanha vai no comeco
    barco     Robben Island tem saida marcada (9h, 11h, 13h, 15h) e leva
              3 horas e meia
    carro     Cape Point cobra um pagamento por veiculo; Boulders fica no
              caminho: os dois no mesmo dia

Nenhum dos cinco pontos fecha em dia fixo da semana.

Uso
---
    python _build/cidade-do-cabo/gera_roteiro.py
    python _build/cidade-do-cabo/gera_roteiro.py --aplica
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "_build", "novos"))

import gera_roteiro as base  # noqa: E402

_s = importlib.util.spec_from_file_location(
    "dados_cabo_roteiro", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)
base.DESTINOS = _d.DESTINOS
base.APURACAO = _d.APURACAO

SEC = '<span class="flag">Só em fonte secundária</span> '

ROTEIROS = {
    "cidade-do-cabo": {
        "dias": 5,
        "titulo": "Roteiro de 5 dias na Cidade do Cabo",
        "descricao": ("Cinco dias na Cidade do Cabo na ordem que o vento permite: a Table "
                      "Mountain logo no começo, Robben Island com hora marcada, e Cape Point "
                      "e os pinguins de Boulders no mesmo dia."),
        "abertura": ("Cinco dias, em qualquer dia da semana: nenhum dos cinco pontos fecha em "
                     "dia fixo. Quem manda é o tempo — <b>o bondinho da Table Mountain fecha "
                     "com vento</b>, e por isso vai no começo, com dias de folga. <b>Em quatro "
                     "dos cinco, o estrangeiro paga mais que o morador.</b>"),
        "avisos": [
            ("a", "O estrangeiro paga até cinco vezes o preço do morador",
             "<p><b>Cape Point:</b> R 592 para o estrangeiro, R 115 para o sul-africano.</p>"
             "<p><b>Boulders:</b> R 282 contra R 57.</p>"
             "<p><b>Kirstenbosch:</b> R 270 contra R 110. <b>Robben Island:</b> R 600 contra "
             "R 400.</p>"
             "<p>A tarifa de estrangeiro é a aplicada por padrão no portão dos parques.</p>"),
            ("b", "Leve cartão: os portões não aceitam dinheiro",
             "<p><b>Cape Point e Boulders só aceitam cartão</b>, de débito ou crédito. "
             "Kirstenbosch também não aceita dinheiro.</p>"
             "<p>Em Cape Point, <b>um pagamento por veículo</b>: não se paga por pessoa.</p>"),
            ("a", "O bondinho: mais barato online, e fecha com vento",
             "<p><b>R 475 online, R 530 na bilheteria</b>, ida e volta. O bilhete vale 7 "
             "dias.</p>"
             "<p>Segundo a imprensa, a partir de 15 de dezembro de 2026 todo bilhete tem de "
             "ser comprado online antes de chegar.</p>"
             "<p>Fecha com vento e neblina: não deixe para o último dia.</p>"),
            ("b", "O que este roteiro não alcança, e está dito",
             "<p><b>A hospedagem</b>, sem diária oficial.</p>"
             "<p><b>O transporte</b>: não conseguimos ler as tarifas do ônibus MyCiTi.</p>"
             "<p><b>As vinícolas e os safáris de um dia</b>, que não apuramos.</p>"),
        ],
        "dias_lista": [
            ("Dia 1 — a chegada e o V&amp;A Waterfront",
             "Dia de chegada. O V&amp;A Waterfront é de onde sai o barco para Robben "
             "Island. Compre online o bilhete do bondinho: <b>R 475</b>, cerca de R$ 144, "
             "válido por 7 dias.",
             ["Bondinho online · R 475",
              "Bilhete vale 7 dias"]),

            ("Dia 2 — a Table Mountain, se o vento deixar",
             "<b>Table Mountain de bondinho.</b> Se estiver fechado por vento ou neblina, "
             "troque com o dia 4. Na bilheteria, o mesmo bilhete custa R 530.",
             ["Bondinho · R 475 online",
              "Bilheteria · R 530",
              "Menor de 4 · grátis"]),

            ("Dia 3 — Cape Point e os pinguins",
             "<b>Cape Point e o Cabo da Boa Esperança</b>: <b>R 592</b> por adulto "
             "estrangeiro, cerca de R$ 180, num pagamento por veículo. Na volta, "
             "<b>Boulders</b>, a praia dos pinguins: <b>R 282</b>, cerca de R$ 86. Só "
             "cartão nos dois.",
             ["Cape Point · R 592",
              "Boulders · R 282",
              "Só cartão"]),

            ("Dia 4 — Robben Island",
             "<b>Robben Island</b>: <b>R 600</b>, cerca de R$ 182, com o barco. Saídas às "
             "9h, 11h, 13h e 15h; a visita leva 3 horas e meia e termina na cela de Nelson "
             "Mandela.",
             ["Robben Island · R 600",
              "Saídas · 9h, 11h, 13h e 15h",
              "3 horas e meia"]),

            ("Dia 5 — Kirstenbosch, e a volta",
             "<b>Jardim Botânico de Kirstenbosch</b>: <b>R 270</b>, cerca de R$ 82, das 8h "
             "às 19h de setembro a março. Não aceita dinheiro.",
             ["Kirstenbosch · R 270",
              "Das 8h às 19h no verão",
              "Não aceita dinheiro"]),
        ],
        "fontes": ("Os preços e horários deste roteiro são os mesmos da ficha de custos, "
                   "conferidos em 5 de dezembro de 2026: sites oficiais do Table Mountain "
                   "Aerial Cableway, da SANParks, do Robben Island Museum e da SANBI. <b>Vem "
                   "só da imprensa</b> a regra de compra online do bondinho a partir de 15 de "
                   "dezembro."),
    },
}

base.ROTEIROS = ROTEIROS

if __name__ == "__main__":
    base.main("--aplica" in sys.argv)
