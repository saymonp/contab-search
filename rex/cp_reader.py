import datetime
from PyPDF2 import PdfWriter, PdfReader as Reader
import re
import json
from bs4 import BeautifulSoup

import re
from bs4 import BeautifulSoup
from datetime import datetime

from datetime import datetime
from rex.pdf_reader import PdfReader
import csv

class SearchCP(object):

    def __init__(self):
        pass

    @staticmethod
    def cut_pdf_26(ranges: list[tuple[int, int]], processo):

        with open(processo, "rb") as inputStream:
            pro = inputStream
            reader = Reader(pro)
            writer = PdfWriter()

            for start, end in ranges:
                print(f"Adicionando páginas de {start} até {end}")
                for page_num in range(start, end):
                    try:
                        writer.add_page(reader.pages[page_num])
                    except IndexError:
                        print(f"Erro: página {page_num} não existe no PDF")
                        break

        with open(r"\CartaoPonto26\CP26.pdf", "wb") as outputStream:
            writer.write(outputStream)

        pdf = PdfReader()

        path_cartaoPonto = r"\CartaoPonto26\CP26.pdf"
        # cartaoPonto = pdf.read_xml(path_cartaoPonto)
        cartaoPontoPages = pdf.read_by_page(path_cartaoPonto)

        with open(rf'\CartaoPonto26\CP-Pages--2026.json', 'w', encoding='utf-8') as f:
            json.dump(cartaoPontoPages, f, ensure_ascii=False, indent=4)

    def geraCP(path):
        with open(path, "r", encoding="utf-8") as f:
            pages = json.load(f)

        dados = {}

        data_re = re.compile(r"\d{2}/\d{2}/\d{2,4}")
        horario_re = re.compile(r"\d{2}:\d{2}")

        for page in pages:
            soup = BeautifulSoup(page, "html.parser")
            linhas = [p.get_text(" ", strip=True) for p in soup.find_all("p")]

            for linha in linhas:
                linha_up = linha.upper()

                # --- BUSCA DATA EM QUALQUER POSIÇÃO ---
                m = data_re.search(linha)
                if not m:
                    continue

                data_raw = m.group()
                if len(data_raw) == 8:
                    data = datetime.strptime(
                        data_raw, "%d/%m/%y").strftime("%d/%m/%Y")
                else:
                    data = datetime.strptime(
                        data_raw, "%d/%m/%Y").strftime("%d/%m/%Y")

                resto = linha[m.end():].strip()

                # --- DIA DA SEMANA ---
                semana_m = re.search(
                    r"\b(SEG|TER|QUA|QUI|SEX|SÁB|SAB|DOM)\b", resto)
                semana = semana_m.group(1) if semana_m else "?"

                # --- TEXTO NORMALIZADO ---
                texto = resto.upper()

                # ---------- CASOS SEM HORÁRIO ----------
                if "INSS DOENÇA" in texto:
                    dados[data] = [semana, ["0"] * 8,
                                   "Falta Justificada;INSS DOENÇA"]
                    continue
                if "ATESTADO MÉDICO" in texto:
                    dados[data] = [semana, ["0"] * 8,
                                   "Atestado;Atestado médico"]
                    continue
                if "FERIAS" in texto or "FÉRIAS" in texto:
                    dados[data] = [semana, ["0"] * 8, "Férias"]
                    continue
                if "FERIADO" in texto or "NORM-FER" in texto:
                    dados[data] = [semana, ["0"] * 8, "Feriado"]
                    continue
                if "COMP" in texto:
                    dados[data] = [semana, ["0"] * 8, "Compensação"]
                    continue
                if "DISPENSA" in texto:
                    dados[data] = [semana, ["0"] * 8,
                                   "Falta Justificada;Dispensa"]
                    continue
                if "FOLG" in texto or "FOLGA" in texto:
                    dados[data] = [semana, ["0"] * 8, "Folga"]
                    continue

                # ---------- CASO NORMAL ----------
                horarios = horario_re.findall(linha)

                # Ordena corretamente mesmo se vier bagunçado
                horarios.sort(key=lambda h: int(h[:2]) * 60 + int(h[3:]))

                horarios = horarios[:4]
                horarios += ["0"] * (4 - len(horarios))

                horarios8 = horarios + ["0"] * (8 - len(horarios))

                dados[data] = [semana, horarios8, "Normal"]

        resultado = dict(
            sorted(dados.items(), key=lambda x: datetime.strptime(x[0], "%d/%m/%Y")))

        with open(r'C:\Users\saymo\Desktop\Trabalho Contabilidade\rex-search-25\CartaoPonto26\CP-pronto-2026-corrigido.json', 'w', encoding='utf-8') as f:
            json.dump(resultado, f, ensure_ascii=False, indent=4)

        print(f"Gerado com sucesso: {len(resultado)} dias")

    def cartaoPonto(self, CPpages):
        dados = {}
        # id_atual = None
        for page in CPpages:

            soup = BeautifulSoup(page, 'html.parser')

            pags = soup.find_all("p")
            for i, p in enumerate(pags):
                texto = p.get_text(strip=True)
                # Passo 1: subir até encontrar o mês/ano
                for j in range(i, -1, -1):
                    txt = pags[j].get_text(strip=True)
                    # Ex: "NOVEMBRO / 2010"
                    if re.match(r"^[A-ZÇÃ]+ ?/ ?\d{4}$", txt):
                        mes_ano = txt
                        break

                    # Passo 2: descer até encontrar o parágrafo com os horários
                    for k in range(i, len(pags)):
                        txt = pags[k].get_text(strip=True)
                        if "Dia Entrada/Saida Entrada/Saida Entrada/Saida Entrada/Saida Saldo Horas Justificativa" in txt:
                            if k + 1 < len(pags):  # Garante que não vamos estourar o índice
                                paragrafo_horarios = pags[k +
                                                          1].get_text(strip=True)
                            else:
                                paragrafo_horarios = ""
                            break
                    break  # Finaliza o loop externo após encontrar o id

            meses = {
                "JANEIRO": "01", "FEVEREIRO": "02", "MARÇO": "03", "ABRIL": "04",
                "MAIO": "05", "JUNHO": "06", "JULHO": "07", "AGOSTO": "08",
                "SETEMBRO": "09", "OUTUBRO": "10", "NOVEMBRO": "11", "DEZEMBRO": "12"
            }

        dados_ordenados = dict(
            sorted(dados.items(), key=lambda item: datetime.strptime(item[0], "%d/%m/%Y")))

        return dados_ordenados

     # Gerar CSV Cartão Ponto Por Funcionário
    
    @staticmethod
    def gera_csv(path_json):

        path = path_json
        with open(path, "r", encoding="utf-8") as f:
            resultado = json.load(f)

        with open(r'C:\Users\saymo\Desktop\Trabalho Contabilidade\rex-search-25\CartaoPonto26\CP-2026.csv',
                "w", newline='', encoding="utf-8") as file:

            writer = csv.writer(file, delimiter=';', quoting=csv.QUOTE_MINIMAL)

            for data in sorted(resultado, key=lambda d: datetime.strptime(d, "%d/%m/%Y")):
                dia_semana, horarios, tipo = resultado[data]
                linha = [data, dia_semana] + horarios + [tipo]
                writer.writerow(linha)