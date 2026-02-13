import holidays
from datetime import date, datetime, timedelta
from typing import List, Dict, Tuple
import pandas as pd
import requests, io





# ---------- Constantes ----------
ativos = ['DDI', 'DAP', 'DI1', 'OC1', 'IAP', 'DCO']
valor_do_ponto = [0.5, 0.00025, 1, 1, 25, 0.5]
codigos_meses = {1:'F',2:'G',3:'H',4:'J',5:'K',6:'M',7:'N',8:'Q',9:'U',10:'V',11:'X',12:'Z'}
feriados = holidays.Brazil(years=range(2000, 2041))

_BASE_PTAX = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
              "CotacaoDolarPeriodo(dataInicial=@di,dataFinalCotacao=@df)?"
              "@dataInicial='{di}'&@dataFinalCotacao='{df}'"
              "&$top=100000&$format=text/csv&$select=cotacaoVenda,dataHoraCotacao")

# ---------- Calendar ----------
def dia_util(data: date) -> bool:
    return data.weekday() < 5 and data not in feriados

def ndias_uteis_entre(d0: date, d1: date) -> int:
    if d0 > d1: d0, d1 = d1, d0
    cur, n = d0 + timedelta(days=1), 0
    while cur <= d1:
        if dia_util(cur): n += 1
        cur += timedelta(days=1)
    return n

def dia_util_anterior(d: date) -> date:
    cur = d - timedelta(days=1)
    while not dia_util(cur): cur -= timedelta(days=1)
    return cur

def proximo_dia_util(d: date) -> date:
    cur = d + timedelta(days=1)
    while not dia_util(cur): cur += timedelta(days=1)
    return cur

def listadias_uteis_entre(d0: date, d1: date) -> List[date]:
    cur, out = d0, []
    while cur < d1:
        cur += timedelta(days=1)
        if dia_util(cur): out.append(cur)
    return out

# ---------- Data fetching ----------
def traz_sgs(codigo, data_ini: str, data_fim: str) -> pd.DataFrame:
    url = (f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
           f"?formato=csv&dataInicial={data_ini}&dataFinal={data_fim}")
    r = requests.get(url, timeout=30)
    return pd.read_csv(io.StringIO(r.text), sep=';', decimal=',')

def traz_ptax(data_ini: date, data_fim: date) -> Dict[str, float]:
    """Busca PTAX venda dia a dia via endpoint CotacaoDolarDia."""
    base = ('https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/'
            'CotacaoDolarDia(dataCotacao=@d)')
    out = {}
    cur = data_ini
    while cur <= data_fim:
        try:
            r = requests.get(base, params={'@d': f"'{cur.strftime('%m-%d-%Y')}'",
                                           '$format': 'json'}, timeout=10)
            for v in r.json().get('value', []):
                out[str(v['dataHoraCotacao'])[:10]] = float(v['cotacaoVenda'])
        except: pass
        cur += timedelta(days=1)
    return out

# ---------- Market data (lazy loaded via inicializar()) ----------
_md = {}  # {'di': {iso: rate}, 'selic': {iso: rate}, 'ptax': {iso: rate}}

def _sgs_to_dict(df: pd.DataFrame) -> Dict[str, float]:
    out = {}
    for _, row in df.iterrows():
        try:
            parts = str(row.iloc[0]).split('/')
            iso = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
            out[iso] = float(row.iloc[1])
        except: continue
    return out

def inicializar(data_ini: date = None, data_fim: date = None):
    """Carrega séries do BCB (DI, SELIC, PTAX). Chamar antes de usar o resto."""
    global _md
    if data_ini is None: data_ini = date(2025, 1, 1)
    if data_fim is None: data_fim = date.today()
    ini = data_ini.strftime('%d/%m/%Y')
    fim = data_fim.strftime('%d/%m/%Y')
    print("Carregando DI...", end=" ")
    _md['di'] = _sgs_to_dict(traz_sgs(11, ini, fim))
    print(f"{len(_md['di'])} dias")
    print("Carregando SELIC...", end=" ")
    _md['selic'] = _sgs_to_dict(traz_sgs(1178, ini, fim))
    print(f"{len(_md['selic'])} dias")
    print("Carregando PTAX...", end=" ")
    _md['ptax'] = traz_ptax(data_ini, data_fim)
    print(f"{len(_md['ptax'])} dias")

