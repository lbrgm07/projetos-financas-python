import numpy as np
import pandas as pd


data_ref = "2026-01-05"

#  Leitura e Filtragem dos Dados 
dfa = pd.read_csv('rendimento-resgatar.csv', sep=';')
df = dfa[dfa['Título'].str.startswith('Tesouro Prefixado 2')]
df2 = dfa[dfa['Título'].str.startswith('Tesouro IPCA+ 2')].copy()
df.columns = ['Titulo', 'YTM', 'Preço', 'Data Vencimento']
df2.columns = ['Titulo', 'YTM', 'Preço', 'Data Vencimento']
print(df2)

#  Limpeza e Formatação do DataFrame Prefixado (df) 
df["Preço"] = (
    df["Preço"].astype(str)
    .str.replace(r"R\$", "", regex=True)
    .str.replace("\xa0", " ", regex=False)
    .str.replace(" ", "", regex=False)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False)
)
df["Preço"] = pd.to_numeric(df["Preço"], errors="coerce")
df["YTM"] = df["YTM"].astype(str).str.upper().str.extract(r"(-?\d+(?:[.,]\d+)?)\s*%")[0]
df["YTM"] = (
    df["YTM"].astype(str)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False)
)
df["YTM"] = pd.to_numeric(df["YTM"], errors="coerce") / 100.0

# Limpeza e Formatação do DataFrame IPCA+ (df2) 
df2["Preço"] = (
    df2["Preço"].astype(str)
    .str.replace(r"R\$", "", regex=True)
    .str.replace("\xa0", " ", regex=False)
    .str.replace(" ", "", regex=False)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False)
)
df2["Preço"] = pd.to_numeric(df2["Preço"], errors="coerce")
df2["YTM"] = df2["YTM"].astype(str).str.upper().str.extract(r"(-?\d+(?:[.,]\d+)?)\s*%")[0]
df2["YTM"] = (
    df2["YTM"].astype(str)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False)
)
df2["YTM"] = pd.to_numeric(df2["YTM"], errors="coerce") / 100.0

print(df, df2)

#  Criação de Datas de Cupons e Conversão de Datas 
pagamento_cupons_prefixado = [f'{d}{ano}' for ano in range(2026, 2036) for d in ('01/01/', '01/07/')]
df_int = pd.DataFrame({'Data': pagamento_cupons_prefixado})
df_int['Data'] = pd.to_datetime(df_int['Data'], dayfirst=True)
df['Data Vencimento'] = pd.to_datetime(df['Data Vencimento'], dayfirst=True)

pagamento_cupons_ipca = [f'{d}{ano}' for ano in range(2026, 2036) for d in ('15/02/', '15/08/')]
df_int2 = pd.DataFrame({'Data': pagamento_cupons_ipca})
df_int2['Data'] = pd.to_datetime(df_int2['Data'], dayfirst=True)
df2['Data Vencimento'] = pd.to_datetime(df2['Data Vencimento'], dayfirst=True)

print(pagamento_cupons_prefixado)

#  Cálculo dos Discount Factors (DF) 
df['DF'] = df['Preço'] / 1000
df2['DF'] = df2['Preço'] / 4598.223665

#  Interpolação Linear dos DFs (em escala logarítmica) 
x1 = df["Data Vencimento"].astype("int64")
y1 = np.log(df['DF'].values)
x2 = df2["Data Vencimento"].astype("int64")
y2 = np.log(df2['DF'].values)
df_int['DF'] = np.exp(np.interp(df_int['Data'].astype('int64'), x1, y1))
df_int2['DF'] = np.exp(np.interp(df_int2['Data'].astype('int64'), x2, y2))

print(df_int, df_int2)

#  Processamento da Curva Nominal (df_int) 
# Cópia e ordenação
nom = df_int.copy()
nom["Data"] = pd.to_datetime(nom["Data"])
nom = nom.sort_values("Data").reset_index(drop=True)

# Cálculo de dias úteis e taxas zero
refD = np.datetime64(pd.Timestamp(data_ref).date(), "D")
dD = nom["Data"].values.astype("datetime64[D]")
du = np.busday_count(refD, dD)
t = du / 252.0

nom["DU"] = du
nom["t"] = t
nom["zero_aa"] = np.where(t > 0, np.exp(-np.log(nom["DF"].to_numpy()) / t) - 1, np.nan)

#  Processamento da Curva Real (df_int2) 
# Cópia e ordenação
real = df_int2.copy()
real["Data"] = pd.to_datetime(real["Data"])
real = real.sort_values("Data").reset_index(drop=True)

# Cálculo de dias úteis e taxas zero
refD_real = np.datetime64(pd.Timestamp(data_ref).date(), "D")
dD_real = real["Data"].values.astype("datetime64[D]")
du_real = np.busday_count(refD_real, dD_real)
t_real = du_real / 252.0

real["DU"] = du_real
real["t"] = t_real
real["zero_aa"] = np.where(t_real > 0, np.exp(-np.log(real["DF"].to_numpy()) / t_real) - 1, np.nan)

#  Cálculo do Breakeven de Inflação
# Criar datas comuns (união das datas de ambas as curvas)
datas_comuns = pd.DataFrame({
    'Data': sorted(set(df_int['Data'].tolist()) | set(df_int2['Data'].tolist()))
})

# Interpolar DFs da curva nominal para as datas comuns
x_nom = df_int["Data"].astype("int64")
y_nom = np.log(df_int['DF'].values)
datas_comuns['DF_nom'] = np.exp(np.interp(datas_comuns['Data'].astype('int64'), x_nom, y_nom))

# Interpolar DFs da curva real para as datas comuns
x_real = df_int2["Data"].astype("int64")
y_real = np.log(df_int2['DF'].values)
datas_comuns['DF_real'] = np.exp(np.interp(datas_comuns['Data'].astype('int64'), x_real, y_real))

# Criar DataFrame de breakeven
be = datas_comuns.copy()

# Cálculo de dias úteis e breakeven
refD_be = np.datetime64(pd.Timestamp(data_ref).date(), "D")
dD_be = be["Data"].values.astype("datetime64[D]")
du_be = np.busday_count(refD_be, dD_be)
t_be = du_be / 252.0

be["DU"] = du_be
be["t"] = t_be
be["breakeven_aa"] = np.where(
    t_be > 0,
    np.exp((np.log(be["DF_real"]) - np.log(be["DF_nom"])) / t_be) - 1,
    np.nan
)

#  cria excel 
writer = pd.ExcelWriter("curvas_DF.xlsx", engine="openpyxl")
nom.to_excel(writer, sheet_name="DF_nominal", index=False)
real.to_excel(writer, sheet_name="DF_real", index=False)
be.to_excel(writer, sheet_name="Inflacao_implicita", index=False)
writer.close()

print("OK: curvas_DF.xlsx gerado com 3 abas (DF_nominal, DF_real, Inflacao_implicita).")
