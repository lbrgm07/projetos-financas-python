import pandas as pd
import numpy as np
import os
import re
import pdfplumber as plumb
from datetime import datetime


caminho_pdf = "exemplo.pdf"  # Altere para o caminho do PDF que deseja analisar
output_excel = "analise_pdf_completa.xlsx"

# Dicionário para conversão de meses
meses_dict = {
    "JAN": "01", "FEV": "02", "MAR": "03", "ABR": "04",
    "MAI": "05", "JUN": "06", "JUL": "07", "AGO": "08",
    "SET": "09", "OUT": "10", "NOV": "11", "DEZ": "12"
}

# Palavras-chave para buscar no PDF
palavras_chave = ["total", "valor", "vencimento", "saldo", "crédito", "débito"]

print(f" Iniciando análise do PDF: {os.path.basename(caminho_pdf)} ")


# ABERTURA E METADADOS DO PDF

arquivo = plumb.open(caminho_pdf)
paginas = arquivo.pages
numero_paginas = len(paginas)

print(f"\n Total de páginas: {numero_paginas}")

# Extrai metadados do PDF
metadata = arquivo.metadata
print("\ Metadados do PDF:")
if metadata:
    for key, value in metadata.items():
        print(f"  {key}: {value}")
else:
    print("  Sem metadados disponíveis")


# ANÁLISE DAS DIMENSÕES DAS PÁGINAS

print("\ Dimensões das páginas:")
info_paginas = []
for idx, pagina in enumerate(paginas):
    largura = pagina.width
    altura = pagina.height
    rotacao = pagina.rotation if hasattr(pagina, 'rotation') else 0

    info_paginas.append({
        "Pagina": idx + 1,
        "Largura": largura,
        "Altura": altura,
        "Rotacao": rotacao,
        "Num_Chars": len(pagina.chars) if pagina.chars else 0,
        "Num_Linhas": len(pagina.lines) if pagina.lines else 0,
        "Num_Rects": len(pagina.rects) if pagina.rects else 0
    })

    print(f"  Página {idx + 1}: {largura:.1f}x{altura:.1f} pts, {len(pagina.chars) if pagina.chars else 0} caracteres")

df_info_paginas = pd.DataFrame(info_paginas)


# EXTRAÇÃO DE TEXTO COMPLETO

print("\n Extraindo texto de todas as páginas...")
texto_por_pagina = []
texto_completo = ""

for idx, pagina in enumerate(paginas):
    texto = pagina.extract_text()
    if texto:
        texto_completo += texto + "\n\n"
        # Primeiras 100 caracteres para preview
        preview = texto[:100].replace('\n', ' ') + "..." if len(texto) > 100 else texto.replace('\n', ' ')
        texto_por_pagina.append({
            "Pagina": idx + 1,
            "Num_Caracteres": len(texto),
            "Num_Linhas": texto.count('\n'),
            "Preview": preview
        })
    else:
        texto_por_pagina.append({
            "Pagina": idx + 1,
            "Num_Caracteres": 0,
            "Num_Linhas": 0,
            "Preview": "[Sem texto extraível]"
        })

df_texto = pd.DataFrame(texto_por_pagina)
print(f"  Total de caracteres extraídos: {len(texto_completo)}")


# BUSCA DE PALAVRAS-CHAVE NO TEXTO

print("\n Buscando palavras-chave no PDF...")
palavras_encontradas = []

for palavra in palavras_chave:
    # Busca case-insensitive
    padrao = re.compile(palavra, re.IGNORECASE)
    matches = padrao.finditer(texto_completo)

    for match in matches:
        # Contexto: 50 chars antes e depois
        start = max(0, match.start() - 50)
        end = min(len(texto_completo), match.end() + 50)
        contexto = texto_completo[start:end].replace('\n', ' ').strip()

        palavras_encontradas.append({
            "Palavra": palavra,
            "Posicao": match.start(),
            "Contexto": contexto
        })

df_palavras = pd.DataFrame(palavras_encontradas)
print(f"  Encontradas {len(palavras_encontradas)} ocorrências de palavras-chave")


# EXTRAÇÃO DE TABELAS - MÉTODO 1: Automático

print("\n Extraindo tabelas (método automático)...")
tabelas_automaticas = []

for idx, pagina in enumerate(paginas):
    tabs = pagina.extract_tables()
    if tabs:
        for t_idx, tabela in enumerate(tabs):
            if tabela:  # Se tabela não está vazia
                df_temp = pd.DataFrame(tabela)
                # Adiciona info da origem
                df_temp['Pagina'] = idx + 1
                df_temp['Tabela_Num'] = t_idx + 1
                tabelas_automaticas.append(df_temp)
                print(f"  Página {idx + 1}, Tabela {t_idx + 1}: {len(tabela)} linhas x {len(tabela[0]) if tabela else 0} colunas")

