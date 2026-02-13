import pandas as pd
import numpy as np

# ---------------- Configurações ----------------
principal = 100_000
n = 12

# Taxa de 15% ao ano → mensal equivalente
taxa_aa = 0.15
juros_mensal = (1 + taxa_aa)**(1/12) - 1

# Parâmetros específicos
carencia_sacoc = 3

tipos = ['sac', 'sacoc', 'price', 'gradiente', 'americano', 'bullet', 'sacre', 'gauss', 'leasing']


# Cria arquivo Excel com abas por sistema
writer = pd.ExcelWriter('tabelas_amortizacao.xlsx', engine='xlsxwriter', datetime_format='yyyy-mm')

for tipo in tipos:
    print(f"Calculando: {tipo.upper()}")

    periodo = np.arange(1, n + 1)
    saldo = [principal]
    amortizacao, juros, prestacao = [], [], []

    
    # SAC - Sistema de Amortização Constante
    
    if tipo == 'sac':
        amort_const = principal / n
        for i in periodo:
            j = saldo[-1] * juros_mensal
            juros.append(j)
            amortizacao.append(amort_const)
            prestacao.append(amort_const + j)
            saldo.append(saldo[-1] - amort_const)

    
    # SACOC - SAC com Carência
    
    elif tipo == 'sacoc':
        amort_const = principal / (n - carencia_sacoc)
        for i in periodo:
            j = saldo[-1] * juros_mensal
            juros.append(j)
            if i <= carencia_sacoc:
                amortizacao.append(0)
                prestacao.append(j)
                saldo.append(saldo[-1])
            else:
                amortizacao.append(amort_const)
                prestacao.append(amort_const + j)
                saldo.append(saldo[-1] - amort_const)

    
    # PRICE - Sistema de Prestação Constante
    
    elif tipo == 'price':
        if juros_mensal == 0:
            prest = principal / n
        else:
            prest = principal * (juros_mensal * (1 + juros_mensal) ** n) / ((1 + juros_mensal) ** n - 1)
        saldo_atual = principal
        for i in periodo:
            j = saldo_atual * juros_mensal
            a = prest - j
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(prest)
            saldo_atual -= a
            saldo.append(saldo_atual)

    
    # GRADIENTE - Amortização Crescente
    
    elif tipo == 'gradiente':
        # Gradiente linear: peso de cada período é igual ao seu número
        total_grad = sum(i for i in periodo)
        saldo_atual = principal
        for i in periodo:
            a = principal * i / total_grad
            j = saldo_atual * juros_mensal
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(a + j)
            saldo_atual -= a
            saldo.append(saldo_atual)

    
    # AMERICANO - Principal no Final
    
    elif tipo == 'americano':
        saldo_atual = principal
        for i in periodo:
            j = saldo_atual * juros_mensal
            juros.append(j)
            a = principal if i == n else 0
            amortizacao.append(a)
            prestacao.append(j + a)
            saldo.append(saldo[-1] - a)

   
    # BULLET - Tudo no Vencimento
   
    elif tipo == 'bullet':
        for i in periodo:
            if i == n:
                j = principal * juros_mensal * n
                a = principal
            else:
                j = 0
                a = 0
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(j + a)
            saldo.append(principal if i < n else 0)

    
    # SACRE - SAC Recalculado
    
    elif tipo == 'sacre':
        saldo_atual = principal
        for i in periodo:
            a = (principal / n) * ((1 + juros_mensal) ** (n - i))
            j = saldo_atual * juros_mensal
            p = a + j
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(p)
            saldo_atual -= a
            saldo.append(saldo_atual)

    
    # GAUSS - Juros Simples
    
    elif tipo == 'gauss':
        juros_total = principal * juros_mensal * n
        saldo_atual = principal
        for i in periodo:
            j = juros_total / n
            a = principal / n
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(a + j)
            saldo_atual -= a
            saldo.append(saldo_atual)

    
    # LEASING - Entrada e Residual
    
    elif tipo == 'leasing':
        entrada = principal * 0.1
        valor_financiado = principal - entrada
        residual = principal * 0.1
        n_parcelas = n - 1
        if juros_mensal == 0:
            prest = valor_financiado / n_parcelas
        else:
            prest = valor_financiado * (juros_mensal * (1 + juros_mensal) ** n_parcelas) / ((1 + juros_mensal) ** n_parcelas - 1)
        saldo_atual = valor_financiado
        for i in periodo:
            if i < n:
                j = saldo_atual * juros_mensal
                a = prest - j
                p = prest
            else:
                j = 0
                a = residual
                p = residual
            juros.append(j)
            amortizacao.append(a)
            prestacao.append(p)
            saldo_atual -= a
            saldo.append(saldo_atual)

    # Remove primeiro elemento do saldo (que é o principal inicial)
    saldo = saldo[1:]

    # Cria DataFrame com os resultados
    df = pd.DataFrame({
        'Periodo': periodo,
        'Saldo Devedor': saldo,
        'Amortização': amortizacao,
        'Juros': juros,
        'Prestação': prestacao
    })

    # Salva na aba correspondente
    aba = tipo.upper()[:31]
    df.to_excel(writer, sheet_name=aba, index=False)

    # Ajustes de formatação
    ws = writer.sheets[aba]
    ws.freeze_panes(1, 0)

    # Ajusta largura das colunas
    for i, col in enumerate(df.columns):
        try:
            width = max(len(str(col)), *(df[col].astype(str).head(100).map(len)))
        except Exception:
            width = len(str(col))
        ws.set_column(i, i, min(22, width + 2))

# Fecha o arquivo Excel
writer.close()

print("OK: tabelas_amortizacao.xlsx gerado com uma aba por sistema.")

# plotar gráficos, para cada df
# plt.figure(figsize=(10, 6))
# plt.plot(df['Periodo'], df['Prestação'], label='Prestação')
# plt.plot(df['Periodo'], df['Amortização'], label='Amortização')
# plt.plot(df['Periodo'], df['Juros'], label='Juros')
# plt.plot(df['Periodo'], df['Saldo Devedor'], label='Saldo Devedor')
# plt.title("Sistema de Amortização")
# plt.xlabel("Mês")
# plt.ylabel("R$")
# plt.legend()
# plt.grid(True)
# plt.show()
