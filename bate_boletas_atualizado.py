import pandas as pd
import numpy as np
import configparser
import os
import sys

# ---------------- Carrega Configurações ----------------
# Determina o diretório do script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(BASE_DIR, "config.ini")

# Verifica se o config.ini existe
if not os.path.exists(config_path):
    print("❌ ERRO: Arquivo 'config.ini' não encontrado!")
    print("\n📋 Para configurar:")
    print("   1. Copie o arquivo 'config.example.ini' e renomeie para 'config.ini'")
    print("   2. Edite o 'config.ini' com os caminhos corretos da sua máquina")
    print(f"\n📁 Procurado em: {config_path}")
    sys.exit(1)

# Lê o arquivo de configuração
config = configparser.ConfigParser()
config.read(config_path, encoding='utf-8')

# Extrai caminhos
caminho_interno = config.get('Paths', 'interno')
caminho_corretora_a = config.get('Paths', 'corretora_a')
caminho_corretora_b = config.get('Paths', 'corretora_b')
caminho_corretora_c = config.get('Paths', 'corretora_c')

# Extrai tolerâncias
tol_qty = config.getfloat('Tolerances', 'tol_qty')
tol_preco = config.getfloat('Tolerances', 'tol_preco')

print("✅ Configuração carregada com sucesso!")
print(f"   - Interno: {caminho_interno}")
print(f"   - Corretora A: {caminho_corretora_a}")
print(f"   - Corretora B: {caminho_corretora_b}")
print(f"   - Corretora C: {caminho_corretora_c}")
print(f"   - Tolerâncias: qty={tol_qty}, preco={tol_preco}\n")

# Mapa para normalizar side
mapa_side = {
    "C": "BUY",
    "COMPRA": "BUY",
    "BUY": "BUY",
    "B": "BUY",
    "V": "SELL",
    "VENDA": "SELL",
    "SELL": "SELL",
    "S": "SELL",
}

# Mapa para renomear colunas
rename_map = {
    "produto": "ticker",
    "ticker": "ticker",
    "compra/venda": "side",
    "side": "side",
    "account number": "account_number",
    "account_number": "account_number",
    "qty": "qty",
    "quantity": "qty",
    "price": "price",
    "preco": "price",
    "broker": "broker",
    "corretora": "broker",
}

# ---------------- Carrega Planilha Interno ----------------
df_interno = pd.read_excel(caminho_interno) if caminho_interno.lower().endswith(".xlsx") else pd.read_csv(caminho_interno)
df_interno.columns = df_interno.columns.astype(str).str.strip().str.lower()
df_interno = df_interno.rename(columns=rename_map)
df_interno = df_interno.applymap(lambda x: x.strip() if isinstance(x, str) else x)
if "ticker" in df_interno.columns:
    df_interno["ticker"] = df_interno["ticker"].astype(str).str.strip().str.upper()
if "broker" in df_interno.columns:
    df_interno["broker"] = df_interno["broker"].astype(str).str.strip().str.upper()
if "qty" in df_interno.columns:
    df_interno["qty"] = pd.to_numeric(df_interno["qty"], errors="coerce")
if "price" in df_interno.columns:
    df_interno["price"] = pd.to_numeric(df_interno["price"], errors="coerce")

# ---------------- Carrega Planilha Corretora A ----------------
df_a = pd.read_excel(caminho_corretora_a) if caminho_corretora_a.lower().endswith(".xlsx") else pd.read_csv(caminho_corretora_a)
df_a.columns = df_a.columns.astype(str).str.strip().str.lower()
df_a = df_a.rename(columns=rename_map)
df_a = df_a.applymap(lambda x: x.strip() if isinstance(x, str) else x)
if "ticker" in df_a.columns:
    df_a["ticker"] = df_a["ticker"].astype(str).str.strip().str.upper()
if "broker" in df_a.columns:
    df_a["broker"] = df_a["broker"].astype(str).str.strip().str.upper()
