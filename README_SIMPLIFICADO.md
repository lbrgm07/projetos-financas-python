# Portfolio Manager - Versão Simplificada

## O que mudou?

### ✅ Código Original → Código Simplificado

| Original | Simplificado |
|----------|-------------|
| Type hints complexos (`List[date]`, `Dict[str, float]`) | Removidos ou simplificados |
| Múltiplas funções pequenas (helpers) | Funções diretas e essenciais |
| Estrutura com regions e comentários extensos | Código direto e objetivo |
| Funções abstratas (`bizdays_between`, `get_ptax_tm1`) | Implementação inline |
| Expansão FRA/FRC complexa | Removida (foco no essencial) |

### 📁 Arquivos

- **`ptfmanagerfinal.py`**: Código original completo
- **`ptfmanager_simples.py`**: Versão simplificada e procedural

## Como Usar

### 1. Calcular Exposição por Buckets

```python
from ptfmanager_simples import calcular_exposicao_buckets
import pandas as pd

# Carrega posições
positions = pd.read_excel('positions.xlsx')

# Calcula exposição
df = calcular_exposicao_buckets(positions)
print(df)
```

### 2. Com Taxas de Mercado Customizadas

```python
taxas = {
    'DI1F25': 13.85,  # DI Jan/25 @ 13.85%
    'DI1G25': 13.50,  # DI Fev/25 @ 13.50%
    'DDIF25': 6.20,   # DDI Jan/25 @ 6.20%
}

df = calcular_exposicao_buckets(
    positions,
    taxas_mercado=taxas,
    ptax_atual=5.85
)
```

### 3. Salvar Relatório em Excel

```python
from ptfmanager_simples import salvar_relatorio_excel

salvar_relatorio_excel(
    positions,
    arquivo_saida='relatorio.xlsx',
    taxas_mercado=taxas
)
```

### 4. Atualizar Posições

```python
from ptfmanager_simples import atualizar_posicoes

trades = pd.read_csv('trades.csv')
positions = atualizar_posicoes(positions, trades)
```

## Funções Principais

### `calcular_exposicao_buckets()`
Calcula exposição agregada por faixas de vencimento.

**Parâmetros:**
- `positions_df`: DataFrame com posições
- `data_ref`: Data de referência (default: hoje)
- `taxas_mercado`: Dict com taxas {símbolo: taxa%}
- `ptax_atual`: PTAX para conversão (default: última disponível)

**Retorna:**
DataFrame com colunas:
- `bucket`: Faixa de vencimento (0-6M, 6M-1Y, etc.)
- `dv01_brl`: Sensibilidade a 1bp em BRL
- `nocional_usd_mil`: Exposição em USD (milhares)
- `nocional_brl_mil`: Exposição em BRL (milhares)
- `num_contratos`: Quantidade de contratos
- `contratos`: Lista de contratos no bucket

### `salvar_relatorio_excel()`
Gera relatório em Excel formatado.

### `calcular_ajuste_posicao()`
Calcula ajuste diário de uma posição.

### `atualizar_posicoes()`
Atualiza arquivo de posições com novos trades.

### `expandir_trade_estruturado()`
Expande um trade estruturado (DIF, DAF, DAI, FRC) em duas pernas individuais.

**Parâmetros:**
- `trade`: Dict com dados do trade
- `usar_dv01`: Se True, neutraliza por DV01 (default)
- `ratio_fixo`: Ratio específico entre pernas (opcional)

**Retorna:**
Lista com 2 dicts (perna PC e perna PL)

### `expandir_lista_trades()`
Expande múltiplos trades estruturados de uma vez.

### `salvar_trades_expandidos()`
Lê CSV com trades estruturados e salva pernas expandidas.

## Estrutura de Dados

### positions.xlsx
```
contrato    | quantidade | PU        | ultimo_ajuste
------------|------------|-----------|---------------
DI1F25      | 100        | 95234.56  | 0
DDIF25      | 500        | 98765.43  | 0
```

### trades.csv
```
contrato | quantidade | PU        | data
---------|------------|-----------|----------
DI1F25   | 50         | 95200.00  | 2025-02-10
```

## Diferenças Técnicas

