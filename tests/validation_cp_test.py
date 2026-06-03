import os
from dotenv import load_dotenv

from rex.pdf_reader import PdfReader

from rex.cp_validation import ValidationCP
from rex.cp_reader import SearchCP


def test_cut_pdf():

    ranges = [
        (603-1, 663),
        (766-1, 805)
    ]

    processo = os.getenv("PROCESSO_PATH")

    SearchCP.cut_pdf(ranges, processo)


def test_geraCP():
    path = os.getenv("PROCESSO_PATH")
    SearchCP.geraCP(path)


def test_geraCSV():
    path = os.getenv("CP_JSON_PATH")
    SearchCP.gera_csv(path)


def test_validacao():
    s26 = ValidationCP()
    s26.validar_cartao_ponto()


def test_corrigir_dia_semana():
    s26 = ValidationCP()
    pathIn = os.getenv("PATH_IN")
    pathOut = os.getenv("PATH_OUT")
    s26.corrigir_dia_semana(pathIn, pathOut)
