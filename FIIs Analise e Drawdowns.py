import pandas as pd
import numpy as np
import yfinance as yf


# CONFIGURAÇÕES

fiis = [
    'KNCR11.SA', 'HSML11.SA', 'MXRF11.SA', 'BTHF11.SA', 'VRTA11.SA',
    'HCTR11.SA', 'CRAA11.SA', 'RZTR11.SA', 'KNRI11.SA', 'RECR11.SA',
    'HGCR11.SA', 'VCRR11.SA', 'FLMA11.SA', 'HFOF11.SA', 'BTLG11.SA',
    'GARE11.SA', 'PVBI11.SA'
]
data_inicial = "2010-01-01"
data_final = "2025-05-22"
outfile = "fiis_janelas_drawdown.xlsx"

window_dd = 60
thresholds = (0.05, 0.10, 0.20, 0.30)

print(" INICIANDO ANÁLISE DE FIIs ")
print(f"Total de FIIs: {len(fiis)}")
print(f"Período: {data_inicial} até {data_final}")
print(f"Window drawdown: {window_dd} dias")
print(f"Thresholds: {[f'{int(th*100)}%' for th in thresholds]}")


# INICIALIZAÇÃO DE ESTRUTURAS

linhas_resumo = []
detalhes = {}


# LOOP PRINCIPAL PELOS FIIs

for ticker in fiis:
    print(f"\n{'='*60}")
    print(f"Processando: {ticker}")
    print('='*60)

    
    # SEÇÃO 1: DOWNLOAD E NORMALIZAÇÃO DOS DADOS
    
    df = yf.download(ticker, start=data_inicial, end=data_final, actions=True, auto_adjust=False, progress=False)

    # Normaliza preços ajustados para Series 1D (inline _force_series_1d)
    if 'Adj Close' in df.columns:
        adj_close_raw = df['Adj Close']
    else:
        adj_close_raw = df['Close']

    # Força Series 1D
    if isinstance(adj_close_raw, pd.Series):
        adj_close = adj_close_raw
    else:
        adj_close_squeezed = adj_close_raw.squeeze("columns") if isinstance(adj_close_raw, pd.DataFrame) else adj_close_raw
        if isinstance(adj_close_squeezed, pd.Series):
            adj_close = adj_close_squeezed
        else:
            adj_close = adj_close_raw.iloc[:, 0]

    adj_close = pd.to_numeric(adj_close, errors='coerce').dropna()

    dividends = df['Dividends'] if 'Dividends' in df.columns else None
    end_ref = pd.to_datetime(data_final)

    print(f"  Dados baixados: {len(adj_close)} registros")

    
    # SEÇÃO 2: DEFINIÇÃO DAS 9 JANELAS
    
    # Janelas consecutivas: mensal (1, 2, 3), trimestral (1, 2, 3), anual (1, 2, 3)
    janelas_config = {
        "janela_mensal1":     (1, 1),
        "janela_mensal2":     (1, 2),
        "janela_mensal3":     (1, 3),
        "janela_trimestral1": (3, 1),
        "janela_trimestral2": (3, 2),
        "janela_trimestral3": (3, 3),
        "janela_anual1":      (12, 1),
        "janela_anual2":      (12, 2),
        "janela_anual3":      (12, 3),
    }

    janelas = {}
    for nome, (months, bloco) in janelas_config.items():
        # Inline janela_consecutiva
        fim_janela = end_ref - pd.DateOffset(months=months * (bloco - 1))
        ini_janela = fim_janela - pd.DateOffset(months=months)
        janelas[nome] = (pd.Timestamp(ini_janela), pd.Timestamp(fim_janela))

    
    # SEÇÃO 3: ANÁLISE DE JANELAS (RETORNO E DIVIDENDOS)
    
    print("  Calculando retornos e dividendos por janela...")

    linhas_janelas = []
    resumo_ticker = {"Ticker": ticker}

    for nome, (ini_j, fim_j) in janelas.items():
        # Inline retorno_acumulado
        ini_ts = pd.Timestamp(ini_j)
        fim_ts = pd.Timestamp(fim_j)
        s = adj_close.loc[(adj_close.index >= ini_ts) & (adj_close.index <= fim_ts)].dropna()

        if len(s) < 2:
            ret = np.nan
            p0 = np.nan
            p1 = np.nan
        else:
            p0 = s.iloc[0]
            p1 = s.iloc[-1]
            ret = (p1 / p0 - 1.0)

        # Inline soma_dividendos
        if dividends is None:
            dv = np.nan
        else:
            v = dividends.loc[(dividends.index >= ini_ts) & (dividends.index <= fim_ts)]
            dv = float(v.sum()) if len(v) else 0.0

        linhas_janelas.append({
            "Janela": nome,
            "Inicio": pd.Timestamp(ini_j).date(),
            "Fim": pd.Timestamp(fim_j).date(),
            "Preco_Inicio": p0,
            "Preco_Fim": p1,
            "Ret_Acumulado": ret,
            "Dividendos_Soma": dv
        })

        # Armazena no resumo
        lbl = nome.split("_")[1]
        resumo_ticker[f"Ret_{lbl}"] = ret
        resumo_ticker[f"Div_{lbl}"] = dv

    tabela_janelas = pd.DataFrame(linhas_janelas)
    print(f"     {len(janelas)} janelas analisadas")

    
    # SEÇÃO 4: CONTAGEM DE DRAWDOWNS (JANELA MÓVEL)
    
    print(f"  Contando drawdowns (janela de {window_dd} dias)...")

    # Inline contar_drawdowns
    prices_clean = adj_close.dropna()
    counts = {f">={int(th*100)}%": 0 for th in thresholds}
    n = len(prices_clean)

    if n >= window_dd:
        arr = prices_clean.to_numpy()
        for i in range(0, n - window_dd + 1):
            seg = arr[i:i + window_dd]
            max_preco = float(np.nanmax(seg))
            min_preco = float(np.nanmin(seg))

            if max_preco > 0:
                dd = (min_preco - max_preco) / max_preco
                for th in thresholds:
                    if dd <= -th:
                        counts[f">={int(th*100)}%"] += 1

    print(f"    Drawdowns contados: {counts}")

    
    # SEÇÃO 5: MÁXIMO DRAWDOWN E RECUPERAÇÃO
    
    print("  Calculando máximo drawdown e recuperação...")

    # Inline max_dd_e_recuperacao
    prices_for_dd = adj_close.dropna()
    rolling_peak = prices_for_dd.cummax()
    drawdown = prices_for_dd / rolling_peak - 1.0

    max_dd = float(drawdown.min())
    trough_date = drawdown.idxmin()
    peak_date = prices_for_dd.loc[:trough_date].idxmax()
    peak_price = prices_for_dd.loc[peak_date]

    rec = prices_for_dd.loc[trough_date:]
    if (rec >= peak_price).any():
        recovery_date = rec[rec >= peak_price].index.min()
        days_to_recovery = int((recovery_date - trough_date).days)
    else:
        recovery_date = None
        days_to_recovery = None

    metrics_dd = {
        "MaxDD": max_dd,
        "MaxDD_%": -max_dd * 100.0,
        "PeakDate": peak_date,
        "TroughDate": trough_date,
        "RecoveryDate": recovery_date,
        "DaysToRecovery": days_to_recovery,
        **counts
    }

    print(f"    Max DD: {max_dd*100:.2f}% | Peak: {peak_date.date()} | Trough: {trough_date.date()}")
    if recovery_date:
        print(f"    Recovery: {recovery_date.date()} ({days_to_recovery} dias)")
    else:
        print("    Recovery: Ainda não recuperou")

    # Série detalhada de drawdown
    serie_det = pd.DataFrame({
        "Close": adj_close,
        "Rolling_Peak": rolling_peak.reindex(adj_close.index),
        "Drawdown": drawdown.reindex(adj_close.index),
        "Drawdown_%": drawdown.reindex(adj_close.index) * 100.0
    })

    
    # SEÇÃO 6: CÁLCULO DE SCORE
    
    # Score: soma ponderada dos drawdowns (quanto menor, melhor)
    score = sum(counts[f">={int(th*100)}%"] * (i + 1) for i, th in enumerate(thresholds))
    print(f"    Score: {score} (quanto menor, melhor)")

    
    # SEÇÃO 7: ARMAZENAMENTO DOS RESULTADOS
    
    linha_resumo = {"Ticker": ticker, "Score": score, **resumo_ticker, **metrics_dd}
    linhas_resumo.append(linha_resumo)
    detalhes[ticker] = (tabela_janelas, metrics_dd, serie_det)