if "qty" in df_a.columns:
    df_a["qty"] = pd.to_numeric(df_a["qty"], errors="coerce")
if "price" in df_a.columns:
    df_a["price"] = pd.to_numeric(df_a["price"], errors="coerce")

# ---------------- Carrega Planilha Corretora B ----------------
df_b = pd.read_excel(caminho_corretora_b) if caminho_corretora_b.lower().endswith(".xlsx") else pd.read_csv(caminho_corretora_b)
df_b.columns = df_b.columns.astype(str).str.strip().str.lower()
df_b = df_b.rename(columns=rename_map)
df_b = df_b.applymap(lambda x: x.strip() if isinstance(x, str) else x)
if "ticker" in df_b.columns:
    df_b["ticker"] = df_b["ticker"].astype(str).str.strip().str.upper()
if "broker" in df_b.columns:
    df_b["broker"] = df_b["broker"].astype(str).str.strip().str.upper()
if "qty" in df_b.columns:
    df_b["qty"] = pd.to_numeric(df_b["qty"], errors="coerce")
if "price" in df_b.columns:
    df_b["price"] = pd.to_numeric(df_b["price"], errors="coerce")

# ---------------- Carrega Planilha Corretora C ----------------
df_c = pd.read_excel(caminho_corretora_c) if caminho_corretora_c.lower().endswith(".xlsx") else pd.read_csv(caminho_corretora_c)
df_c.columns = df_c.columns.astype(str).str.strip().str.lower()
df_c = df_c.rename(columns=rename_map)
df_c = df_c.applymap(lambda x: x.strip() if isinstance(x, str) else x)
if "ticker" in df_c.columns:
    df_c["ticker"] = df_c["ticker"].astype(str).str.strip().str.upper()
if "broker" in df_c.columns:
    df_c["broker"] = df_c["broker"].astype(str).str.strip().str.upper()
if "qty" in df_c.columns:
    df_c["qty"] = pd.to_numeric(df_c["qty"], errors="coerce")
if "price" in df_c.columns:
    df_c["price"] = pd.to_numeric(df_c["price"], errors="coerce")

# Filtra interno por broker
df_interno_a = df_interno[df_interno["broker"] == "CASA A"]
df_interno_b = df_interno[df_interno["broker"] == "CASA B"]
df_interno_c = df_interno[df_interno["broker"] == "CASA C"]


# ============================================================
# CONCILIAÇÃO CASA A - POR PREÇO MÉDIO
# ============================================================
chaves_preco = ["ticker", "side", "account_number"]

# Copia e normaliza side
interno_a_preco = df_interno_a.copy()
corretora_a_preco = df_a.copy()

if "side" in interno_a_preco.columns:
    s = interno_a_preco["side"].astype(str).str.strip().str.upper()
    interno_a_preco["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_a_preco.columns:
    s = corretora_a_preco["side"].astype(str).str.strip().str.upper()
    corretora_a_preco["side"] = s.map(mapa_side).fillna(s)

# Agrupamento interno
interno_a_preco = interno_a_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
interno_a_preco["_notional"] = interno_a_preco["price"] * interno_a_preco["qty"]
interno_grouped_a = interno_a_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_interno=("qty", "sum"),
    Notional_interno=("_notional", "sum")
)
interno_grouped_a["Preco_medio_interno"] = np.where(
    interno_grouped_a["Qty_interno"] != 0,
    interno_grouped_a["Notional_interno"] / interno_grouped_a["Qty_interno"],
    0
)

# Agrupamento corretora
corretora_a_preco = corretora_a_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
corretora_a_preco["_notional"] = corretora_a_preco["price"] * corretora_a_preco["qty"]
corretora_grouped_a = corretora_a_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_corretora=("qty", "sum"),
    Notional_corretora=("_notional", "sum")
)
corretora_grouped_a["Preco_medio_corretora"] = np.where(
    corretora_grouped_a["Qty_corretora"] != 0,
    corretora_grouped_a["Notional_corretora"] / corretora_grouped_a["Qty_corretora"],
    0
)

