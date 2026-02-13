import os
from copy import copy
from openpyxl import load_workbook, Workbook
from openpyxl.utils.cell import range_boundaries, coordinate_to_tuple

#  Configurações para Cópia de Range 
executar_copia_range = True  # Alterar para True para executar
arq_src_range = "origem.xlsx"
aba_src_range = "Aba1"
rng_src = "B2:F20"
arq_dst_range = "destino_range.xlsx"
aba_dst_range = "AbaDestino"
cel_dst = "A1"

#  Configurações para Cópia de Aba 
executar_copia_aba = True  # Alterar para True para executar
arq_src_aba = "origem.xlsx"
aba_src_aba = "Aba1"
arq_dst_aba = "destino_aba.xlsx"
nova_aba = "Aba1_copia"  # Nome da nova aba (None para usar o nome original)


# CÓPIA DE RANGE - Copia um range específico de células

if executar_copia_range:
    print(f"Copiando range {rng_src} de {arq_src_range}[{aba_src_range}] para {arq_dst_range}[{aba_dst_range}]...")

    # Carrega workbook de origem
    wb1 = load_workbook(arq_src_range)
    ws1 = wb1[aba_src_range]

    # Carrega ou cria workbook de destino
    if os.path.exists(arq_dst_range):
        wb2 = load_workbook(arq_dst_range)
    else:
        wb2 = Workbook()

    # Seleciona ou cria aba de destino
    if aba_dst_range in wb2.sheetnames:
        ws2 = wb2[aba_dst_range]
    else:
        ws2 = wb2.create_sheet(aba_dst_range)

    # Obtém limites do range de origem
    min_col, min_row, max_col, max_row = range_boundaries(rng_src)

    # Obtém posição da célula de destino
    dst_row0, dst_col0 = coordinate_to_tuple(cel_dst)

    # Copia célula por célula do range
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            src = ws1.cell(row=r, column=c)
            dst = ws2.cell(row=dst_row0 + (r - min_row), column=dst_col0 + (c - min_col))

            # Copia valor
            dst.value = src.value

            # Copia formatação se existir
            if src.has_style:
                dst._style = copy(src._style)
                dst.number_format = src.number_format
                dst.font = copy(src.font)
                dst.fill = copy(src.fill)
                dst.border = copy(src.border)
                dst.alignment = copy(src.alignment)
                dst.protection = copy(src.protection)

    # Salva workbook de destino
    wb2.save(arq_dst_range)
    print(f"OK: Range copiado para {arq_dst_range}")


# CÓPIA DE ABA - Copia uma aba inteira

if executar_copia_aba:
    print(f"Copiando aba {aba_src_aba} de {arq_src_aba} para {arq_dst_aba}...")

    # Carrega workbook de origem
    wb1_aba = load_workbook(arq_src_aba)
    ws1_aba = wb1_aba[aba_src_aba]

    # Carrega ou cria workbook de destino
    if os.path.exists(arq_dst_aba):
        wb2_aba = load_workbook(arq_dst_aba)
    else:
        wb2_aba = Workbook()

    # Define nome da nova aba
    nome_aba = nova_aba if nova_aba else aba_src_aba

    # Remove aba se já existir
    if nome_aba in wb2_aba.sheetnames:
        del wb2_aba[nome_aba]

    # Cria nova aba
    ws2_aba = wb2_aba.create_sheet(nome_aba)

    # Copia todas as linhas e células
    for row in ws1_aba.iter_rows():
        for src in row:
            dst = ws2_aba.cell(row=src.row, column=src.col_idx)

            # Copia valor
            dst.value = src.value

            # Copia formatação se existir
            if src.has_style:
                dst._style = copy(src._style)
                dst.number_format = src.number_format
                dst.font = copy(src.font)
                dst.fill = copy(src.fill)
                dst.border = copy(src.border)
                dst.alignment = copy(src.alignment)
                dst.protection = copy(src.protection)

    # Remove aba padrão "Sheet" se estiver vazia
    if "Sheet" in wb2_aba.sheetnames and len(wb2_aba.sheetnames) > 1:
        sheet_padrao = wb2_aba["Sheet"]
        if sheet_padrao.max_row == 1 and sheet_padrao.max_column == 1 and sheet_padrao["A1"].value is None:
            del wb2_aba["Sheet"]

    # Salva workbook de destino
    wb2_aba.save(arq_dst_aba)
    print(f"OK: Aba copiada para {arq_dst_aba}")

print("Processamento concluído.")
