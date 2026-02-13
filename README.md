# Sistema de Conciliação de Boletas

Sistema para conciliar boletas de trading entre planilha interna e corretoras externas.

## Requisitos

- Python 3.7+
- pandas
- numpy
- openpyxl ou xlrd (para ler Excel)

```bash
pip install pandas numpy openpyxl
```

## Configuração Inicial

### 1. Configure os caminhos dos arquivos

```bash
# Copie o arquivo de exemplo
cp config.example.ini config.ini

# Edite o config.ini com os caminhos da sua máquina
```

Abra `config.ini` e coloque os caminhos corretos para suas planilhas:

```ini
[Paths]
interno = C:\seu\caminho\scenario3_trader.xlsx
corretora_a = C:\seu\caminho\scenario3_casaa.xlsx
corretora_b = C:\seu\caminho\scenario3_casab.xlsx
corretora_c = C:\seu\caminho\scenario3_casac.xlsx
```

### 2. Estrutura das Planilhas

Suas planilhas devem conter as seguintes colunas (podem ter nomes variados, o sistema normaliza):

- **ticker** / produto
- **side** / compra/venda (aceita: C, B, BUY, V, S, SELL)
- **account_number**
- **qty** / quantity
- **price** / preco
- **broker** / corretora (somente na planilha interna)

## Como Usar

```bash
python bate_boletas_atualizado.py
```

### Arquivos de Saída

O sistema gera:

1. **`divergencias_corretora_a.xlsx`** - Divergências CASA A (por preço médio)
2. **`divergencias_qty_corretora_a.xlsx`** - Divergências CASA A (por quantidade)
3. **`divergencias_corretora_b.xlsx`** - Divergências CASA B (por preço médio)
4. **`divergencias_qty_corretora_b.xlsx`** - Divergências CASA B (por quantidade)
5. **`divergencias_corretora_c.xlsx`** - Divergências CASA C (por preço médio)
6. **`divergencias_qty_corretora_c.xlsx`** - Divergências CASA C (por quantidade)
7. **`conciliacao_final.xlsx`** - Consolidado com todas as abas

## Lógica de Conciliação

### Por Preço Médio
Agrupa por `(ticker, side, account_number)` e calcula:
- Quantidade total
- Preço médio ponderado
- Diferença entre interno vs corretora

### Por Quantidade Total
Agrupa por `(ticker, account_number)` e calcula:
- Qty BUY total
- Qty SELL total
- Qty NET (buy - sell)
- Diferenças entre interno vs corretora

## Tolerâncias

Configuráveis no `config.ini`:
- **tol_qty**: 0.01 (tolerância de quantidade)
- **tol_preco**: 0.0001 (tolerância de preço relativo)

## Estrutura do Projeto

```
.
├── bate_boletas_atualizado.py    # Script principal
├── config.ini                    # Suas configurações (NÃO commitar)
├── config.example.ini            # Template de configuração
├── dados/                        # Arquivos Excel de exemplo
│   ├── scenario3_trader.xlsx
│   ├── scenario3_casaa.xlsx
│   ├── scenario3_casab.xlsx
│   └── scenario3_casac.xlsx
└── README.md                     # Este arquivo
```

## Para Contribuidores

1. **NUNCA** comite o arquivo `config.ini` (ele está no `.gitignore`)
2. Mantenha o `config.example.ini` atualizado se adicionar novas configurações
3. Coloque arquivos de teste na pasta `dados/`

## Licença

[Adicione sua licença aqui]
