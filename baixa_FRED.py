import json, time, requests
from pathlib import Path
from collections import Counter

import os
api_key = os.environ.get("FRED_API_KEY", "SUA_API_KEY_AQUI")  # Obtenha em https://fred.stlouisfed.org/docs/api/api_key.html
base_url = "https://api.stlouisfed.org/fred/series/observations"
here = Path(__file__).resolve().parent
out_dir = here / "fred_data"
out_dir.mkdir(parents=True, exist_ok=True)

params_base = {
    "api_key": api_key,
    "file_type": "json",
    "observation_start": "2015-01-01",
    "observation_end": "2026-12-31",
    "sort_order": "asc",
}

freq_names = {"d": "Daily", "w": "Weekly", "m": "Monthly", "q": "Quarterly", "a": "Annual"}

# Carrega dicionário de séries e deduplica
with open(here / "dados" / "fred_series_with_frequency.json", encoding="utf-8") as f:
    series_dict = json.load(f)

seen = set()
series_list = []
for series_array in series_dict.values():
    for s in series_array:
        if s["code"] not in seen:
            seen.add(s["code"])
            series_list.append((s["code"], s["frequency"]))

# Resumo por frequência
print(f"Baixando {len(series_list)} séries do FRED...")
print("Distribuição por frequência:")
for freq, count in sorted(Counter(f for _, f in series_list).items()):
    print(f"  {freq_names.get(freq, freq)} ({freq}): {count} séries")
print()

# Baixa todas as séries
all_data = {}
metadata = {}
erros = []
total = len(series_list)

for i, (code, freq) in enumerate(series_list, 1):
    try:
        resp = requests.get(base_url, params={**params_base, "series_id": code}, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        obs = data.get("observations", [])

        metadata[code] = {
            "frequency": freq,
            "count": len(obs),
            "units": data.get("units", ""),
            "title": data.get("title", ""),
        }

        for o in obs:
            if date := o.get("date", ""):
                all_data.setdefault(date, {})[code] = o.get("value", "")

        print(f"[{i}/{total}] OK {code} ({freq}) - {len(obs)} obs")

    except Exception as e:
        print(f"[{i}/{total}] ERRO {code}: {e}")
        erros.append((code, freq, str(e)))

    time.sleep(0.2)

# Salva CSV consolidado
codes = [code for code, _ in series_list]
out_csv = out_dir / "fred_all_series.csv"

with open(out_csv, "w", encoding="utf-8") as f:
    f.write("date," + ",".join(codes) + "\n")
    for date in sorted(all_data):
        valores = [all_data[date].get(c, "") for c in codes]
        f.write(date + "," + ",".join(valores) + "\n")

print(f"\n{'='*60}")
print(f"CSV consolidado salvo em: {out_csv}")
print(f"Total de datas: {len(all_data)}")

# Salva metadados
metadata_file = out_dir / "fred_metadata.json"
with open(metadata_file, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)
print(f"Metadados salvos em: {metadata_file}")

# Salva erros (se houver)
if erros:
    error_file = out_dir / "fred_errors.txt"
    with open(error_file, "w", encoding="utf-8") as f:
        f.write("CODE\tFREQUENCY\tERROR\n")
        for code, freq, erro in erros:
            f.write(f"{code}\t{freq}\t{erro}\n")
    print(f"Lista de erros salva em: {error_file}")
    print(f"Total de erros: {len(erros)}")
else:
    print("Nenhum erro encontrado!")

print(f"{'='*60}\n")