# Merge
merged_a = pd.merge(interno_grouped_a, corretora_grouped_a, on=chaves_preco, how="outer", indicator=True)

# Fill NaNs
for col in ["Qty_interno", "Qty_corretora", "Preco_medio_interno", "Preco_medio_corretora"]:
    merged_a[col] = merged_a[col].fillna(0)

# Diferenças
merged_a["Diferenca_Qty"] = (merged_a["Qty_interno"] - merged_a["Qty_corretora"]).abs()
merged_a["Diferenca_Preco_Rel"] = 0.0
mask_a = (merged_a["Preco_medio_interno"] != 0) & (merged_a["Preco_medio_corretora"] != 0)
merged_a.loc[mask_a, "Diferenca_Preco_Rel"] = (
    (merged_a.loc[mask_a, "Preco_medio_interno"] - merged_a.loc[mask_a, "Preco_medio_corretora"]).abs()
    / ((merged_a.loc[mask_a, "Preco_medio_interno"] + merged_a.loc[mask_a, "Preco_medio_corretora"]) / 2)
)

# Divergências
divergencias_a = merged_a[(merged_a["Diferenca_Qty"] > tol_qty) | (merged_a["Diferenca_Preco_Rel"] > tol_preco)].copy()
divergencias_a.to_excel("divergencias_corretora_a.xlsx", index=False)


# ============================================================
# CONCILIAÇÃO CASA A - POR QTY TOTAIS
# ============================================================
chaves_qty = ["ticker", "account_number"]

# Copia e normaliza
interno_a_qty = df_interno_a.copy()
corretora_a_qty = df_a.copy()