def get_di(d: date) -> float:
    return _md.get('di', {}).get(d.isoformat(), 0.0)

def get_selic(d: date) -> float:
    return _md.get('selic', {}).get(d.isoformat(), 0.0)

def get_ptax(d: date) -> float:
    return _md.get('ptax', {}).get(d.isoformat(), 0.0)

def get_ptax_tm1(d: date) -> float:
    v = get_ptax(dia_util_anterior(d))
    return v if v > 0 else 5.0

# ---------- PU / taxa ----------
def taxa_pra_pu(contrato: str, taxa: float, trade_date: date, maturity: date) -> float:
    ct = contrato.upper()
    if ct in ("DI1", "OC1", "DAP"):
        n = ndias_uteis_entre(trade_date, maturity)
        return 100_000 / ((1 + taxa/100.0) ** (n/252.0))
    if ct in ("DDI", "DCO"):
        return 100_000 / (1 + taxa/100.0 * (maturity - trade_date).days / 360.0)
    return taxa

# ---------- Fator de correção ----------
def fator_correcao(ct: str, d: date) -> float:
    """Fator de correção overnight para atualização de ajuste."""
    ct = ct.upper()
    if ct in ("DI1", "DAP"):
        taxa = get_di(d) or get_di(dia_util_anterior(d))
        return (1 + taxa/100.0) ** (1/252.0) if taxa else 1.0
    if ct == "OC1":
        taxa = get_selic(d) or get_selic(dia_util_anterior(d))
        return (1 + taxa/100.0) ** (1/252.0) if taxa else 1.0
    if ct in ("DDI", "DCO"):
        taxa = (get_di(d) if ct == "DDI" else get_selic(d)) or get_di(dia_util_anterior(d))
        f = (1 + taxa/100.0) ** (1/252.0) if taxa else 1.0
        ptax_t = get_ptax(d) or get_ptax_tm1(d)
        ptax_ant = get_ptax(dia_util_anterior(d))
        return f * (ptax_t / ptax_ant) if ptax_ant > 0 else f
    return 1.0

# ---------- Processamento diário ----------
def processar_dia(positions: Dict[str, dict], trades: List[dict],
                  settlements: Dict[str, float], d: date) -> dict:
    """
    Processa um dia: carry das posições + PnL dos trades + atualiza posições.

    positions: {symbol: {contract_type, maturity, qty, last_pu}}  (modificado in-place)
    trades: [{date, symbol, contract_type, maturity, side, price_input, qty}]
    settlements: {symbol: pu_ajuste}

    Retorna: {pnl_trades, pnl_carry, pnl_total, detalhes}
    """
    pnl_carry = 0.0
    pnl_trades = 0.0
    detalhes = []

    # 1. Carry das posições existentes
    for sym, pos in list(positions.items()):
        if pos['qty'] == 0: continue
        ct = pos['contract_type']
        pa_today = settlements.get(sym, pos['last_pu'])
        fct = fator_correcao(ct, d)
        ponto = valor_do_ponto[ativos.index(ct)]

        carry = (pa_today - pos['last_pu'] * fct) * ponto * pos['qty']
        if ct in ("DDI", "DCO"):
            carry *= get_ptax(d) or get_ptax_tm1(d)

        pnl_carry += carry
        detalhes.append({'tipo': 'carry', 'symbol': sym, 'qty': pos['qty'],
                         'pa_ant': round(pos['last_pu'], 2), 'pa_hoje': round(pa_today, 2),
                         'fct': round(fct, 8), 'pnl': round(carry, 2)})

    # 2. Trades do dia
    for tr in trades:
        ct = tr['contract_type']
        sym = tr['symbol']
        mat = tr['maturity'] if isinstance(tr['maturity'], date) else date.fromisoformat(str(tr['maturity']))
        pu_trade = taxa_pra_pu(ct, tr['price_input'], d, mat)
        pa_today = settlements.get(sym, pu_trade)
        ponto = valor_do_ponto[ativos.index(ct)]
        sign = 1 if tr['side'].upper() == 'BUY' else -1
        qty_signed = int(tr['qty']) * sign

        pnl = (pa_today - pu_trade) * ponto * qty_signed
        if ct in ("DDI", "DCO"):
            pnl *= get_ptax(d) or get_ptax_tm1(d)

        pnl_trades += pnl
        detalhes.append({'tipo': 'trade', 'symbol': sym, 'side': tr['side'],
                         'qty': tr['qty'], 'pu_op': round(pu_trade, 2),
                         'pa': round(pa_today, 2), 'pnl': round(pnl, 2)})

        if sym not in positions:
            positions[sym] = {'contract_type': ct, 'maturity': mat, 'qty': 0, 'last_pu': pa_today}
        positions[sym]['qty'] += qty_signed

    # 3. Atualiza last_pu com ajuste de hoje
    for sym in positions:
        if sym in settlements:
            positions[sym]['last_pu'] = settlements[sym]

    return {'pnl_trades': round(pnl_trades, 2), 'pnl_carry': round(pnl_carry, 2),
            'pnl_total': round(pnl_trades + pnl_carry, 2), 'detalhes': detalhes}

