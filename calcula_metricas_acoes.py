import random
import pandas as pd
import numpy as np
import yfinance as yf

# ---------------- Configurações ----------------
data_inicio = "2015-01-01"
data_fim = None  # None = até hoje
numero_tickers = 20  # quantos tickers aleatórios
path_saida = "analise_b3_metricas.xlsx"
taxa_juros = 0.1475  # 14,75% a.a.

# Lista base de tickers B3
tickers_acoes = [
    "VALE3","PETR4","PETR3","ITUB4","BBDC4","BBAS3","B3SA3","WEGE3","ABEV3","SUZB3",
    "GGBR4","CSNA3","USIM5","GOAU4","PRIO3","RRRP3","RAIZ4","VBBR3","UGPA3","CSAN3",
    "ASAI3","ARZZ3","LREN3","MGLU3","VIIA3","RENT3","MOVI3","CMIG4","EQTL3","ENEV3",
    "TAEE4","TRPL4","CPFE3","EGIE3","ENBR3","ELET3","SBSP3","SAPR4","TIMS3","VIVT3",
    "HAPV3","RDOR3","FLRY3","PSSA3","BBSE3","CIEL3","COGN3","YDUQ3","TOTS3","LWSA3",
    "MRVE3","CYRE3","EZTC3","KLBN4","SUZB3","BRKM5","EMBR3","BRFS3","JBSS3","MRFG3",
    "AZUL4","GOLL4","CCRO3","ECOR3","BEEF3","CPLE6","CMIN3","SBFG3","ALPA4","NTCO3"
]

# ---------------- Processamento ----------------
random.seed(42)

# Escolhe tickers aleatórios e adiciona sufixo .SA
sample = random.sample(tickers_acoes, k=min(numero_tickers, len(tickers_acoes)))
tickers = [t + ".SA" for t in sample]

# Dicionário para armazenar resultados
resultados = {}

# Loop pelos tickers
for ticker in tickers:
    print("Baixando:", ticker)

    # Baixa dados do Yahoo Finance
    df = yf.download(ticker, start=data_inicio, end=data_fim, auto_adjust=False, progress=False)

    if df.empty:
        print("Sem dados para", ticker, "— pulando.")
        continue

    # Recorte por data
    begin_date = pd.to_datetime(data_inicio)
    end_date = pd.to_datetime(data_fim) if data_fim else df.index.max()
    df_analise = df.loc[(df.index >= begin_date) & (df.index <= end_date)].copy()

    # Extrai colunas como Series
    close = df_analise["Close"].dropna()

    # Escolhe coluna de preço ajustado
    price_col = "Adj Close" if "Adj Close" in df_analise.columns else "Close"
    adj = df_analise[price_col].dropna()

    # Volume
    if "Volume" in df_analise.columns:
        vol = df_analise["Volume"].dropna()
    else:
        vol = pd.Series(dtype=float, index=df_analise.index)

    # Calcula retornos
    ret1 = adj.pct_change()
    ret5 = adj.pct_change(5)

    # Métricas básicas de preço
    preco_min = float(close.min())
    preco_max = float(close.max())
    preco_inicio = float(close.iloc[0])
    preco_fim = float(close.iloc[-1])
    variacao_percentual = preco_fim / preco_inicio - 1.0
    preco_medio = float(close.mean())
    desvio_padrao_ret1 = float(ret1.std())
    desvio_padrao_ret5 = float(ret5.std())
    desvio_padrao_preco = float(adj.std())
    amplitude_preco = abs(preco_max - preco_min)

    # Médias móveis
    mm5 = float(close.rolling(5).mean().iloc[-1])
    mm20 = float(close.rolling(20).mean().iloc[-1]) 

    # Volume médio
    volume_medio = float(vol.mean()) 

    # Dias positivos e negativos
    dias_pos = int((ret1 > 0).sum())
    dias_neg = int((ret1 < 0).sum()) 

    # Drawdown máximo
    rolling_max = close.cummax()
    dd_series = close / rolling_max - 1.0
    drawdown_max = float(dd_series.min())

    # Sharpe e Sortino
    rf_daily = (1 + taxa_juros)**(1/252) - 1

    # Sharpe baseado nos últimos 30 dias
    ret30 = ret1.tail(30).dropna()
    ret30_mean = float(ret30.mean())
    ret30_std = float(ret30.std())
    sharpe_daily_30 = (ret30_mean - rf_daily) / ret30_std
    sharpe_ann_30 = sharpe_daily_30 * np.sqrt(252)

    # Retorno anualizado
    nobs = int(ret1.dropna().shape[0])
    annual_return = (preco_fim / preco_inicio)**(252 / nobs) - 1

    # Sharpe total
    desvio_padrao_ret1_scalar = float(desvio_padrao_ret1)
    sharpe_total = (annual_return - taxa_juros) / (desvio_padrao_ret1_scalar * np.sqrt(252))

    # Sortino total
    downside = ret1.where(ret1 < 0, 0.0).dropna()
    downside_std = float(downside.std())
    sortino_total = (annual_return - taxa_juros) / (downside_std * np.sqrt(252))

    # Distância da média móvel de 30 dias
    mm30 = close.rolling(30).mean()
    last_mm30 = float(mm30.iloc[-1])
    dist_mavg30 = float(close.iloc[-1]) - last_mm30
    dist_mavg30_pct = float(close.iloc[-1]) / last_mm30 - 1.0

    # Armazena resultados do ticker
    resultados[ticker] = {
        "Preco_Inicio": preco_inicio,
        "Preco_Fim": preco_fim,
        "Preco_Medio": preco_medio,
        "Preco_Min": preco_min,
        "Preco_Max": preco_max,
        "Variacao_%": variacao_percentual,
        "DesvioPadrao_Ret1": desvio_padrao_ret1,
        "DesvioPadrao_Ret5": desvio_padrao_ret5,
        "DesvioPadrao_Preco": desvio_padrao_preco,
        "Amplitude_Preco": amplitude_preco,
        "MM5": mm5,
        "MM20": mm20,
        "Volume_Medio": volume_medio,
        "Dias_Pos": dias_pos,
        "Dias_Neg": dias_neg,
        "Max_Drawdown": drawdown_max,
        "Sharpe_30d_anual": sharpe_ann_30,
        "Ret_Anualizado": annual_return,
        "Sharpe_Total": sharpe_total,
        "Sortino_Total": sortino_total,
        "Dist_MM30": dist_mavg30,
        "Dist_MM30_%": dist_mavg30_pct,
        "Observacoes": nobs,
    }

# ---------------- Salva Excel ----------------
writer = pd.ExcelWriter(path_saida, engine="xlsxwriter", datetime_format="yyyy-mm-dd")

# Resumo agregado (uma linha por ticker)
if resultados:
    df_resumo = pd.DataFrame.from_dict(resultados, orient="index").reset_index()
    df_resumo = df_resumo.rename(columns={"index": "Ticker"})
    df_resumo.to_excel(writer, sheet_name="Resumo", index=False)

    # Uma aba por ticker com a tabela de métricas
    for ticker, metricas in resultados.items():
        sheet = ticker.replace(".SA", "")[:31]
        df_tab = pd.DataFrame({
            "Metrica": list(metricas.keys()),
            "Valor": list(metricas.values())
        })
        df_tab.to_excel(writer, sheet_name=sheet, index=False)

writer.close()

print("OK:", path_saida)
