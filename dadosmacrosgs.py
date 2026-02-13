import re
import os
import requests
import pandas as pd


path_planilha = os.path.join("dados", "inputs ipea e SGS", "sgs_ipea_codigos_atualizado_v3.xlsx")
sheet_name = "codigos"
col_sgs = "sgs"
data_ini = "25/12/2015"
data_fim = "25/12/2025"
out_excel = r"sgs_series.xlsx"
out_nomes_csv = r"sgs_nomes.csv"

#  Leitura dos Códigos SGS 
print("Carregando códigos SGS do Excel...")
df_codigos = pd.read_excel(path_planilha, sheet_name=sheet_name)
s_codigos = (
    df_codigos[col_sgs].astype(str).str.strip()
    .replace(["", "nan", "None"], pd.NA).dropna()
)

# Converte para inteiros
sgs_lista = [int(x) for x in s_codigos if str(x).isdigit()]

# Remove duplicados mantendo ordem
sgs_codigos = []
seen = set()
for c in sgs_lista:
    if c not in seen:
        seen.add(c)
        sgs_codigos.append(c)

print(f"Total de códigos SGS: {len(sgs_codigos)}")


dados = {}        # codigo -> (nome, df_2col)
series_sgs = {}   # codigo -> nome

#  Loop pelos Códigos SGS 
for codigo in sgs_codigos:
    try:
        
        # Obtém Nome da Série via HTML Scraping
        
        url_metadados = (
            "https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do"
            f"?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada={codigo}"
        )
        r_meta = requests.get(url_metadados, timeout=30)
        r_meta.encoding = "latin1"
        tables = pd.read_html(r_meta.text)

        # Procura pelo nome da série nas tabelas HTML
        nome = None
        for t in tables:
            if t.shape[1] >= 2:
                col0 = t.iloc[:, 0].astype(str).str.strip().str.lower()
                hit = col0 == "nome"
                if hit.any():
                    nome = str(t.loc[hit, t.columns[1]].iloc[0]).strip()
                    break

        if not nome:
            nome = f"SGS_{codigo}"

        series_sgs[codigo] = nome
        print(f"{codigo} -> {nome}")

        
        # Baixa Dados da Série via API do BCB
        
        url_serie = (
            f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
            f"?formato=csv&dataInicial={data_ini}&dataFinal={data_fim}"
        )
        df_raw = pd.read_csv(url_serie, sep=";")

        # Processa colunas Data e Valor
        df_raw["Data"] = pd.to_datetime(df_raw["data"], dayfirst=True, errors="coerce")
        df_raw["Valor"] = pd.to_numeric(df_raw["valor"].astype(str).str.replace(",", "."), errors="coerce")

        # Seleciona apenas Data e Valor, ordenado
        df = df_raw[["Data", "Valor"]].sort_values("Data").reset_index(drop=True)

        # Renomeia coluna Valor com o nome da série
        df = df.rename(columns={"Valor": nome})

        # Armazena
        dados[codigo] = (nome, df)

    except Exception as e:
        print(f"{codigo}: {e} está com erro")

#  Salvamento do CSV de Nomes 
print("\nGerando CSV de nomes...")
df_nomes = pd.DataFrame([
    {"codigo_sgs": k, "nome_serie": v}
    for k, v in series_sgs.items()
])
df_nomes.to_csv(out_nomes_csv, index=False, encoding="utf-8")
print(f"CSV salvo: {out_nomes_csv}")

#  Criação do DataFrame Consolidado 
print("\nCriando DataFrame consolidado...")
consolidado = None
for codigo, (nome, df_serie) in dados.items():
    if consolidado is None:
        consolidado = df_serie.copy()
    else:
        consolidado = consolidado.merge(df_serie, on="Data", how="outer")

if consolidado is not None:
    consolidado = consolidado.sort_values("Data").reset_index(drop=True)

#  Criação do Resumo 
print("Gerando resumo...")
resumo = pd.DataFrame([
    {
        "Codigo": c,
        "Nome": series_sgs.get(c, f"SGS_{c}"),
        "Linhas": len(df),
        "Data_min": df["Data"].min(),
        "Data_max": df["Data"].max()
    }
    for c, (_, df) in dados.items()
]).sort_values("Codigo")

#  Salvamento no Excel 
print("\nGerando arquivo Excel...")
writer = pd.ExcelWriter(out_excel, engine="xlsxwriter", datetime_format="yyyy-mm-dd", date_format="yyyy-mm-dd")

# Salva aba Resumo
resumo.to_excel(writer, sheet_name="Resumo", index=False)

# Salva aba Consolidado
if consolidado is not None:
    consolidado.to_excel(writer, sheet_name="Consolidado", index=False)

# Salva uma aba por série
used = set(["Resumo", "Consolidado"])
for codigo, (nome, df_serie) in dados.items():
    # Sanitiza nome da aba (remove caracteres especiais do Excel)
    base_name = re.sub(r"[\[\]\:\*\?\/\\]", " ", str(f"{codigo}_{nome}"))
    base_name = re.sub(r"\s+", " ", base_name).strip()
    base_name = base_name[:31] if base_name else "sheet"

    # Garante nome único
    sheet = base_name
    i = 2
    while sheet in used:
        suf = f"_{i}"
        sheet = (base_name[:31-len(suf)] + suf)[:31]
        i += 1
    used.add(sheet)

    # Salva aba
    df_serie.to_excel(writer, sheet_name=sheet, index=False)

# Fecha o arquivo Excel
writer.close()
print(f"Excel salvo: {out_excel}")
print("\nProcessamento concluído.")