# ---------- DV01 helpers ----------
def pu_di_like(rate_pct: float, n_biz: int) -> float:
    i = rate_pct/100.0
    t = n_biz/252.0
    return 100000.0 / ((1+i)**t)

def dv01_di_like(rate_pct: float, n_biz: int) -> float:
    i = rate_pct/100.0
    t = n_biz/252.0
    PU = pu_di_like(rate_pct, n_biz)
    # DV01 ≈ (t/(1+i)) * PU * 1e-4  (em "pontos"; multiplicador é tratado no script de PnL)
    return (t/(1.0+i)) * PU * 1e-4

def pu_ddi_linear(rate_pct: float, n_days: int) -> float:
    i = rate_pct/100.0
    return 100000.0 / (1.0 + i * (n_days/360.0))

def dv01_ddi_linear_brl(rate_pct: float, n_days: int, ptax_tm1: float) -> float:
    i = rate_pct/100.0
    # |dPU/di| = 100000*(n/360) / (1 + i*n/360)^2   (USD/ponto)
    dpu = 100000.0 * (n_days/360.0) / ((1.0 + i*(n_days/360.0))**2)
    # DV01 em BRL (para neutralização): × 1e-4 × PTAX_{t-1}
    return dpu * 1e-4 * (ptax_tm1 or 1.0)


#region expansao FRA

_MESES_REV = {v: k for k, v in codigos_meses.items()}

# prefixo do FRA -> contrato subjacente
_FRA_SUBJ = {"FRA": "DI1", "FRC": "DDI", "FAP": "DAP"}

def _fut_sym(prefix: str, d: date) -> str:
    """Gera ticker B3: DI1F25, DDIU25, DAPG26, etc."""
    return f"{prefix}{codigos_meses[d.month]}{str(d.year)[-2:]}"

def parse_fra_symbol(symbol: str) -> tuple:
    """FRAF25U25 -> ('FRA', date(2025,1,1), date(2025,9,1))"""
    s = symbol[3:]
    return (symbol[:3],
            date(2000 + int(s[1:3]), _MESES_REV[s[0]], 1),
            date(2000 + int(s[4:6]), _MESES_REV[s[3]], 1))