# Consolida todas as tabelas automáticas
if tabelas_automaticas:
    df_tabelas_auto = pd.concat(tabelas_automaticas, ignore_index=True)
else:
    df_tabelas_auto = pd.DataFrame()
    print("  Nenhuma tabela encontrada automaticamente")


# EXTRAÇÃO DE TABELAS - MÉTODO 2: Customizado (Nubank)

print("\n Extraindo tabelas (método customizado - Nubank)...")
df_nubank = pd.DataFrame()

# Processa páginas específicas (4 em diante, índice 0-based)
paginas_nubank = paginas[4:] if len(paginas) > 4 else []

for pagina in paginas_nubank:
    tabelas = pagina.extract_tables(table_settings={
        "vertical_strategy": "explicit",
        "horizontal_strategy": "lines",
        "explicit_vertical_lines": [110, 180, 485, 540],
        "snap_tolerance": 3,
        "snap_x_tolerance": 10,
        "snap_y_tolerance": 10,
        "join_tolerance": 10,
        "join_x_tolerance": 10,
        "join_y_tolerance": 10,
        "intersection_tolerance": 10,
        "intersection_x_tolerance": 10,
        "intersection_y_tolerance": 10
    })

    if tabelas and len(tabelas) > 0:
        tabela = pd.DataFrame(tabelas[0])

        # Se tem pelo menos 3 colunas
        if tabela.shape[1] >= 3:
            tabela.columns = ["date", "title", "amount"]

            # Remove linhas sem data
            tabela['date'].replace('', np.nan, inplace=True)
            tabela.dropna(subset=['date'], inplace=True)

            # Converte data (formato esperado: DD MES)
            datas_convertidas = []
            for data in tabela['date']:
                try:
                    if str(data) != "nan" and len(str(data)) >= 6:
                        dia = str(data)[0:2]
                        mes_texto = str(data)[3:6].upper()
                        mes = meses_dict.get(mes_texto, "01")
                        ano = caminho_pdf[-11:-7]  # Extrai ano do nome do arquivo
                        data_formatada = f"{ano}-{mes}-{dia}"
                        datas_convertidas.append(data_formatada)
                    else:
                        datas_convertidas.append("")
                except:
                    datas_convertidas.append("")

            tabela['date'] = datas_convertidas

            # Adiciona coluna de identificação
            tabela['origem_arquivo'] = caminho_pdf[-11:-4]

            # Limpa valores monetários
            valores_limpos = []
            for numero in tabela['amount']:
                valor_limpo = (
                    str(numero)
                    .replace("R$ ", "")
                    .replace("$", "")
                    .replace("+", "")
                    .replace("\n", "")
                    .strip()
                )
                valores_limpos.append(valor_limpo)

            tabela['amount'] = valores_limpos

            # Concatena com resultado consolidado
            df_nubank = pd.concat([df_nubank, tabela], ignore_index=True)

print(f"  Total de registros extraídos (Nubank): {len(df_nubank)}")


# EXTRAÇÃO DE IMAGENS (informações)

print("\n  Analisando imagens no PDF...")
info_imagens = []

for idx, pagina in enumerate(paginas):
    if hasattr(pagina, 'images') and pagina.images:
        for img_idx, img in enumerate(pagina.images):
            info_imagens.append({
                "Pagina": idx + 1,
                "Imagem_Num": img_idx + 1,
                "X0": img.get('x0', 0),
                "Y0": img.get('y0', 0),
                "X1": img.get('x1', 0),
                "Y1": img.get('y1', 0),
                "Largura": img.get('width', 0),
                "Altura": img.get('height', 0),
                "Nome": img.get('name', 'N/A')
            })

if info_imagens:
    df_imagens = pd.DataFrame(info_imagens)
    print(f"  Total de imagens encontradas: {len(info_imagens)}")
else:
    df_imagens = pd.DataFrame()
    print("  Nenhuma imagem encontrada")


# ANÁLISE DE LINHAS E RETÂNGULOS

print("\n Analisando elementos gráficos...")
elementos_graficos = []

for idx, pagina in enumerate(paginas):
    num_linhas = len(pagina.lines) if pagina.lines else 0
    num_rects = len(pagina.rects) if pagina.rects else 0
    num_curves = len(pagina.curves) if pagina.curves else 0

    elementos_graficos.append({
        "Pagina": idx + 1,
        "Linhas": num_linhas,
        "Retangulos": num_rects,
        "Curvas": num_curves
    })

