from curl_cffi import requests as requests_cffi
from pathlib import Path

# ============================================================
# SEÇÃO 1: TESOURO DIRETO (curl-cffi para passar check humano)
# ============================================================
print("=== INICIANDO DOWNLOAD TESOURO DIRETO ===")

page = "https://www.tesourodireto.com.br/produtos/dados-sobre-titulos/rendimento-dos-titulos"
url = "https://www.tesourodireto.com.br/documents/d/guest/rendimento-resgatar-csv?download=true"

out = Path.cwd() / 'tesouro.csv'
out.parent.mkdir(parents=True, exist_ok=True)

headers = {
    "Accept": "text/csv,text/plain;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.6,en;q=0.4",
    "Referer": page,
}

# impersonate faz o "perfil" de TLS/headers parecer Chrome
r = requests_cffi.get(url, headers=headers, impersonate="chrome120", timeout=60)
r.raise_for_status()
out.write_bytes(r.content)

print(f"✅ Tesouro Direto salvo em: {out}")