def expandir_fra(trades: List[dict]) -> List[dict]:
    """
    Expande FRA/FRC/FAP em pernas do contrato subjacente (PU-neutro).
      FRA -> 2 pernas DI1   (composto, base 252)
      FRC -> 2 pernas DDI   (linear,   base 360)
      FAP -> 2 pernas DAP   (composto, base 252)
    Ratio PU-neutro: qty_pc = round(qty_pl * PU_pl / PU_pc)
    """
    out = []
    for tr in trades:
        ct = tr["contract_type"].upper()
        if ct not in _FRA_SUBJ:
            out.append(tr)
            continue

        subj = _FRA_SUBJ[ct]
        _, mat_pc, mat_pl = parse_fra_symbol(tr["symbol"])
        d = tr["date"] if isinstance(tr["date"], date) else date.fromisoformat(str(tr["date"]))
        taxa = float(tr["price_input"])
        qty = int(tr["qty"])

        # PU de cada perna
        if subj in ("DI1", "DAP"):
            pu_pc = pu_di_like(taxa or 10.0, ndias_uteis_entre(d, mat_pc))
            pu_pl = pu_di_like(taxa or 10.0, ndias_uteis_entre(d, mat_pl))
        else:  # DDI
            pu_pc = pu_ddi_linear(taxa or 5.0, max((mat_pc - d).days, 1))
            pu_pl = pu_ddi_linear(taxa or 5.0, max((mat_pl - d).days, 1))

        # qty PU-neutra: qty_pc * PU_pc ≈ qty_pl * PU_pl
        q_pl = qty
        q_pc = max(1, round(qty * pu_pl / pu_pc)) if pu_pc > 0 else qty

        side_pl = tr["side"].upper()
        side_pc = "SELL" if side_pl == "BUY" else "BUY"

        base = dict(tr)
        out.append({**base, "symbol": _fut_sym(subj, mat_pc), "contract_type": subj,
                     "maturity": mat_pc, "side": side_pc, "qty": q_pc})
        out.append({**base, "symbol": _fut_sym(subj, mat_pl), "contract_type": subj,
                     "maturity": mat_pl, "side": side_pl, "qty": q_pl})
    return out

#endregion expansao FRA


#region exposicao por buckets

BUCKETS = ['0-6M', '6M-1Y', '1Y-2Y', '2Y-5Y', '5Y+']
_BUCKET_LIMITES = [180, 365, 730, 1825]

def classificar_bucket(dias: int) -> str:
    for lim, bk in zip(_BUCKET_LIMITES, BUCKETS):
        if dias <= lim:
            return bk
    return '5Y+'

def extrair_vencimento(symbol: str) -> date:
    """DI1F25 -> date(2025, 1, 1)"""
    return date(2000 + int(symbol[-2:]), _MESES_REV[symbol[-3]], 1)

