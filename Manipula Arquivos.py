from pathlib import Path
import os
import shutil
import send2trash
import zipfile
import re
from datetime import datetime
import pandas as pd
from PyPDF2 import PdfReader


# Altere os caminhos abaixo para as pastas desejadas na sua máquina
pasta_trabalho = Path("Teste_Arquivos")
pasta_pdfs = Path("PDFs")
pasta_backup = Path("Backup")

print(" MANIPULAÇÃO AVANÇADA DE ARQUIVOS \n")


# INFORMAÇÕES BÁSICAS DO SISTEMA

print(" Informações do Sistema:")
diretorio_atual = Path.cwd()
home = Path.home()
print(f"  Diretório atual: {diretorio_atual}")
print(f"  Diretório home: {home}")
print(f"  Sistema operacional: {os.name}")


# CRIAÇÃO DE ESTRUTURA DE PASTAS

print("\n Criando estrutura de pastas...")
if not pasta_trabalho.exists():
    pasta_trabalho.mkdir(parents=True, exist_ok=True)
    print(f"  ✓ Criada: {pasta_trabalho}")
else:
    print(f"  ℹ Já existe: {pasta_trabalho}")

# Cria subpastas organizacionais
subpastas = ["Excel", "PDF", "Texto", "Imagens", "Compactados", "Backup"]
for sub in subpastas:
    caminho_sub = pasta_trabalho / sub
    if not caminho_sub.exists():
        caminho_sub.mkdir(exist_ok=True)
        print(f"  ✓ Criada subpasta: {sub}")


# LISTAGEM DE ARQUIVOS COM FILTROS

print("\n Listando arquivos no diretório atual...")
arquivos_atuais = list(diretorio_atual.glob("*"))
print(f"  Total de itens: {len(arquivos_atuais)}")

# Separa arquivos e pastas
arquivos = [f for f in arquivos_atuais if f.is_file()]
pastas = [f for f in arquivos_atuais if f.is_dir()]
print(f"  Arquivos: {len(arquivos)}")
print(f"  Pastas: {len(pastas)}")

# Lista arquivos por extensão
print("\n  Arquivos por tipo:")
extensoes = {}
for arquivo in arquivos:
    ext = arquivo.suffix.lower()
    if ext:
        extensoes[ext] = extensoes.get(ext, 0) + 1

for ext, count in sorted(extensoes.items()):
    print(f"    {ext}: {count} arquivo(s)")


# ANÁLISE DE TAMANHOS DE ARQUIVOS

print("\n Análise de tamanhos...")
tamanhos_info = []

for arquivo in arquivos[:20]:  # Primeiros 20 arquivos
    try:
        tamanho = arquivo.stat().st_size
        tamanho_kb = tamanho / 1024
        tamanho_mb = tamanho_kb / 1024

        tamanhos_info.append({
            "Nome": arquivo.name,
            "Extensao": arquivo.suffix,
            "Tamanho_Bytes": tamanho,
            "Tamanho_KB": round(tamanho_kb, 2),
            "Tamanho_MB": round(tamanho_mb, 2),
            "Modificado": datetime.fromtimestamp(arquivo.stat().st_mtime)
        })
    except Exception as e:
        print(f"  Erro ao analisar {arquivo.name}: {e}")

if tamanhos_info:
    df_tamanhos = pd.DataFrame(tamanhos_info)
    df_tamanhos_sorted = df_tamanhos.sort_values("Tamanho_MB", ascending=False)
    print(f"  Analisados {len(tamanhos_info)} arquivos")
    print(f"  Total: {df_tamanhos['Tamanho_MB'].sum():.2f} MB")


# BUSCA DE ARQUIVOS POR PADRÃO

print("\n Buscando arquivos específicos...")

# Busca todos os PDFs
pdfs_encontrados = list(diretorio_atual.glob("**/*.pdf"))
print(f"  PDFs encontrados: {len(pdfs_encontrados)}")

# Busca todos os Excel
excel_encontrados = list(diretorio_atual.glob("**/*.xlsx")) + list(diretorio_atual.glob("**/*.xls"))
print(f"  Planilhas Excel encontradas: {len(excel_encontrados)}")

# Busca arquivos Python
py_encontrados = list(diretorio_atual.glob("**/*.py"))
print(f"  Arquivos Python encontrados: {len(py_encontrados)}")


# EXTRAÇÃO DE DADOS DE PDFs (INLINE)

