# Projetos de Finanças com Python

Coleção de scripts Python voltados para finanças: análise de ações e FIIs, curvas de juros, conciliação de boletas, extração de dados macro, manipulação de PDFs e automações diversas.

Cada script é independente e focado em resolver um problema específico. A pasta `dados/` contém os arquivos de suporte que alguns scripts precisam para rodar.

## Scripts

### Análise de Mercado

| Script | O que faz |
|--------|-----------|
| `Calcula Beta Ações.py` | Calcula beta de ações vs Ibovespa usando regressão (statsmodels + sklearn) e gera Excel com uma aba por ativo |
| `calcula_metricas_acoes.py` | Baixa dados de ações da B3, calcula métricas (Sharpe, Sortino, drawdown, médias móveis) e salva em Excel |
| `FIIs Analise e Drawdowns.py` | Analisa FIIs: retornos por janela temporal, contagem de drawdowns e score comparativo |
| `bootstrap_curvas.py` | Constrói curvas de juros nominal e real a partir de preços do Tesouro Direto e calcula inflação implícita (breakeven) |

### Gestão de Portfólio

| Script | O que faz |
|--------|-----------|
| `ptfmanagerfinal.py` | Módulo completo de gestão de portfólio de derivativos (DI, DDI, DAP, OC1): PnL diário, carry, DV01, exposição por buckets, expansão de FRA |
| `rodar_trades_csv.py` | Carrega trades de CSV, expande FRA/FRC/FAP e roda simulação multi-dia usando o `ptfmanagerfinal` |
| `bate_boletas_atualizado.py` | Concilia boletas de trading entre planilha interna e 3 corretoras (por preço médio e por quantidade) |

### Dados Macroeconômicos

| Script | O que faz |
|--------|-----------|
| `dadosmacroipea.py` | Baixa séries históricas do IPEA (via API) e consolida em Excel com uma aba por série |
| `dadosmacrosgs.py` | Baixa séries do SGS/Banco Central (via API) e consolida em Excel |
| `baixa_FRED.py` | Baixa séries econômicas do FRED (Federal Reserve) a partir de um JSON de códigos e salva CSV consolidado |
| `tesouro_direto.py` | Faz download do CSV de rendimentos do Tesouro Direto |
| `extrai_ipea_simples (lib ipeadatapy).py` | Exemplo mínimo de uso da biblioteca `ipeadatapy` |

### Manipulação de PDFs

| Script | O que faz |
|--------|-----------|
| `Extrai Texto PDF.py` | Extrai texto, busca padrões (CNPJ, valores, datas), faz split e merge de PDFs com PyPDF2 |
| `pdf_plumber_custom.py` | Análise completa de PDF com pdfplumber: tabelas, coordenadas, imagens, metadados. Inclui extração customizada para faturas Nubank |
| `procuralabel_pypdf.py` | Busca label específica em PDFs de uma pasta e extrai o valor associado |
| `extrai_demonstracoes.py` | Extrai tabelas de demonstrações financeiras (PDFs) usando tabula-py |

### Utilitários e Visualização

| Script | O que faz |
|--------|-----------|
| `Plota Graficos.py` | Catálogo de gráficos com matplotlib, seaborn e plotly (linha, scatter, histograma, boxplot, heatmap, subplots, etc.) |
| `Dashboard Streamlit.py` | Mini dashboard interativo com Streamlit: upload de CSV, filtros, métricas e gráfico de série temporal |
| `Manipula Arquivos.py` | Operações com arquivos: listagem, análise de tamanhos, busca por padrão, renomeação em lote, organização por extensão, compactação |
| `Copia Range e Aba.py` | Copia range de células ou aba inteira entre arquivos Excel preservando formatação |
| `calculadora de amortizações.py` | Calcula tabelas de amortização para 9 sistemas (SAC, Price, Americano, Bullet, Gauss, etc.) |
| `download_pdfs_ri.py` | Download automático de PDFs de sites de RI usando Selenium |

## Estrutura

```
├── *.py                    # Scripts (cada um independente)
├── config.example.ini      # Template de configuração (para bate_boletas)
├── dados/                  # Arquivos de suporte
│   ├── scenario*_.xlsx     # Cenários de teste para conciliação de boletas
│   ├── trades_completo.csv # Trades de exemplo para portfolio manager
│   ├── positions.json      # Posições de exemplo
│   ├── fred_series_with_frequency.json  # Códigos de séries do FRED
│   ├── feriados_nacionais.xls
│   └── inputs ipea e SGS/  # Códigos de séries IPEA e SGS
└── .gitignore
```

## Como usar

A maioria dos scripts funciona diretamente — basta rodar `python nome_do_script.py`. Alguns precisam de configuração:

- **`bate_boletas_atualizado.py`**: copie `config.example.ini` para `config.ini` e ajuste os caminhos
- **`baixa_FRED.py`**: defina a variável de ambiente `FRED_API_KEY` (chave gratuita em fred.stlouisfed.org)
- Scripts com caminhos configuráveis (como `pdf_plumber_custom.py`, `Manipula Arquivos.py`) têm as variáveis no topo do arquivo

## Dependências principais

pandas, numpy, yfinance, openpyxl, xlsxwriter, matplotlib, seaborn, plotly, streamlit, PyPDF2, pdfplumber, tabula-py, requests, statsmodels, scikit-learn, selenium, holidays, curl-cffi