def exposicao_por_buckets(positions: pd.DataFrame, data_ref: date = None,
                          taxas_mercado: Dict[str, float] = None,
                          ptax_atual: float = None) -> pd.DataFrame:
    """Calcula exposicao (DV01 + nocional) por bucket de vencimento."""
    if data_ref is None: data_ref = date.today()
    if taxas_mercado is None: taxas_mercado = {}
    if ptax_atual is None:
        ptax_atual = get_ptax(data_ref) or get_ptax_tm1(data_ref) or 5.0

    # normaliza nomes de coluna
    cols = {c.lower(): c for c in positions.columns}
    col_sym = cols.get('contrato', cols.get('symbol', ''))
    col_qty = cols.get('quantidade', cols.get('qty', ''))
    col_pu  = cols.get('pu', '')

    agg = {bk: {'dv01': 0.0, 'noc_usd': 0.0, 'noc_brl': 0.0, 'n': 0, 'syms': []}
           for bk in BUCKETS}

    for _, pos in positions.iterrows():
        sym = str(pos.get(col_sym, ''))
        qty = int(pos.get(col_qty, 0))
        if not sym or qty == 0: continue

        ct = sym[:3].upper()
        if ct not in ativos: continue

        try: mat = extrair_vencimento(sym)
        except: continue

        dias = ndias_uteis_entre(data_ref, mat) if ct in ("DI1","OC1","DAP") else (mat - data_ref).days
        if dias <= 0: continue

        taxa = taxas_mercado.get(sym, 10.0)
        ponto = valor_do_ponto[ativos.index(ct)]

        # PU
        pu_val = pos.get(col_pu) if col_pu else None
        if pu_val is not None and pd.notna(pu_val):
            pu = float(pu_val)
        elif ct in ("DI1","OC1","DAP"):
            pu = pu_di_like(taxa, dias)
        else:
            pu = pu_ddi_linear(taxa, dias)

        # DV01
        if ct in ("DI1","OC1","DAP"):
            dv01 = dv01_di_like(taxa, dias) * ponto * qty
        elif ct in ("DDI","DCO"):
            dv01 = dv01_ddi_linear_brl(taxa, dias, ptax_atual) * ponto * qty
        else:
            dv01 = 0.0

        # Nocional
        if ct in ("DDI","DCO"):
            noc_usd = (100000.0 - pu) * qty / 1000.0
            noc_brl = noc_usd * ptax_atual
        else:
            noc_usd = 0.0
            noc_brl = pu * qty * ponto / 1000.0

        bk = classificar_bucket(dias)
        agg[bk]['dv01']    += dv01
        agg[bk]['noc_usd'] += noc_usd
        agg[bk]['noc_brl'] += noc_brl
        agg[bk]['n']       += abs(qty)
        agg[bk]['syms'].append(sym)

    rows = []
    for bk in BUCKETS:
        a = agg[bk]
        rows.append({'bucket': bk,
                     'dv01_brl': round(a['dv01'], 2),
                     'nocional_usd_mil': round(a['noc_usd'], 2),
                     'nocional_brl_mil': round(a['noc_brl'], 2),
                     'num_contratos': a['n'],
                     'contratos': ', '.join(a['syms'][:5]) + ('...' if len(a['syms']) > 5 else '')})

    df = pd.DataFrame(rows)
    totais = {c: (df[c].sum() if c not in ('bucket','contratos') else '') for c in df.columns}
    totais['bucket'] = 'TOTAL'
    return pd.concat([df, pd.DataFrame([totais])], ignore_index=True)

def gerar_relatorio_exposicao(positions: pd.DataFrame, data_ref: date = None,
                              taxas_mercado: Dict[str, float] = None,
                              output_file: str = 'exposicao_buckets.xlsx') -> pd.DataFrame:
    """Gera relatorio de exposicao por buckets e salva em Excel."""
    df = exposicao_por_buckets(positions, data_ref, taxas_mercado)
    with pd.ExcelWriter(output_file, engine='openpyxl') as w:
        df.to_excel(w, sheet_name='Exposição por Bucket', index=False)
    print(f"Relatório salvo em: {output_file}")
    return df

#endregion exposicao por buckets


#region simulacao multi-dia

def _gerar_settlements(positions: Dict[str, dict], trades: List[dict],
                       d: date) -> Dict[str, float]:
    """Gera preços de ajuste estimados para todos os símbolos do dia."""
    import random
    syms = set(positions.keys()) | {tr['symbol'] for tr in trades}
    out = {}
    for sym in syms:
        pos = positions.get(sym)
        ct = pos['contract_type'] if pos else None
        if ct is None:
            for tr in trades:
                if tr['symbol'] == sym:
                    ct = tr['contract_type']; break
        if ct is None: continue

        mat = pos['maturity'] if pos else None
        if mat is None:
            for tr in trades:
                if tr['symbol'] == sym:
                    mat = tr['maturity'] if isinstance(tr['maturity'], date) else date.fromisoformat(str(tr['maturity']))
                    break

        # PU base (pela taxa de mercado + pequeno ruido)
        if ct in ("DI1", "OC1", "DAP"):
            taxa_base = get_di(d) or get_di(dia_util_anterior(d)) or 12.0
            n = ndias_uteis_entre(d, mat)
            if n <= 0: continue
            taxa = taxa_base + random.uniform(-0.3, 0.3)
            out[sym] = pu_di_like(taxa, n)
        elif ct in ("DDI", "DCO"):
            taxa = 6.0 + random.uniform(-0.5, 0.5)
            n = (mat - d).days
            if n <= 0: continue
            out[sym] = pu_ddi_linear(taxa, n)
    return out