# SEÇÃO 8: CONSOLIDAÇÃO E ORDENAÇÃO DO RESUMO

print(f"\n{'='*60}")
print("Consolidando resultados...")
print('='*60)

df_resumo = pd.DataFrame(linhas_resumo)

# Ordena por Score (crescente) e Ret_anual1 (decrescente)
if "Score" in df_resumo.columns:
    if "Ret_anual1" in df_resumo.columns:
        df_resumo = df_resumo.sort_values(by=["Score", "Ret_anual1"], ascending=[True, False]).reset_index(drop=True)
    else:
        df_resumo = df_resumo.sort_values(by=["Score"]).reset_index(drop=True)

print(f"Total de FIIs analisados: {len(df_resumo)}")


# SEÇÃO 9: SALVAMENTO NO EXCEL

print(f"\nGerando arquivo Excel: {outfile}")

writer = pd.ExcelWriter(outfile, engine="xlsxwriter", datetime_format="yyyy-mm-dd")

# Aba Resumo
df_resumo.to_excel(writer, sheet_name="Resumo", index=False)
ws_res = writer.sheets["Resumo"]
ws_res.freeze_panes(1, 0)
print("   Aba 'Resumo' criada")

# Aba por FII
for ticker, (tab_j, met_dd, serie) in detalhes.items():
    sheet = ticker.replace(".SA", "")[:31]
    start = 0

    # Tabela de janelas
    tab_j.to_excel(writer, sheet_name=sheet, index=False, startrow=start)
    ws = writer.sheets[sheet]
    ws.freeze_panes(1, 0)
    start += len(tab_j) + 3

    # Métricas de drawdown
    met_df = pd.DataFrame({
        "Métrica": list(met_dd.keys()),
        "Valor": list(met_dd.values())
    })
    met_df.to_excel(writer, sheet_name=sheet, index=False, startrow=start)
    start += len(met_df) + 3

    # Série detalhada
    serie.to_excel(writer, sheet_name=sheet, index=True, startrow=start)

    print(f"   Aba '{sheet}' criada")

writer.close()

print(f"\n{'='*60}")
print(f" ANÁLISE CONCLUÍDA!")
print(f"Arquivo gerado: {outfile}")
print('='*60)

# Exibe top 5 FIIs (menor score = melhor)
print("\nTop 5 FIIs (menor score):")
print(df_resumo[["Ticker", "Score", "Ret_anual1", "MaxDD_%", "DaysToRecovery"]].head())
