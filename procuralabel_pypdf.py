import os
import re
import pandas as pd
from PyPDF2 import PdfReader


caminho_pasta = "pdfs"  # Pasta onde estão os PDFs
label_procurada = "Valor Total:"  
paginas_desejadas = range(1, 4)  

# Lista para armazenar resultados
dados = []


# Loop pelos arquivos PDF na pasta
for arquivo in os.listdir(caminho_pasta):
    if arquivo.endswith(".pdf"):
        caminho_pdf = os.path.join(caminho_pasta, arquivo)

        # Abre o PDF
        reader = PdfReader(caminho_pdf)
        texto_total = ""

        # Define páginas a serem lidas
        paginas = paginas_desejadas if paginas_desejadas else range(len(reader.pages))

        # Extrai texto das páginas
        for i in paginas:
            try:
                texto = reader.pages[i].extract_text()
                if texto:
                    texto_total += texto + "\n"
            except IndexError:
                continue

        # Busca o valor da label usando regex
        padrao = rf"{re.escape(label_procurada)}\s*([\d.,]+)"
        match = re.search(padrao, texto_total)

        # Extrai e formata o valor encontrado
        if match:
            valor = match.group(1).replace('.', '').replace(',', '.')  # Converte para padrão float
        else:
            valor = None

        # Armazena resultado
        dados.append({
            "arquivo": arquivo,
            "valor_label": valor
        })


# Criar DataFrame
df = pd.DataFrame(dados)
print(df)
