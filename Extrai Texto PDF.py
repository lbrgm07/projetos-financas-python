import PyPDF2
from PyPDF2 import PdfWriter, PdfReader
import re
import os
import pandas as pd




pdf_path = "documento.pdf"
paginas_range = range(0, 5)  
palavra_filtro = "Valor"
palavra_split = "Demonstrativo"
label_busca = "Valor Total:"
caminho_pasta_pdfs = "pdfs"
pdfs_para_merge = ["a.pdf", "b.pdf", "c.pdf"]

print("INICIANDO PROCESSAMENTO DE PDFs")


# SEÇÃO 1: LEITURA BÁSICA E METADADOS



reader = PyPDF2.PdfReader(pdf_path)
print(f"  Metadados do PDF: {reader.metadata}")

numero_paginas = len(reader.pages)
print(f"  Total de páginas: {numero_paginas}")


# SEÇÃO 2: EXTRAÇÃO DE TEXTO - JUNTANDO TODAS AS PÁGINAS



texto_total = ""
for i in paginas_range:
    try:
        texto = reader.pages[i].extract_text()
        if texto:
            texto_total += texto + "\n"
    except:
        pass

print(f"  Total de caracteres extraídos: {len(texto_total)}")


# SEÇÃO 3: EXTRAÇÃO DE TEXTO - PÁGINA ESPECÍFICA


try:
    texto_pagina_2 = reader.pages[2].extract_text()
    print(f"  Caracteres na página 2: {len(texto_pagina_2)}")
except:
    print("  Erro ao extrair texto da página 2")


# SEÇÃO 4: EXTRAÇÃO CONDICIONAL - PÁGINAS COM PALAVRA-CHAVE


texto_escolha = ""
paginas_com_palavra = []

for i in paginas_range:
    try:
        texto = reader.pages[i].extract_text()
        if palavra_filtro in texto:
            texto_escolha += texto + "\n"
            paginas_com_palavra.append(i)
    except:
        pass

print(f"  Páginas contendo '{palavra_filtro}': {paginas_com_palavra}")
print(f"  Total de caracteres extraídos: {len(texto_escolha)}")


# SEÇÃO 5: BUSCA DE PADRÕES COM REGEX



# Procura palavra específica
match_teste = re.search('teste', texto_total.lower())
print(f"  Match para 'teste': {match_teste}")

# Captura valor após label específica
if label_busca:
    padrao = rf"{re.escape(label_busca)}\s*([\d.,]+)"
    i = texto_total.lower().find(label_busca.lower())

    if i != -1:
        apos_padrao = texto_total[i + len(label_busca):i + len(label_busca) + 120]
        print(f"  Contexto após '{label_busca}': {apos_padrao[:50]}...")

        match = re.search(padrao, texto_total)
        if match:
            match_float = match.group(1).replace('.', '').replace(',', '.')
            print(f"  Valor encontrado: {match_float}")
        else:
            print(f"  Nenhum valor encontrado após '{label_busca}'")
    else:
        print(f"  Label '{label_busca}' não encontrada")

# Extração de padrões específicos
cnpjs = re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", texto_total)
valores = re.findall(r"R\$\s*[\d\.\,]+", texto_total)
datas = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", texto_total)

print(f"  CNPJs encontrados: {len(cnpjs)}")
if cnpjs:
    print(f"    Exemplos: {cnpjs[:3]}")

print(f"  Valores monetários encontrados: {len(valores)}")
if valores:
    print(f"    Exemplos: {valores[:3]}")

print(f"  Datas encontradas: {len(datas)}")
if datas:
    print(f"    Exemplos: {datas[:3]}")


# SEÇÃO 6: SPLIT PDF - SALVAR APENAS PÁGINAS COM PALAVRA-CHAVE

print(f"\n SPLIT PDF - PÁGINAS COM '{palavra_split}' ")

w_split = PyPDF2.PdfWriter()
paginas_adicionadas = 0

for i, p in enumerate(reader.pages):
    texto_pag = p.extract_text() or ""
    if palavra_split in texto_pag:
        w_split.add_page(p)
        paginas_adicionadas += 1