def simular_dias(positions_iniciais: Dict[str, dict],
                 trades_por_dia: Dict[str, List[dict]],
                 output_file: str = 'relatorio_simulacao.xlsx') -> dict:
    """
    Simula múltiplos dias de trading e gera relatório Excel.

    positions_iniciais: {symbol: {contract_type, maturity, qty, last_pu}}
    trades_por_dia: {iso_date: [trades]}  (trades já expandidos, sem FRA/FRC)
    output_file: caminho do Excel de saída

    Retorna: {dias: [{date, pnl_trades, pnl_carry, pnl_total}], positions_final}
    """
    positions = {k: dict(v) for k, v in positions_iniciais.items()}
    dias_ordenados = sorted(trades_por_dia.keys())

    resultados = []
    todas_detalhes = []
    snapshots_pos = []

    for dia_iso in dias_ordenados:
        d = date.fromisoformat(dia_iso) if isinstance(dia_iso, str) else dia_iso
        trades = trades_por_dia.get(dia_iso, [])
        settlements = _gerar_settlements(positions, trades, d)

        res = processar_dia(positions, trades, settlements, d)
        res['date'] = dia_iso
        resultados.append(res)

        for det in res['detalhes']:
            det['date'] = dia_iso
            todas_detalhes.append(det)

        # snapshot das posições após o dia
        for sym, pos in positions.items():
            if pos['qty'] != 0:
                snapshots_pos.append({
                    'date': dia_iso, 'symbol': sym,
                    'contract_type': pos['contract_type'],
                    'maturity': pos['maturity'].isoformat() if isinstance(pos['maturity'], date) else pos['maturity'],
                    'qty': pos['qty'],
                    'last_pu': round(pos['last_pu'], 2)
                })

    # Monta Excel
    df_resumo = pd.DataFrame([{
        'data': r['date'], 'pnl_trades': r['pnl_trades'],
        'pnl_carry': r['pnl_carry'], 'pnl_total': r['pnl_total']
    } for r in resultados])

    df_detalhes = pd.DataFrame(todas_detalhes)
    df_posicoes = pd.DataFrame(snapshots_pos)

    # Exposição por buckets da posição final
    if snapshots_pos:
        ultimo_dia = dias_ordenados[-1]
        d_final = date.fromisoformat(ultimo_dia) if isinstance(ultimo_dia, str) else ultimo_dia
        pos_final_list = [s for s in snapshots_pos if s['date'] == ultimo_dia]
        if pos_final_list:
            df_pos_final = pd.DataFrame(pos_final_list).rename(
                columns={'symbol': 'contrato', 'qty': 'quantidade', 'last_pu': 'PU'})
            df_exp = exposicao_por_buckets(df_pos_final, data_ref=d_final)
        else:
            df_exp = pd.DataFrame()
    else:
        df_exp = pd.DataFrame()

    with pd.ExcelWriter(output_file, engine='openpyxl') as w:
        df_resumo.to_excel(w, sheet_name='Resumo PnL', index=False)
        if not df_detalhes.empty:
            df_detalhes.to_excel(w, sheet_name='Detalhes', index=False)
        if not df_posicoes.empty:
            df_posicoes.to_excel(w, sheet_name='Posições', index=False)
        if not df_exp.empty:
            df_exp.to_excel(w, sheet_name='Exposição Buckets', index=False)

    print(f"Relatório salvo em: {output_file}")
    for r in resultados:
        print(f"  {r['date']}: trades={r['pnl_trades']:+,.2f}  carry={r['pnl_carry']:+,.2f}  total={r['pnl_total']:+,.2f}")

    return {'dias': resultados, 'positions_final': positions}

#endregion simulacao multi-dia
