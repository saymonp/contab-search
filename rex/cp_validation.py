import re
import json

import re
from datetime import datetime

from collections import defaultdict
import calendar
from datetime import datetime, timedelta
import datetime



from PyPDF2 import PdfWriter, PdfReader as Reader


class ValidationCP(object):


    def __init__(self):
            pass

    def dias_faltando(self, resultado):
            datas = [datetime.strptime(d, "%d/%m/%Y") for d in resultado.keys()]
            por_mes = defaultdict(set)

            for d in datas:
                por_mes[(d.year, d.month)].add(d.day)

            faltantes = {}

            for (ano, mes), dias_presentes in por_mes.items():
                total_dias = calendar.monthrange(ano, mes)[1]
                dias_esperados = set(range(1, total_dias + 1))

                faltam = []
                for dia in dias_esperados:
                    data = datetime(ano, mes, dia)
                    if data.weekday() >= 5:  # sábado(5) ou domingo(6)
                        continue
                    if dia not in dias_presentes:
                        faltam.append(dia)

                if faltam:
                    faltantes[(ano, mes)] = faltam

            return faltantes

    def meses_faltando(self, resultado):
        datas = [datetime.strptime(d, "%d/%m/%Y") for d in resultado.keys()]
        meses_presentes = {(d.year, d.month) for d in datas}

        min_data = min(datas)
        max_data = max(datas)

        meses_esperados = set()
        ano, mes = min_data.year, min_data.month
        while (ano, mes) <= (max_data.year, max_data.month):
            meses_esperados.add((ano, mes))
            if mes == 12:
                ano += 1
                mes = 1
            else:
                mes += 1

        faltando = meses_esperados - meses_presentes
        return sorted(faltando)

    def validar_cartao_ponto(self, path):
            
            with open(path, "r", encoding="utf-8") as f:
                resultado = json.load(f)

            datas_json = {datetime.strptime(d, "%d/%m/%Y") for d in resultado.keys()}

            inicio = datetime(2017, 2, 1)
            fim = datetime(2026, 1, 31)

            faltantes_por_mes = defaultdict(list)

            d = inicio
            while d <= fim:
                if d not in datas_json:
                    chave = d.strftime("%m/%Y")
                    faltantes_por_mes[chave].append(d.day)
                d += timedelta(days=1)

            if not faltantes_por_mes:
                print("Nenhum dia faltando.")
                return

            print("Dias faltando 09:17:")
            for mes in sorted(faltantes_por_mes, key=lambda x: datetime.strptime(x, "%m/%Y")):
                print(f" - {mes}: {faltantes_por_mes[mes]}")

    def corrigir_dia_semana(self, path_in, path_out):
        with open(path_in, "r", encoding="utf-8") as f:
            dados = json.load(f)

        mapa = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]

        alterados = 0
        for data_str, registro in dados.items():
            if registro[0] == "?":
                d = datetime.strptime(data_str, "%d/%m/%Y")
                registro[0] = mapa[d.weekday()]
                alterados += 1

        with open(path_out, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

        print(f"Corrigidos {alterados} dias com semana '?'")

    @staticmethod
    def parse_cartao_ponto(texto, ano, mes):
        dias_semana = ["SEG", "TER", "QUA", "QUI", "SEX", "SAB", "DOM"]

        resultado = {}

        blocos = texto.splitlines()
        for linha in blocos:
            linha = linha.strip()
            if re.match(r"^\d{2}", linha):
                partes = linha.split()
                if not partes or not partes[0].isdigit():
                    continue
                dia = partes[0]
                conteudo = " ".join(partes[1:])  # Pega toda a linha após o dia

                data = f"{dia}/{mes:02}/{ano}"
                try:
                    data_dt = datetime.strptime(data, "%d/%m/%Y")
                except:
                    continue

                semana_idx = data_dt.weekday()
                semana_nome = dias_semana[semana_idx]

                # Extrai pares de horários
                horarios_brutos = re.findall(r"(\d{2}:\d{2})/(\d{2}:\d{2})", conteudo)
                lista_horarios = []
                for entrada, saida in horarios_brutos:
                    lista_horarios.append(entrada)
                    lista_horarios.append(saida)

                # Preenche com zeros para garantir 8 horários
                while len(lista_horarios) < 8:
                    lista_horarios.append("0")

                # Define tipo
                conteudo_upper = conteudo.upper()
                if "FÉRIAS" in conteudo_upper:
                    tipo = "Férias"
                elif "FERIADO" in conteudo_upper:
                    tipo = "Feriado"
                elif "TREINAMENTO" in conteudo_upper:
                    tipo = "Normal"
                elif "AUSÊNCIA JUSTIFICADA" in conteudo_upper:
                    tipo = "Falta Justificada;Atestado"
                elif "AUSÊNCIA" in conteudo_upper:
                    tipo = "Falta"
                elif "ATRASO" in conteudo_upper:
                    tipo = "Normal"
                elif "IMPEDIMENTO DE ACESSO-TOTAL" in conteudo_upper:
                    tipo = "Normal"
                elif semana_nome in ["SAB", "DOM"]:
                    # Se sábado ou domingo e todos horários são zeros
                    if all(set(h.strip().replace(":", "")) <= {"0"} for h in lista_horarios):
                        tipo = "Folga"
                    else:
                        tipo = "Normal"
                else:
                    tipo = "Normal"

                resultado[data] = [
                    semana_nome,
                    lista_horarios,
                    tipo
                ]

        return resultado