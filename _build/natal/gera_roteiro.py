# -*- coding: utf-8 -*-
"""Roteiro de 4 dias em Natal, montado pelo calendario.

O QUE DECIDE A ORDEM
--------------------
    segunda   fecham o Forte dos Reis Magos e o Parque das Dunas
    domingo   o onibus urbano e de graca, com o cartao eletronico

POR QUE ESTA ORDEM (quinta a domingo)
-------------------------------------
    quinta   chegada e Ponta Negra
    sexta    o buggy no litoral norte
    sabado   Cajueiro de Pirangi, no litoral sul
    domingo  Forte e Parque das Dunas, no dia do onibus gratis

Uso
---
    python _build/natal/gera_roteiro.py
    python _build/natal/gera_roteiro.py --aplica
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "_build", "novos"))

import gera_roteiro as base  # noqa: E402

_s = importlib.util.spec_from_file_location(
    "dados_natal_roteiro", os.path.join(AQUI, "dados.py"))
_d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_d)
base.DESTINOS = _d.DESTINOS
base.APURACAO = _d.APURACAO

SEC = '<span class="flag">Só em fonte secundária</span> '

ROTEIROS = {
    "natal": {
        "dias": 4,
        "titulo": "Roteiro de 4 dias em Natal",
        "descricao": ("Quatro dias em Natal na ordem que o calendário permite: o forte e o "
                      "Parque das Dunas fora da segunda-feira, e a cidade no domingo, quando o "
                      "ônibus não cobra."),
        "abertura": ("Quatro dias de quinta a domingo, porque <b>o Forte dos Reis Magos e o "
                     "Parque das Dunas fecham na segunda</b> — e porque <b>no domingo o ônibus "
                     "de Natal é de graça</b> para quem usa o cartão eletrônico. O buggy fica "
                     "para a sexta."),
        "avisos": [
            ("a", "O buggy não tem tabela oficial — pergunte o que está incluído",
             "<p>Não achamos preço oficial do passeio de buggy em Genipabu, nem do governo "
             "nem de sindicato.</p>"
             "<p>As agências cobram <b>a partir de R$ 180 por pessoa</b> no buggy "
             "compartilhado e <b>R$ 828 por buggy</b>, de até quatro pessoas, no privativo — "
             "R$ 880 de 18 de dezembro a 31 de janeiro.</p>"
             "<p>Uma agência avisa que <b>a balsa e a entrada nas dunas, R$ 60 cada, vêm por "
             "fora</b>.</p>"),
            ("b", "No domingo o ônibus não cobra — com o cartão",
             "<p>Desde 26 de abril de 2026, por decreto da prefeitura, <b>o ônibus urbano de "
             "Natal é de graça aos domingos</b>, o dia inteiro, em qualquer linha.</p>"
             "<p>Vale para quem usa <b>o cartão eletrônico</b>; sem ele, paga-se a tarifa, "
             "R$ 5,20 segundo a imprensa. Não apuramos como o visitante consegue o "
             "cartão.</p>"),
            ("a", "Segunda fecha o forte e o parque",
             "<p><b>O Forte dos Reis Magos abre de terça a domingo, das 8h às 16h.</b> O "
             "Parque das Dunas fecha na segunda para manutenção, segundo a imprensa.</p>"
             "<p>O Cajueiro de Pirangi abre das 8h às 17h30.</p>"),
            ("b", "O que este roteiro não alcança, e está dito",
             "<p><b>A hospedagem</b>, sem diária oficial.</p>"
             "<p><b>O preço do buggy</b>, que só aparece em agências.</p>"
             "<p><b>Pipa, Maracajaú e os outros passeios de um dia</b>, que não apuramos.</p>"),
        ],
        "dias_lista": [
            ("Quinta — a chegada e Ponta Negra",
             "A praia de Ponta Negra e o <b>Morro do Careca</b>, visto da areia: <b>subir na "
             "duna é proibido</b>, e é infração ambiental, segundo a imprensa.",
             ["Praia de Ponta Negra · grátis",
              "Morro do Careca · só de baixo"]),

            ("Sexta — o buggy no litoral norte",
             "<b>Buggy em Genipabu.</b> " + SEC +
             "sem tabela oficial; as agências cobram a partir de <b>R$ 180 por pessoa</b> no "
             "compartilhado e <b>R$ 828 por buggy</b> no privativo. Pergunte se a balsa e a "
             "entrada nas dunas estão no preço.",
             ["Buggy · agências desde R$ 180",
              "Privativo · R$ 828 por buggy",
              "Balsa e dunas · por fora"]),

            ("Sábado — o Cajueiro de Pirangi",
             "<b>Cajueiro de Pirangi</b>, em Parnamirim, a caminho do litoral sul: "
             "<b>R$ 10,00</b>, com meia para crianças de 7 a 12 anos, estudantes, "
             "professores e idosos. Das 8h às 17h30.",
             ["Cajueiro de Pirangi · R$ 10,00",
              "Das 8h às 17h30"]),

            ("Domingo — o forte e o parque, de ônibus grátis",
             "<b>Forte dos Reis Magos</b>, das 8h às 16h: <b>R$ 10</b>, segundo a imprensa; "
             "morador de Natal não paga. <b>Parque das Dunas</b>, das 7h30 às 17h: "
             "<b>R$ 1,00</b>. No domingo, o ônibus urbano é de graça com o cartão "
             "eletrônico.",
             ["Forte dos Reis Magos · R$ 10",
              "Parque das Dunas · R$ 1,00",
              "Ônibus · grátis no domingo"]),
        ],
        "fontes": ("Os preços e horários deste roteiro são os mesmos da ficha de custos, "
                   "conferidos em 5 de dezembro de 2026: nota do Idema para o Parque das "
                   "Dunas e o Cajueiro de Pirangi, e decreto da Prefeitura do Natal para o "
                   "ônibus de domingo. <b>Vêm da imprensa</b> o ingresso do forte, a tarifa "
                   "do ônibus e a proibição do Morro do Careca; de agências, o preço do "
                   "buggy."),
    },
}

base.ROTEIROS = ROTEIROS

if __name__ == "__main__":
    base.main("--aplica" in sys.argv)