if "side" in interno_a_qty.columns:
    s = interno_a_qty["side"].astype(str).str.strip().str.upper()
    interno_a_qty["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_a_qty.columns:
    s = corretora_a_qty["side"].astype(str).str.strip().str.upper()
    corretora_a_qty["side"] = s.map(mapa_side).fillna(s)

# Pivot interno
interno_a_qty = interno_a_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_interno_a = interno_a_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_interno_a.columns:
    pivot_interno_a["BUY"] = 0.0
if "SELL" not in pivot_interno_a.columns:
    pivot_interno_a["SELL"] = 0.0

pivot_interno_a = pivot_interno_a.rename(columns={"BUY": "Qty_buy_interno", "SELL": "Qty_sell_interno"})
pivot_interno_a["Qty_total_interno"] = pivot_interno_a["Qty_buy_interno"] + pivot_interno_a["Qty_sell_interno"]
pivot_interno_a["Qty_net_interno"] = pivot_interno_a["Qty_buy_interno"] - pivot_interno_a["Qty_sell_interno"]

# Pivot corretora
corretora_a_qty = corretora_a_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_corretora_a = corretora_a_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_corretora_a.columns:
    pivot_corretora_a["BUY"] = 0.0
if "SELL" not in pivot_corretora_a.columns:
    pivot_corretora_a["SELL"] = 0.0

pivot_corretora_a = pivot_corretora_a.rename(columns={"BUY": "Qty_buy_corretora", "SELL": "Qty_sell_corretora"})
pivot_corretora_a["Qty_total_corretora"] = pivot_corretora_a["Qty_buy_corretora"] + pivot_corretora_a["Qty_sell_corretora"]
pivot_corretora_a["Qty_net_corretora"] = pivot_corretora_a["Qty_buy_corretora"] - pivot_corretora_a["Qty_sell_corretora"]

# Merge
merged_qty_a = pd.merge(pivot_interno_a, pivot_corretora_a, on=chaves_qty, how="outer", indicator=True)

# Fill 0
for col in ["Qty_buy_interno", "Qty_sell_interno", "Qty_total_interno", "Qty_net_interno",
            "Qty_buy_corretora", "Qty_sell_corretora", "Qty_total_corretora", "Qty_net_corretora"]:
    merged_qty_a[col] = merged_qty_a[col].fillna(0)

# Diffs
merged_qty_a["Diff_buy_abs"] = (merged_qty_a["Qty_buy_interno"] - merged_qty_a["Qty_buy_corretora"]).abs()
merged_qty_a["Diff_sell_abs"] = (merged_qty_a["Qty_sell_interno"] - merged_qty_a["Qty_sell_corretora"]).abs()
merged_qty_a["Diff_total_abs"] = (merged_qty_a["Qty_total_interno"] - merged_qty_a["Qty_total_corretora"]).abs()
merged_qty_a["Diff_net_abs"] = (merged_qty_a["Qty_net_interno"] - merged_qty_a["Qty_net_corretora"]).abs()

# Divergências
div_qty_a = merged_qty_a[(merged_qty_a["Diff_buy_abs"] > tol_qty) | (merged_qty_a["Diff_sell_abs"] > tol_qty)].copy()
div_qty_a.to_excel("divergencias_qty_corretora_a.xlsx", index=False)


# ============================================================
# CONCILIAÇÃO CASA B - POR PREÇO MÉDIO
# ============================================================
interno_b_preco = df_interno_b.copy()
corretora_b_preco = df_b.copy()

if "side" in interno_b_preco.columns:
    s = interno_b_preco["side"].astype(str).str.strip().str.upper()
    interno_b_preco["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_b_preco.columns:
    s = corretora_b_preco["side"].astype(str).str.strip().str.upper()
    corretora_b_preco["side"] = s.map(mapa_side).fillna(s)

interno_b_preco = interno_b_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
interno_b_preco["_notional"] = interno_b_preco["price"] * interno_b_preco["qty"]
interno_grouped_b = interno_b_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_interno=("qty", "sum"),
    Notional_interno=("_notional", "sum")
)
interno_grouped_b["Preco_medio_interno"] = np.where(
    interno_grouped_b["Qty_interno"] != 0,
    interno_grouped_b["Notional_interno"] / interno_grouped_b["Qty_interno"],
    0
)

corretora_b_preco = corretora_b_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
corretora_b_preco["_notional"] = corretora_b_preco["price"] * corretora_b_preco["qty"]
corretora_grouped_b = corretora_b_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_corretora=("qty", "sum"),
    Notional_corretora=("_notional", "sum")
)
corretora_grouped_b["Preco_medio_corretora"] = np.where(
    corretora_grouped_b["Qty_corretora"] != 0,
    corretora_grouped_b["Notional_corretora"] / corretora_grouped_b["Qty_corretora"],
    0
)

merged_b = pd.merge(interno_grouped_b, corretora_grouped_b, on=chaves_preco, how="outer", indicator=True)

for col in ["Qty_interno", "Qty_corretora", "Preco_medio_interno", "Preco_medio_corretora"]:
    merged_b[col] = merged_b[col].fillna(0)

merged_b["Diferenca_Qty"] = (merged_b["Qty_interno"] - merged_b["Qty_corretora"]).abs()
merged_b["Diferenca_Preco_Rel"] = 0.0
mask_b = (merged_b["Preco_medio_interno"] != 0) & (merged_b["Preco_medio_corretora"] != 0)
merged_b.loc[mask_b, "Diferenca_Preco_Rel"] = (
    (merged_b.loc[mask_b, "Preco_medio_interno"] - merged_b.loc[mask_b, "Preco_medio_corretora"]).abs()
    / ((merged_b.loc[mask_b, "Preco_medio_interno"] + merged_b.loc[mask_b, "Preco_medio_corretora"]) / 2)
)

divergencias_b = merged_b[(merged_b["Diferenca_Qty"] > tol_qty) | (merged_b["Diferenca_Preco_Rel"] > tol_preco)].copy()
divergencias_b.to_excel("divergencias_corretora_b.xlsx", index=False)