### Original
```python
def ndias_uteis_entre(d0: date, d1: date) -> int:
    """Dias úteis entre d0 (excl.) e d1 (incl.)"""
    if d0 > d1:
        d0, d1 = d1, d0
    cur, n = d0 + timedelta(days=1), 0
    while cur <= d1:
        if dia_util(cur): n += 1
        cur += timedelta(days=1)
    return n
```

### Simplificado
```python
def contar_dias_uteis(data_inicial, data_final):
    if data_inicial > data_final:
        data_inicial, data_final = data_final, data_inicial

    dias_uteis = 0
    data_atual = data_inicial + timedelta(days=1)
    while data_atual <= data_final:
        if eh_dia_util(data_atual):
            dias_uteis += 1
        data_atual += timedelta(days=1)
    return dias_uteis
```

## Quando Usar Cada Versão?

### Use `ptfmanagerfinal.py` se:
- Precisa de expansão FRA/FRC
- Precisa de funções auxiliares específicas
- Quer código mais "profissional"

### Use `ptfmanager_simples.py` se:
- Quer código mais fácil de entender
- Foco em exposição por buckets
- Prefere estilo procedural direto
- Está aprendendo Python/finanças

## Trades Estruturados (FRA/FRC)

### O que são?

**Trades estruturados** são operações que combinam duas pernas (um spread):
- **Perna Curta (PC)**: Vencimento mais próximo
- **Perna Longa (PL)**: Vencimento mais distante

### Tipos Suportados

| Tipo | Nome | Descrição |
|------|------|-----------|
| **DIF** | DI Futuro | Spread de DI1 (pré) |
| **DAF** | DAP Futuro | Spread de DAP (inflação) |
| **DAI** | DI Inflação | Spread DI1 com neutralização obrigatória |
| **FRC** | FRA Cupom | Spread de DDI (cupom cambial) |

### Como Funciona a Expansão?

1. **Entrada**: 1 trade estruturado
   ```
   DIF Jan/26 x Jul/25
   Compra 100 @ 13.5% / 12.8%
   ```

2. **Cálculo de Ratio**:
   - Calcula DV01 de cada perna
   - Ratio = DV01_PL / DV01_PC
   - Ajusta quantidade da perna curta

3. **Saída**: 2 pernas individuais
   ```
   Compra 100 DI1F26 @ 12.8%
   Venda 208 DI1N25 @ 13.5%
   ```

### Exemplo de Uso

```python
from ptfmanager_simples import expandir_trade_estruturado

trade = {
    'tipo': 'DIF',
    'data': date(2025, 2, 11),
    'vencimento_pc': date(2025, 7, 1),
    'vencimento_pl': date(2026, 1, 1),
    'lado': 'COMPRA',
    'quantidade': 100,
    'taxa_pc': 13.5,
    'taxa_pl': 12.8
}

pernas = expandir_trade_estruturado(trade, usar_dv01=True)

for perna in pernas:
    print(f"{perna['perna']}: {perna['lado']} {perna['quantidade']} {perna['contrato']}")
```

### Por que Neutralizar por DV01?

Sem neutralização:
- Você fica exposto ao movimento paralelo da curva
- Risco não intencional

Com neutralização:
- DV01 das duas pernas se anula
- Você fica exposto apenas ao **steepening/flattening**
- Trade mais limpo e controlado

### CSV de Trades Estruturados

Formato esperado:
```csv
tipo,data,vencimento_pc,vencimento_pl,lado,quantidade,taxa_pc,taxa_pl
DIF,2025-02-11,2025-07-01,2026-01-01,COMPRA,100,13.5,12.8
FRC,2025-02-11,2025-04-01,2026-01-01,VENDA,500,6.2,6.5
```

Uso:
```python
from ptfmanager_simples import salvar_trades_expandidos

df = salvar_trades_expandidos(
    'trades_estruturados.csv',
    'trades_expandidos.csv'
)
```

## Próximos Passos

1. Testar com seus dados reais
2. Ajustar buckets se necessário (atualmente: 0-6M, 6M-1Y, 1Y-2Y, 2Y-5Y, 5Y+)
3. Adicionar validações específicas do seu caso
4. Customizar formatação do Excel

## Suporte

Para dúvidas sobre as funções, veja os comentários no código ou os exemplos na seção `if __name__ == '__main__'` no final do arquivo.
