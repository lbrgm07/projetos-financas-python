from pathlib import Path
import pandas as pd
import tabula

# Mapeamento de prefixo do arquivo -> páginas a extrair
PAGES_MAP = {
    'De': '10-17',
}
DEFAULT_PAGES = '14-27'

path = Path("pdfs_demonstracoes")  # Altere para a pasta com os PDFs de demonstrações financeiras
pdf_files = list(path.glob("*.pdf"))

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

for pdf_path in pdf_files:
    out_xlsx = path / f"tabelas_{pdf_path.stem}.xlsx"
    print(f"\nProcessando: {pdf_path.name}")

    pages = DEFAULT_PAGES
    for prefix, pg in PAGES_MAP.items():
        if pdf_path.stem.startswith(prefix):
            pages = pg
            break

    try:
        tables = tabula.read_pdf(
            str(pdf_path),
            pages=pages,
            multiple_tables=True,
            stream=True,
            encoding="utf-8",
        )
    except Exception as e:
        print(f"  Erro ao ler {pdf_path.name}: {e}")
        continue

    # filtra tabelas vazias
    tables = [df for df in tables if not df.empty]

    if not tables:
        print("  Nenhuma tabela encontrada.")
        continue

    with pd.ExcelWriter(out_xlsx, engine="openpyxl") as writer:
        for i, df in enumerate(tables, start=1):
            sheet = f'Tabela{i}'
            df.to_excel(writer, sheet_name=sheet, index=False)

    print(f"  Salvo: {out_xlsx} ({len(tables)} tabelas)")