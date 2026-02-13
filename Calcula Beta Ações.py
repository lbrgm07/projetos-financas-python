import yfinance as yf
import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error
import PyPDF2
from PyPDF2 import PdfWriter
import re
import os

# ---------------- Configurações ----------------
benchmark = '^BVSP'  # Benchmark (Ibovespa)

tickers = [
    "VALE3.SA","PETR4.SA","ITUB4.SA","BBDC4.SA","BBAS3.SA","SANB4.SA","MGLU3.SA",
    "LREN3.SA","RENT3.SA","MOVI3.SA","UGPA3.SA","CSAN3.SA","RAIZ4.SA","PRIO3.SA","BRAV3.SA","ENEV3.SA",
    "EQTL3.SA"
]

# ---------------- Processamento ----------------
# Cria arquivo Excel com abas por ativo
writer = pd.ExcelWriter('beta_painel.xlsx', engine='xlsxwriter', datetime_format='yyyy-mm-dd')

for ticker in tickers:
    print(ticker)

    # Baixa preços ajustados (ticker + benchmark) juntos para alinhar calendário
    dados = yf.download([ticker, benchmark], period='10y', interval='1d',
                        auto_adjust=True, progress=False)['Close']

    # Se vier MultiIndex nas colunas, achata
    if isinstance(dados.columns, pd.MultiIndex):
        dados = dados.droplevel(0, axis=1)

    # Verifica se tem dados para ambos
    if ticker not in dados.columns or benchmark not in dados.columns:
        print(f"Aviso: dados ausentes para {ticker}. Pulando.")
        continue

    # Calcula retornos logarítmicos
    retornos = np.log(dados / dados.shift(1))

    # Alinha e remove NaNs antes da regressão
    tmp = pd.concat([
        retornos[benchmark].rename('x'),
        retornos[ticker].rename('y')
    ], axis=1).dropna()

    if tmp.empty:
        print(f"Aviso: sem dados suficientes para regressão em {ticker}. Pulando.")
        continue

    # ---------------- Regressão com statsmodels ----------------
    X_sm = sm.add_constant(tmp['x'])
    modelo_sm = sm.OLS(tmp['y'], X_sm).fit()
    beta_sm = modelo_sm.params.iloc[1] 
    intercept_sm = modelo_sm.params.iloc[0]
    r2_sm = modelo_sm.rsquared
    rmse_sm = np.sqrt(np.mean(modelo_sm.resid ** 2))

    # ---------------- Regressão com sklearn ----------------
    modelo_skl = LinearRegression().fit(tmp['x'].values.reshape(-1, 1), tmp['y'].values)
    y_pred = modelo_skl.predict(tmp['x'].values.reshape(-1, 1))
    beta_skl = modelo_skl.coef_[0]
    intercept_skl = modelo_skl.intercept_
    r2_skl = r2_score(tmp['y'], y_pred)
    rmse_skl = float(np.sqrt(mean_squared_error(tmp['y'], y_pred)))

    # ---------------- Monta DataFrame com preços e retornos ----------------
    out = pd.DataFrame({
        f'Price_{ticker}': dados[ticker],
        'Price_Bench': dados[benchmark],
        f'Ret_{ticker}': retornos[ticker],
        'Ret_Bench': retornos[benchmark]
    })

    # Nome da aba (máximo 31 caracteres)
    sheet = ticker.replace('.SA', '')[:31]
    startrow = 0

    # Salva tabela principal (preços e retornos)
    out.to_excel(writer, sheet_name=sheet, startrow=startrow, index=True)
    ws = writer.sheets[sheet]
    ws.freeze_panes(1, 1)

    # ---------------- Monta tabela de métricas ----------------
    metrics = pd.DataFrame({
        'Métrica': [
            'Beta (statsmodels)',
            'Alpha (statsmodels)',
            'R² (statsmodels)',
            'RMSE (statsmodels)',
            'Beta (sklearn)',
            'Alpha (sklearn)',
            'R² (sklearn)',
            'RMSE (sklearn)'
        ],
        'Valor': [
            beta_sm,
            intercept_sm,
            r2_sm,
            rmse_sm,
            beta_skl,
            intercept_skl,
            r2_skl,
            rmse_skl
        ]
    })

    # Salva tabela de métricas abaixo dos dados
    startrow_metrics = startrow + len(out) + 3
    metrics.to_excel(writer, sheet_name=sheet, startrow=startrow_metrics, index=False)

    # Ajusta largura das colunas
    for col_idx, col_name in enumerate([''] + list(out.columns)):
        try:
            width = max(len(str(col_name)), 12)
        except Exception:
            width = 12
        ws.set_column(col_idx, col_idx, width)

# Fecha o arquivo Excel
writer.close()

print("OK: beta_painel.xlsx gerado (uma aba por ativo, com preços, retornos e tabela de beta).")