df_elementos = pd.DataFrame(elementos_graficos)
print(f"  Total de elementos gráficos analisados: {len(df_elementos)}")


# EXTRAÇÃO DE TEXTO COM COORDENADAS

print("\n Extraindo texto com coordenadas...")
texto_coords = []

# Analisa primeira página como exemplo
if paginas:
    primeira_pagina = paginas[0]
    palavras = primeira_pagina.extract_words()

    for palavra in palavras[:50]:  # Primeiras 50 palavras
        texto_coords.append({
            "Texto": palavra.get('text', ''),
            "X0": palavra.get('x0', 0),
            "Y0": palavra.get('top', 0),
            "X1": palavra.get('x1', 0),
            "Y1": palavra.get('bottom', 0),
            "Fonte": palavra.get('fontname', 'N/A'),
            "Tamanho": palavra.get('size', 0)
        })

if texto_coords:
    df_coords = pd.DataFrame(texto_coords)
    print(f"  Extraídas coordenadas de {len(texto_coords)} palavras (primeira página)")
else:
    df_coords = pd.DataFrame()
    print("  Nenhuma coordenada de texto extraída")


# BUSCA DE PADRÕES (CPF, CNPJ, EMAIL, TELEFONE)

print("\n Buscando padrões especiais no texto...")
padroes_encontrados = []

# Padrões regex
padroes = {
    "CPF": r'\d{3}\.\d{3}\.\d{3}-\d{2}',
    "CNPJ": r'\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}',
    "Email": r'[\w\.-]+@[\w\.-]+\.\w+',
    "Telefone": r'\(?\d{2}\)?\s?\d{4,5}-?\d{4}',
    "CEP": r'\d{5}-?\d{3}',
    "Valor_Monetario": r'R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})?'
}

for nome_padrao, regex in padroes.items():
    matches = re.findall(regex, texto_completo)
    for match in matches:
        padroes_encontrados.append({
            "Tipo": nome_padrao,
            "Valor": match
        })

if padroes_encontrados:
    df_padroes = pd.DataFrame(padroes_encontrados)
    print(f"  Total de padrões encontrados: {len(padroes_encontrados)}")
else:
    df_padroes = pd.DataFrame()
    print("  Nenhum padrão especial encontrado")

# Fecha o arquivo PDF
arquivo.close()


# SALVAMENTO EM EXCEL COM MÚLTIPLAS ABAS

print(f"\n Salvando resultados em: {output_excel}")
writer = pd.ExcelWriter(output_excel, engine="xlsxwriter")

# Aba 1: Informações das páginas
if not df_info_paginas.empty:
    df_info_paginas.to_excel(writer, sheet_name="Info_Paginas", index=False)

# Aba 2: Resumo de texto
if not df_texto.empty:
    df_texto.to_excel(writer, sheet_name="Texto_Resumo", index=False)

# Aba 3: Palavras-chave encontradas
if not df_palavras.empty:
    df_palavras.to_excel(writer, sheet_name="Palavras_Chave", index=False)

# Aba 4: Tabelas automáticas
if not df_tabelas_auto.empty:
    df_tabelas_auto.to_excel(writer, sheet_name="Tabelas_Auto", index=False)

# Aba 5: Dados Nubank (customizado)
if not df_nubank.empty:
    df_nubank.to_excel(writer, sheet_name="Dados_Nubank", index=False)

# Aba 6: Informações de imagens
if not df_imagens.empty:
    df_imagens.to_excel(writer, sheet_name="Imagens", index=False)

# Aba 7: Elementos gráficos
if not df_elementos.empty:
    df_elementos.to_excel(writer, sheet_name="Elementos_Graficos", index=False)

# Aba 8: Coordenadas de texto
if not df_coords.empty:
    df_coords.to_excel(writer, sheet_name="Texto_Coordenadas", index=False)

# Aba 9: Padrões especiais
if not df_padroes.empty:
    df_padroes.to_excel(writer, sheet_name="Padroes_Especiais", index=False)

# Aba 10: Metadados
if metadata:
    df_meta = pd.DataFrame([metadata])
    df_meta.to_excel(writer, sheet_name="Metadados", index=False)

writer.close()

print(f"\n Análise completa! Arquivo salvo: {output_excel}")
print(f" Total de abas criadas: {len(writer.sheets) if hasattr(writer, 'sheets') else 'múltiplas'}")
print("\n Processamento concluído ")
