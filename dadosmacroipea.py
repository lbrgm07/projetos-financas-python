import re
import os
import time
import requests
import pandas as pd
from urllib.parse import quote

path_planilha = os.path.join("dados", "inputs ipea e SGS", "sgs_ipea_codigos_atualizado_v3.xlsx")
sheet_name = "codigos"
col_ipea = "ipea"
out_excel = r"ipea_series.xlsx"
out_nomes_csv = r"ipea_nomes.csv"
sleep_sec = 0.1

#  Leitura dos Códigos IPEA 
print("Carregando códigos IPEA...")
df_codigos = pd.read_excel(path_planilha, sheet_name=sheet_name)
s_codigos = (
    df_codigos[col_ipea].astype(str).str.strip()
    .replace(["", "nan", "None"], pd.NA).dropna()
)

# Remove duplicados mantendo ordem
ipea_codes = []
seen = set()
for c in s_codigos.tolist():
    if c not in seen:
        seen.add(c)
        ipea_codes.append(c)

print(f"Total de códigos IPEA: {len(ipea_codes)}")


ipea_sheets = {}  # codigo -> (nome, df_2col)
ipea_names = {}   # codigo -> nome

#  Loop pelos Códigos IPEA 
for codigo in ipea_codes:
    try:
        
        # Obtém Metadados da Série
        
        cod_escaped = quote(codigo, safe="")
        url_meta = f"http://ipeadata.gov.br/api/odata4/Metadados('{cod_escaped}')"
        r_meta = requests.get(url_meta, timeout=30)
        r_meta.raise_for_status()
        meta = r_meta.json()

        
        # Extrai Nome da Série dos Metadados
        
        nome = None
        candidatos = ["SERNOME", "NOME", "TITULO", "SERTITULO", "SERIE"]
        for k in candidatos:
            if k in meta and isinstance(meta[k], str) and meta[k].strip():
                nome = meta[k].strip()
                break

        if not nome:
            for k, v in meta.items():
                if "NOME" in str(k).upper() and isinstance(v, str) and v.strip():
                    nome = v.strip()
                    break

        if not nome:
            nome = f"IPEA_{codigo}"

        ipea_names[codigo] = nome

        
        # Obtém Valores da Série
        
        url_serie = f"http://ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{cod_escaped}')"
        r_serie = requests.get(url_serie, timeout=30)
        r_serie.raise_for_status()
        data = r_serie.json()

        if not data or "value" not in data:
            print(f"[{codigo}] sem 'value' — pulando.")
            continue

        df_raw = pd.DataFrame(data["value"])
        if df_raw.empty:
            print(f"[{codigo}] vazio — pulando.")
            continue

        
        # Normaliza DataFrame (Data e Valor)
        
        df = df_raw.copy()

        # Procura coluna de data
        col_data = None
        for c in ["VALDATA", "Data", "DATA", "valdata"]:
            if c in df.columns:
                col_data = c
                break

        if col_data:
            s_data = pd.to_datetime(df[col_data], errors="coerce", utc=True)
            try:
                s_data = s_data.dt.tz_convert("America/Sao_Paulo")
            except Exception:
                pass
            s_data = s_data.dt.tz_localize(None)
            df["Data"] = s_data
            if col_data != "Data":
                df = df.drop(columns=[col_data])

        # Procura coluna de valor
        col_val = None
        for c in ["VALVALOR", "Valor", "VALOR", "valvalor"]:
            if c in df.columns:
                col_val = c
                break

        if col_val:
            df["Valor"] = pd.to_numeric(df[col_val], errors="coerce")
            if col_val != "Valor":
                df = df.drop(columns=[col_val])

        # Mantém apenas Data e Valor, ordenado
        df = df[["Data", "Valor"]].sort_values("Data").reset_index(drop=True)

        # Renomeia coluna Valor com o nome da série
        df = df.rename(columns={"Valor": nome})

        # Armazena
        ipea_sheets[codigo] = (nome, df)
        print(f"[{codigo}] {nome}: {len(df)} linhas.")

        # Sleep entre requisições
        if sleep_sec:
            time.sleep(sleep_sec)

    except Exception as e:
        print(f"[{codigo}] erro: {e}")

#  Salvamento do CSV de Nomes 
print("\nGerando CSV de nomes...")
df_nomes = pd.DataFrame([
    {"codigo_ipea": k, "nome_serie": v}
    for k, v in ipea_names.items()
])
df_nomes.to_csv(out_nomes_csv, index=False, encoding="utf-8")
print(f"CSV salvo: {out_nomes_csv}")

#  Criação do DataFrame Consolidado 
print("\nCriando DataFrame consolidado...")
consolidado = None
for codigo, (nome, df_serie) in ipea_sheets.items():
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
        "Nome": ipea_names.get(c, f"IPEA_{c}"),
        "Linhas": len(df),
        "Data_min": df["Data"].min(),
        "Data_max": df["Data"].max()
    }
    for c, (_, df) in ipea_sheets.items()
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
for codigo, (nome, df_serie) in ipea_sheets.items():
    # Normaliza nome da aba (remove caracteres especiais)
    base_name = re.sub(r"[^A-Za-z0-9_]+", "_", str(f"{codigo}_{nome}"))
    base_name = base_name[:31] if base_name else "Sheet"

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
