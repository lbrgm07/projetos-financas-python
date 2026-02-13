"""
Carrega trades de CSV, expande FRA/FRC/FAP, processa e salva relatório.
Uso: python rodar_trades_csv.py [trades.csv] [--positions positions.json] [--out relatorio.xlsx]
"""
import json, sys, os
from datetime import date, timedelta
import pandas as pd
from ptfmanagerfinal import inicializar, expandir_fra, simular_dias

# --- Argumentos ---
csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join("dados", "trades_completo.csv")
pos_path = sys.argv[sys.argv.index("--positions") + 1] if "--positions" in sys.argv else os.path.join("dados", "positions.json")
out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "relatorio.xlsx"

# --- Carrega trades do CSV e expande FRA/FRC/FAP ---
df = pd.read_csv(csv_path)
trades_raw = [{"date": r["date"], "symbol": r["symbol"], "contract_type": r["contract_type"],
               "maturity": date.fromisoformat(r["maturity"]), "side": r["side"],
               "price_input": float(r["price_input"]), "qty": int(r["qty"])}
              for _, r in df.iterrows()]

trades = expandir_fra(trades_raw)
print(f"Trades: {len(trades_raw)} brutos -> {len(trades)} expandidos")
for t in trades:
    print(f"  {t['symbol']:10s} {t['side']:4s} {t['qty']:5d}x @ {t['price_input']:.2f}  [{t['contract_type']}]")

# --- Agrupa por data ---
trades_por_dia = {}
for t in trades:
    d = t["date"] if isinstance(t["date"], str) else t["date"].isoformat()
    trades_por_dia.setdefault(d, []).append(t)

# --- Carrega positions existentes (ou começa vazio) ---
try:
    with open(pos_path) as f:
        raw = json.load(f)
    positions = {sym: {**p, "maturity": date.fromisoformat(p["maturity"])} for sym, p in raw.items()}
    print(f"\nPosições carregadas de {pos_path}: {len(positions)} símbolos")
except FileNotFoundError:
    positions = {}
    print("\nSem positions existentes, começando do zero.")

# --- Inicializa séries do BCB ---
todas_datas = sorted(trades_por_dia.keys())
inicializar(date.fromisoformat(todas_datas[0]) - timedelta(days=30),
            date.fromisoformat(todas_datas[-1]) + timedelta(days=5))

# --- Roda simulação ---
resultado = simular_dias(positions, trades_por_dia, output_file=out_path)

# --- Salva positions atualizadas ---
pos_out = {sym: {**p, "maturity": p["maturity"].isoformat() if isinstance(p["maturity"], date) else p["maturity"],
                 "last_pu": round(p["last_pu"], 4)}
           for sym, p in resultado["positions_final"].items() if p["qty"] != 0}
with open(pos_path, "w") as f:
    json.dump(pos_out, f, indent=2, ensure_ascii=False)
print(f"Posições salvas em: {pos_path}")

print("\n=== Posições finais ===")
for sym, p in resultado["positions_final"].items():
    if p["qty"] != 0:
        print(f"  {sym:10s}: {p['qty']:+5d}  PU={p['last_pu']:.2f}")