# ============================================================
# CONCILIAÇÃO CASA B - POR QTY TOTAIS
# ============================================================
interno_b_qty = df_interno_b.copy()
corretora_b_qty = df_b.copy()

if "side" in interno_b_qty.columns:
    s = interno_b_qty["side"].astype(str).str.strip().str.upper()
    interno_b_qty["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_b_qty.columns:
    s = corretora_b_qty["side"].astype(str).str.strip().str.upper()
    corretora_b_qty["side"] = s.map(mapa_side).fillna(s)

interno_b_qty = interno_b_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_interno_b = interno_b_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_interno_b.columns:
    pivot_interno_b["BUY"] = 0.0
if "SELL" not in pivot_interno_b.columns:
    pivot_interno_b["SELL"] = 0.0

pivot_interno_b = pivot_interno_b.rename(columns={"BUY": "Qty_buy_interno", "SELL": "Qty_sell_interno"})
pivot_interno_b["Qty_total_interno"] = pivot_interno_b["Qty_buy_interno"] + pivot_interno_b["Qty_sell_interno"]
pivot_interno_b["Qty_net_interno"] = pivot_interno_b["Qty_buy_interno"] - pivot_interno_b["Qty_sell_interno"]

corretora_b_qty = corretora_b_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_corretora_b = corretora_b_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_corretora_b.columns:
    pivot_corretora_b["BUY"] = 0.0
if "SELL" not in pivot_corretora_b.columns:
    pivot_corretora_b["SELL"] = 0.0

pivot_corretora_b = pivot_corretora_b.rename(columns={"BUY": "Qty_buy_corretora", "SELL": "Qty_sell_corretora"})
pivot_corretora_b["Qty_total_corretora"] = pivot_corretora_b["Qty_buy_corretora"] + pivot_corretora_b["Qty_sell_corretora"]
pivot_corretora_b["Qty_net_corretora"] = pivot_corretora_b["Qty_buy_corretora"] - pivot_corretora_b["Qty_sell_corretora"]

merged_qty_b = pd.merge(pivot_interno_b, pivot_corretora_b, on=chaves_qty, how="outer", indicator=True)

for col in ["Qty_buy_interno", "Qty_sell_interno", "Qty_total_interno", "Qty_net_interno",
            "Qty_buy_corretora", "Qty_sell_corretora", "Qty_total_corretora", "Qty_net_corretora"]:
    merged_qty_b[col] = merged_qty_b[col].fillna(0)

merged_qty_b["Diff_buy_abs"] = (merged_qty_b["Qty_buy_interno"] - merged_qty_b["Qty_buy_corretora"]).abs()
merged_qty_b["Diff_sell_abs"] = (merged_qty_b["Qty_sell_interno"] - merged_qty_b["Qty_sell_corretora"]).abs()
merged_qty_b["Diff_total_abs"] = (merged_qty_b["Qty_total_interno"] - merged_qty_b["Qty_total_corretora"]).abs()
merged_qty_b["Diff_net_abs"] = (merged_qty_b["Qty_net_interno"] - merged_qty_b["Qty_net_corretora"]).abs()

div_qty_b = merged_qty_b[(merged_qty_b["Diff_buy_abs"] > tol_qty) | (merged_qty_b["Diff_sell_abs"] > tol_qty)].copy()
div_qty_b.to_excel("divergencias_qty_corretora_b.xlsx", index=False)


# ============================================================
# CONCILIAÇÃO CASA C - POR PREÇO MÉDIO
# ============================================================
interno_c_preco = df_interno_c.copy()
corretora_c_preco = df_c.copy()

if "side" in interno_c_preco.columns:
    s = interno_c_preco["side"].astype(str).str.strip().str.upper()
    interno_c_preco["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_c_preco.columns:
    s = corretora_c_preco["side"].astype(str).str.strip().str.upper()
    corretora_c_preco["side"] = s.map(mapa_side).fillna(s)

interno_c_preco = interno_c_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
interno_c_preco["_notional"] = interno_c_preco["price"] * interno_c_preco["qty"]
interno_grouped_c = interno_c_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_interno=("qty", "sum"),
    Notional_interno=("_notional", "sum")
)
interno_grouped_c["Preco_medio_interno"] = np.where(
    interno_grouped_c["Qty_interno"] != 0,
    interno_grouped_c["Notional_interno"] / interno_grouped_c["Qty_interno"],
    0
)

corretora_c_preco = corretora_c_preco.dropna(subset=["ticker", "side", "account_number", "qty", "price"])
corretora_c_preco["_notional"] = corretora_c_preco["price"] * corretora_c_preco["qty"]
corretora_grouped_c = corretora_c_preco.groupby(chaves_preco, as_index=False).agg(
    Qty_corretora=("qty", "sum"),
    Notional_corretora=("_notional", "sum")
)
corretora_grouped_c["Preco_medio_corretora"] = np.where(
    corretora_grouped_c["Qty_corretora"] != 0,
    corretora_grouped_c["Notional_corretora"] / corretora_grouped_c["Qty_corretora"],
    0
)

merged_c = pd.merge(interno_grouped_c, corretora_grouped_c, on=chaves_preco, how="outer", indicator=True)

for col in ["Qty_interno", "Qty_corretora", "Preco_medio_interno", "Preco_medio_corretora"]:
    merged_c[col] = merged_c[col].fillna(0)

merged_c["Diferenca_Qty"] = (merged_c["Qty_interno"] - merged_c["Qty_corretora"]).abs()
merged_c["Diferenca_Preco_Rel"] = 0.0
mask_c = (merged_c["Preco_medio_interno"] != 0) & (merged_c["Preco_medio_corretora"] != 0)
merged_c.loc[mask_c, "Diferenca_Preco_Rel"] = (
    (merged_c.loc[mask_c, "Preco_medio_interno"] - merged_c.loc[mask_c, "Preco_medio_corretora"]).abs()
    / ((merged_c.loc[mask_c, "Preco_medio_interno"] + merged_c.loc[mask_c, "Preco_medio_corretora"]) / 2)
)

divergencias_c = merged_c[(merged_c["Diferenca_Qty"] > tol_qty) | (merged_c["Diferenca_Preco_Rel"] > tol_preco)].copy()
divergencias_c.to_excel("divergencias_corretora_c.xlsx", index=False)


# ============================================================
# CONCILIAÇÃO CASA C - POR QTY TOTAIS
# ============================================================
interno_c_qty = df_interno_c.copy()
corretora_c_qty = df_c.copy()

if "side" in interno_c_qty.columns:
    s = interno_c_qty["side"].astype(str).str.strip().str.upper()
    interno_c_qty["side"] = s.map(mapa_side).fillna(s)

if "side" in corretora_c_qty.columns:
    s = corretora_c_qty["side"].astype(str).str.strip().str.upper()
    corretora_c_qty["side"] = s.map(mapa_side).fillna(s)

interno_c_qty = interno_c_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_interno_c = interno_c_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_interno_c.columns:
    pivot_interno_c["BUY"] = 0.0
if "SELL" not in pivot_interno_c.columns:
    pivot_interno_c["SELL"] = 0.0

pivot_interno_c = pivot_interno_c.rename(columns={"BUY": "Qty_buy_interno", "SELL": "Qty_sell_interno"})
pivot_interno_c["Qty_total_interno"] = pivot_interno_c["Qty_buy_interno"] + pivot_interno_c["Qty_sell_interno"]
pivot_interno_c["Qty_net_interno"] = pivot_interno_c["Qty_buy_interno"] - pivot_interno_c["Qty_sell_interno"]

corretora_c_qty = corretora_c_qty.dropna(subset=["ticker", "account_number", "side", "qty"])
pivot_corretora_c = corretora_c_qty.pivot_table(
    index=chaves_qty,
    columns="side",
    values="qty",
    aggfunc="sum",
    fill_value=0
).reset_index()

if "BUY" not in pivot_corretora_c.columns:
    pivot_corretora_c["BUY"] = 0.0
if "SELL" not in pivot_corretora_c.columns:
    pivot_corretora_c["SELL"] = 0.0

pivot_corretora_c = pivot_corretora_c.rename(columns={"BUY": "Qty_buy_corretora", "SELL": "Qty_sell_corretora"})
pivot_corretora_c["Qty_total_corretora"] = pivot_corretora_c["Qty_buy_corretora"] + pivot_corretora_c["Qty_sell_corretora"]
pivot_corretora_c["Qty_net_corretora"] = pivot_corretora_c["Qty_buy_corretora"] - pivot_corretora_c["Qty_sell_corretora"]

merged_qty_c = pd.merge(pivot_interno_c, pivot_corretora_c, on=chaves_qty, how="outer", indicator=True)

for col in ["Qty_buy_interno", "Qty_sell_interno", "Qty_total_interno", "Qty_net_interno",
            "Qty_buy_corretora", "Qty_sell_corretora", "Qty_total_corretora", "Qty_net_corretora"]:
    merged_qty_c[col] = merged_qty_c[col].fillna(0)

merged_qty_c["Diff_buy_abs"] = (merged_qty_c["Qty_buy_interno"] - merged_qty_c["Qty_buy_corretora"]).abs()
merged_qty_c["Diff_sell_abs"] = (merged_qty_c["Qty_sell_interno"] - merged_qty_c["Qty_sell_corretora"]).abs()
merged_qty_c["Diff_total_abs"] = (merged_qty_c["Qty_total_interno"] - merged_qty_c["Qty_total_corretora"]).abs()
merged_qty_c["Diff_net_abs"] = (merged_qty_c["Qty_net_interno"] - merged_qty_c["Qty_net_corretora"]).abs()

div_qty_c = merged_qty_c[(merged_qty_c["Diff_buy_abs"] > tol_qty) | (merged_qty_c["Diff_sell_abs"] > tol_qty)].copy()
div_qty_c.to_excel("divergencias_qty_corretora_c.xlsx", index=False)


# ============================================================
# SALVA ARQUIVO CONSOLIDADO FINAL
# ============================================================
writer = pd.ExcelWriter("conciliacao_final.xlsx", engine="xlsxwriter", datetime_format="yyyy-mm-dd")

merged_a.to_excel(writer, "conc_CASA_A", index=False)
divergencias_a.to_excel(writer, "div_CASA_A", index=False)
merged_qty_a.to_excel(writer, "qty_CASA_A", index=False)
div_qty_a.to_excel(writer, "div_qty_CASA_A", index=False)

merged_b.to_excel(writer, "conc_CASA_B", index=False)
divergencias_b.to_excel(writer, "div_CASA_B", index=False)
merged_qty_b.to_excel(writer, "qty_CASA_B", index=False)
div_qty_b.to_excel(writer, "div_qty_CASA_B", index=False)

merged_c.to_excel(writer, "conc_CASA_C", index=False)
divergencias_c.to_excel(writer, "div_CASA_C", index=False)
merged_qty_c.to_excel(writer, "qty_CASA_C", index=False)
div_qty_c.to_excel(writer, "div_qty_CASA_C", index=False)

# Congela cabeçalhos
for sh in writer.sheets.values():
    sh.freeze_panes(1, 0)

writer.close()

print(
    "Conciliação finalizada. Gerei:\n"
    " - divergencias_corretora_a.xlsx / divergencias_corretora_b.xlsx / divergencias_corretora_c.xlsx\n"
    " - divergencias_qty_corretora_a.xlsx / divergencias_qty_corretora_b.xlsx / divergencias_qty_corretora_c.xlsx\n"
    " - conciliacao_final.xlsx (com abas de conciliação e qty)"
)