if paginas_adicionadas > 0:
    arquivo_split = "so_demonstrativo.pdf"
    f_split = open(arquivo_split, "wb")
    w_split.write(f_split)
    f_split.close()
    print(f"   Salvo {paginas_adicionadas} páginas em: {arquivo_split}")
else:
    print(f"  Nenhuma página contém '{palavra_split}'")


# SEÇÃO 7: SPLIT PDF - UMA PÁGINA POR ARQUIVO

print("\nSPLIT PDF - CADA PÁGINA EM UM ARQUIVO")

for i, p in enumerate(reader.pages):
    w_page = PdfWriter()
    w_page.add_page(p)
    arquivo_page = f"page_{i+1}.pdf"
    f_page = open(arquivo_page, "wb")
    w_page.write(f_page)
    f_page.close()

print(f"   {len(reader.pages)} arquivos criados (page_1.pdf, page_2.pdf, ...)")


# SEÇÃO 8: MERGE PDF - JUNTAR VÁRIOS PDFs

print("\nMERGE PDF - UNINDO MÚLTIPLOS ARQUIVOS")

w_merge = PyPDF2.PdfWriter()
total_paginas_merge = 0

for path in pdfs_para_merge:
    if os.path.exists(path):
        rr = PyPDF2.PdfReader(path)
        for p in rr.pages:
            w_merge.add_page(p)
            total_paginas_merge += 1
        print(f"  Adicionado: {path} ({len(rr.pages)} páginas)")
    else:
        print(f"    Arquivo não encontrado: {path}")

if total_paginas_merge > 0:
    arquivo_merge = "merged.pdf"
    f_merge = open(arquivo_merge, "wb")
    w_merge.write(f_merge)
    f_merge.close()
    print(f"   Merge completo: {arquivo_merge} ({total_paginas_merge} páginas)")
else:
    print("  Nenhum PDF foi mesclado")


# SEÇÃO 9: PROCESSAMENTO EM LOTE - MÚLTIPLOS PDFs

print(f"\nPROCESSAMENTO EM LOTE - PASTA '{caminho_pasta_pdfs}' ")

dados = []

if os.path.exists(caminho_pasta_pdfs):
    for arquivo in os.listdir(caminho_pasta_pdfs):
        if arquivo.endswith(".pdf"):
            caminho_pdf = os.path.join(caminho_pasta_pdfs, arquivo)

            try:
                # Extrai valor após label específica (inline)
                reader_temp = PyPDF2.PdfReader(caminho_pdf)
                texto_acumulado = ""

                # Extrai texto das páginas desejadas
                paginas_desejadas = range(1, min(4, len(reader_temp.pages)))
                for idx in paginas_desejadas:
                    try:
                        texto_acumulado += reader_temp.pages[idx].extract_text() + "\n"
                    except:
                        pass

                # Busca label e extrai valor
                valor = None
                if label_busca in texto_acumulado:
                    padrao = rf"{re.escape(label_busca)}\s*([\d.,]+)"
                    match = re.search(padrao, texto_acumulado)
                    if match:
                        valor = match.group(1).replace('.', '').replace(',', '.')

                dados.append({
                    "arquivo": arquivo,
                    "valor_label": valor
                })

                print(f"  Processado: {arquivo} (valor: {valor})")

            except Exception as e:
                print(f"    Erro ao processar {arquivo}: {e}")
                dados.append({
                    "arquivo": arquivo,
                    "valor_label": None
                })
else:
    print(f"  Pasta '{caminho_pasta_pdfs}' não encontrada")

# Criar DataFrame com resultados
df = pd.DataFrame(dados)

if not df.empty:
    arquivo_excel = "extracoes_pdfs.xlsx"
    df.to_excel(arquivo_excel, index=False, sheet_name="resultados")
    print(f"\n   Resultados salvos em: {arquivo_excel}")
    print(f"\n  Resumo:")
    print(df)
else:
    print("\n  Nenhum dado para salvar")

print("\nPROCESSAMENTO CONCLUÍDO")