print("\n Extraindo dados de PDFs...")

caminho_pasta_pdfs = "pdfs"  # Pasta onde estão os PDFs
label_procurada = "Valor Total:"  # Label que você quer encontrar
paginas_desejadas = range(1, 4)  # Páginas 2 a 4 (0-indexed)

dados_pdfs = []

# Verifica se a pasta de PDFs existe
if os.path.exists(caminho_pasta_pdfs):
    arquivos_pdf = [f for f in os.listdir(caminho_pasta_pdfs) if f.endswith('.pdf')]

    for arquivo_pdf in arquivos_pdf:
        caminho_pdf = os.path.join(caminho_pasta_pdfs, arquivo_pdf)
        print(f"  Processando: {arquivo_pdf}")

        try:
            # Abre o PDF
            reader = PdfReader(caminho_pdf)
            texto_total = ""

            # Define páginas a serem lidas
            num_paginas = len(reader.pages)
            paginas_ler = paginas_desejadas if paginas_desejadas else range(num_paginas)

            # Extrai texto das páginas
            for i in paginas_ler:
                try:
                    if i < num_paginas:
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
                valor = match.group(1).replace('.', '').replace(',', '.')
            else:
                valor = None

            # Armazena resultado
            dados_pdfs.append({
                "arquivo": arquivo_pdf,
                "valor_encontrado": valor,
                "num_paginas": num_paginas
            })

        except Exception as e:
            print(f"  ⚠ Erro ao processar {arquivo_pdf}: {e}")

    # Cria DataFrame com resultados
    if dados_pdfs:
        df_pdfs = pd.DataFrame(dados_pdfs)
        print(f"  ✓ Extraídos dados de {len(dados_pdfs)} PDFs")
    else:
        df_pdfs = pd.DataFrame()
else:
    print(f"  ℹ Pasta '{caminho_pasta_pdfs}' não encontrada")
    df_pdfs = pd.DataFrame()


# RENOMEAÇÃO EM LOTE

print("\n Renomeando arquivos (exemplo simulado)...")

# Exemplo: adicionar data aos arquivos
arquivos_para_renomear = list(pasta_trabalho.glob("*.txt"))[:5]  # Primeiros 5 TXT

for arquivo in arquivos_para_renomear:
    data_modificacao = datetime.fromtimestamp(arquivo.stat().st_mtime)
    data_str = data_modificacao.strftime("%Y%m%d")
    novo_nome = f"{data_str}_{arquivo.name}"
    novo_caminho = arquivo.parent / novo_nome

    # Simula renomeação (descomente para executar)
    # arquivo.rename(novo_caminho)
    print(f"  {arquivo.name} → {novo_nome}")

if not arquivos_para_renomear:
    print("  Nenhum arquivo .txt encontrado para renomear")


# ORGANIZAÇÃO POR EXTENSÃO

print("\n  Organizando arquivos por extensão...")

# Mapeia extensões para pastas
mapa_extensoes = {
    ".xlsx": pasta_trabalho / "Excel",
    ".xls": pasta_trabalho / "Excel",
    ".pdf": pasta_trabalho / "PDF",
    ".txt": pasta_trabalho / "Texto",
    ".png": pasta_trabalho / "Imagens",
    ".jpg": pasta_trabalho / "Imagens",
    ".jpeg": pasta_trabalho / "Imagens",
    ".zip": pasta_trabalho / "Compactados",
    ".rar": pasta_trabalho / "Compactados"
}

arquivos_organizar = list(pasta_trabalho.glob("*"))
arquivos_movidos = 0

for arquivo in arquivos_organizar:
    if arquivo.is_file():
        ext = arquivo.suffix.lower()
        pasta_destino = mapa_extensoes.get(ext)

        if pasta_destino and pasta_destino.exists():
            destino = pasta_destino / arquivo.name

            # Simula movimentação (descomente para executar)
            # shutil.move(str(arquivo), str(destino))
            print(f"  {arquivo.name} → {pasta_destino.name}/")
            arquivos_movidos += 1

print(f"  Total: {arquivos_movidos} arquivo(s) seriam organizados")


# CÓPIA DE ARQUIVOS COM FILTRO

print("\n Copiando arquivos Python para backup...")

