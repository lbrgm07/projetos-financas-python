import os
import re
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin




#  Configurações
url_ri = "https://ri.ambev.com.br/relatorios-publicacoes/publicacoes-cvm-sec/"
download_dir = "downloads_ri"  # Altere para o caminho desejado na sua máquina
ano_filtro = "2025"
table_id = "table10"

print(" DOWNLOAD AUTOMÁTICO DE PDFs (RI AMBEV) ")

# Cria diretório de download
os.makedirs(download_dir, exist_ok=True)

# Configura opções do Chrome para download
opt = webdriver.ChromeOptions()
opt.add_experimental_option("prefs", {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "plugins.always_open_pdf_externally": True
})

driver = webdriver.Chrome(options=opt)
wait = WebDriverWait(driver, 20)
driver.get(url_ri)

print(f"  Acessando: {url_ri}")


# SUB- 4.1: ACEITAR COOKIES (MÚLTIPLAS TENTATIVAS)

print("  Tentando aceitar cookies...")

# Tentativa 1: Botão padrão por ID
try:
    wait.until(EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))).click()
    print(" Cookies aceitos (método 1)")
except Exception:
    # Tentativa 2: Dentro de iframe
    try:
        iframe = wait.until(EC.presence_of_element_located((
            By.XPATH,
            "//iframe[contains(translate(@src,'CONSENTCOOKIE','consentcookie'),'consent') or "
            "contains(translate(@id,'CONSENTCOOKIE','consentcookie'),'consent') or "
            "contains(translate(@name,'CONSENTCOOKIE','consentcookie'),'consent')]"
        )))
        driver.switch_to.frame(iframe)
        wait.until(EC.element_to_be_clickable((
            By.XPATH,
            "//button[contains(translate(.,'ACEITAR','aceitar'),'aceitar') or "
            "contains(translate(.,'ACCEPT','accept'),'accept') or "
            "contains(translate(.,'CONCORDO','concordo'),'concordo') or "
            "contains(translate(.,'I AGREE','i agree'),'i agree')]"
        ))).click()
        driver.switch_to.default_content()
        print("  Cookies aceitos (método 2 - iframe)")
    except Exception:
        driver.switch_to.default_content()
        # Tentativa 3: Botão por texto genérico
        try:
            wait.until(EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(translate(.,'ACEITAR','aceitar'),'aceitar') or "
                "contains(translate(.,'ACCEPT','accept'),'accept') or "
                "contains(translate(.,'CONCORDO','concordo'),'concordo') or "
                "contains(translate(.,'I AGREE','i agree'),'i agree')]"
            ))).click()
            print("  Cookies aceitos (método 3 - texto)")
        except Exception:
            print("  Não foi possível aceitar cookies (continuando...)")


# SUB- 4.2: SELECIONAR ANO NO FORMULÁRIO

print(f"  Selecionando ano: {ano_filtro}")

selects = driver.find_elements(By.CSS_SELECTOR, "form select")
ano_selecionado = False

for sel in selects:
    s = Select(sel)
    if any(o.get_attribute("value") == ano_filtro or o.text.strip() == ano_filtro for o in s.options):
        try:
            s.select_by_visible_text(ano_filtro)
            ano_selecionado = True
            print(f"   Ano {ano_filtro} selecionado")
            break
        except Exception:
            try:
                s.select_by_value(ano_filtro)
                ano_selecionado = True
                print(f"  Ano {ano_filtro} selecionado (por valor)")
                break
            except Exception:
                pass

if not ano_selecionado:
    print(f"  Ano {ano_filtro} não encontrado nos selects")


# SUB- 4.3: EXTRAIR LINKS DA TABELA

print(f"  Extraindo links da tabela #{table_id}...")

table = wait.until(EC.presence_of_element_located((By.ID, table_id)))
wait.until(lambda d: len(table.find_elements(By.CSS_SELECTOR, "a[href]")) > 0)

hrefs = []
for a in table.find_elements(By.CSS_SELECTOR, "a[href]"):
    href = a.get_attribute("href")
    if href:
        hrefs.append(urljoin(driver.current_url, href))

print(f"  {len(hrefs)} links encontrados")


# SUB- 4.4: BAIXAR PDFs COM REQUESTS (COOKIES DO SELENIUM)

print("  Iniciando downloads...")

# Cria sessão requests com cookies do Selenium
sess = requests.Session()
sess.headers.update({"User-Agent": driver.execute_script("return navigator.userAgent;")})
for c in driver.get_cookies():
    sess.cookies.set(c["name"], c["value"])

# Baixa cada PDF
for i, link in enumerate(hrefs, start=1):
    try:
        r = sess.get(link, stream=True, timeout=60)
        r.raise_for_status()

        # Extrai nome do arquivo do header Content-Disposition
        cd = r.headers.get("content-disposition", "")
        m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd, re.I)

        if m:
            filename = m.group(1)[:-4] + str(i) + '.pdf'
        else:
            base = os.path.basename(link.split("?")[0])
            filename = (base[:-4] + str(i) + '.pdf') if base else f"arquivo_{i}.pdf"

        filename = filename.replace("/", "_").replace("\\", "_").strip()

        # Salva arquivo
        path = os.path.join(download_dir, filename)
        f = open(path, "wb")
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)
        f.close()

        print(f"    [{i}/{len(hrefs)}] ✅ {filename}")

    except Exception as e:
        print(f"    [{i}/{len(hrefs)}] ❌ Erro: {e}")

driver.quit()
print(f"\n  Downloads concluídos. Arquivos salvos em: {download_dir}")

print("\n PROCESSAMENTO CONCLUÍDO ")
