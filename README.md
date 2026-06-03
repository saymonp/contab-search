# Perícias Contábeis

Este repositório contém um compilado de scripts usados na automação de auditorias fiscais, trabalhistas e contábeis. A solução foi desenvolvida sob medida para o ambiente operacional do **Escritório Contábil (CRC/RS 36656)**, visando eliminar o trabalho manual de digitação, mitigar falhas humanas e acelerar o processamento de grandes volumes de documentos históricos.

---

## Tecnologias e Ferramentas

O ecossistema de automação foi construído utilizando as seguintes tecnologias:

* **Linguagem Principal:** Python
* **Ambiente e Dependências:** Pipenv (Ambiente virtual isolado e gerenciamento estrito de pacotes via Pipfile)
* **Processamento de Imagem (OCR):** Tesseract OCR / OpenCV (Extração de texto a partir de cartões-ponto digitalizados)
* **Tratamento e Mineração de Texto:** Expressões Regulares (Regex avançado para parseamento de layouts complexos)
* **Geração de Relatórios:** Excel e CSV

---

### Escala e Resultados
* **Volume Processado:** Processamento e consolidação histórica de **mais de 10 anos de registros contínuos**.
* **Escopo:** Gerenciamento de dados sensíveis abrangendo **mais de 100 funcionários** ativos e inativos.
* **Eficiência:** Redução drástica do tempo gasto em auditorias manuais (de dias para minutos), garantindo precisão e conformidade regulatória.

---

## Pré-requisitos e Instalação

Para executar os scripts certifique-se de possuir o **Pipenv** instalado (`pip install pipenv`).

1. **Instale as dependências e crie o ambiente virtual:**
```bash
   pipenv install