if pasta_backup.exists() or True:  # Simula existência
    arquivos_py = list(diretorio_atual.glob("*.py"))[:5]  # Primeiros 5

    for arquivo in arquivos_py:
        destino = pasta_backup / arquivo.name

        # Simula cópia (descomente para executar)
        # shutil.copy2(arquivo, destino)
        print(f"  ✓ {arquivo.name}")

    print(f"  Total: {len(arquivos_py)} arquivo(s) copiados")
else:
    print(f"  ℹ Pasta de backup não existe")


# COMPACTAÇÃO DE ARQUIVOS

print("\n  Criando arquivo ZIP...")

arquivo_zip = pasta_trabalho / "backup_arquivos.zip"
arquivos_compactar = list(diretorio_atual.glob("*.py"))[:3]  # Primeiros 3 Python

if arquivos_compactar:
    # Cria ZIP (simulado)
    # with zipfile.ZipFile(arquivo_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    #     for arquivo in arquivos_compactar:
    #         zipf.write(arquivo, arquivo.name)
    #         print(f"  + {arquivo.name}")

    print(f"  Seriam compactados {len(arquivos_compactar)} arquivos")
    print(f"  Destino: {arquivo_zip.name}")
else:
    print("  Nenhum arquivo para compactar")


# DESCOMPACTAÇÃO DE ARQUIVOS

print("\n Descompactando arquivos ZIP...")

zips_encontrados = list(diretorio_atual.glob("*.zip"))[:2]  # Primeiros 2

for zip_file in zips_encontrados:
    pasta_extracao = pasta_trabalho / zip_file.stem

    # Simula extração
    # with zipfile.ZipFile(zip_file, 'r') as zipf:
    #     zipf.extractall(pasta_extracao)

    print(f"  {zip_file.name} → {pasta_extracao.name}/")

if not zips_encontrados:
    print("  Nenhum arquivo ZIP encontrado")


# ANÁLISE DE ARQUIVOS DUPLICADOS (POR NOME)

print("\n Buscando possíveis duplicados...")

nomes_arquivos = {}
duplicados = []

for arquivo in arquivos:
    nome = arquivo.name.lower()
    if nome in nomes_arquivos:
        duplicados.append((nomes_arquivos[nome], arquivo))
    else:
        nomes_arquivos[nome] = arquivo

if duplicados:
    print(f"  Encontrados {len(duplicados)} possíveis duplicados:")
    for original, duplicado in duplicados[:5]:  # Primeiros 5
        print(f"    {original.name} ≈ {duplicado.name}")
else:
    print("  Nenhum duplicado encontrado")


# LIMPEZA DE ARQUIVOS TEMPORÁRIOS

print("\n Buscando arquivos temporários...")

padroes_temp = ["*.tmp", "*~", "*.bak", "*.temp"]
arquivos_temp = []

for padrao in padroes_temp:
    arquivos_temp.extend(list(diretorio_atual.glob(padrao)))

if arquivos_temp:
    print(f"  Encontrados {len(arquivos_temp)} arquivos temporários:")
    for temp in arquivos_temp[:5]:
        print(f"    {temp.name}")
        # Remover com send2trash (descomente para executar)
        # send2trash.send2trash(str(temp))
else:
    print("  Nenhum arquivo temporário encontrado")


# SALVAMENTO DE RELATÓRIO

print("\n Salvando relatório...")

output_excel = pasta_trabalho / "relatorio_arquivos.xlsx"
writer = pd.ExcelWriter(output_excel, engine="xlsxwriter")

# Aba 1: Tamanhos de arquivos
if not df_tamanhos.empty:
    df_tamanhos_sorted.to_excel(writer, sheet_name="Tamanhos", index=False)

# Aba 2: Dados extraídos de PDFs
if not df_pdfs.empty:
    df_pdfs.to_excel(writer, sheet_name="Dados_PDFs", index=False)

# Aba 3: Estatísticas gerais
estatisticas = pd.DataFrame([{
    "Total_Arquivos": len(arquivos),
    "Total_Pastas": len(pastas),
    "Total_PDFs": len(pdfs_encontrados),
    "Total_Excel": len(excel_encontrados),
    "Total_Python": len(py_encontrados),
    "Extensoes_Diferentes": len(extensoes),
    "Possíveis_Duplicados": len(duplicados),
    "Data_Analise": datetime.now()
}])
estatisticas.to_excel(writer, sheet_name="Estatisticas", index=False)

writer.close()
print(f"  ✓ Relatório salvo: {output_excel.name}")

print("\n PROCESSAMENTO CONCLUÍDO ")
