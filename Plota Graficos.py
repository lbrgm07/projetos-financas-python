import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots



np.random.seed(42)
n_timeseries = 200
n_tabular = 400
data_inicio = "2025-01-01"
save_matplotlib = "matplotlib_exemplo.png"
save_plotly_html = "plotly_grafico.html"

print("=== INICIANDO GERAÇÃO DE GRÁFICOS ===")
print(f"Seed: 42")
print(f"Série temporal: {n_timeseries} pontos")
print(f"Dataset tabular: {n_tabular} registros")


#  1: GERAÇÃO DE DADOS

print("\n--- Gerando dados ---")

# Série temporal
dates = pd.date_range(data_inicio, periods=n_timeseries, freq="D")
y = np.cumsum(np.random.randn(n_timeseries)) + 50
ts = pd.DataFrame({"date": dates, "value": y})
print(f"  ✅ Série temporal: {len(ts)} registros")

# Dataset tabular misto
df = pd.DataFrame({
    "x": np.random.randn(n_tabular),
    "y": 2 * np.random.randn(n_tabular) + 0.5 * np.random.randn(n_tabular),
    "grupo": np.random.choice(["A", "B", "C"], size=n_tabular, p=[0.4, 0.35, 0.25]),
    "segmento": np.random.choice(["Varejo", "Atacado"], size=n_tabular),
})
df["valor"] = (100 + 20 * df["x"] - 10 * df["y"] + np.random.randn(n_tabular) * 5).round(2)
df["data"] = pd.to_datetime(data_inicio) + pd.to_timedelta(np.random.randint(0, 120, size=n_tabular), unit="D")
print(f"  ✅ Dataset tabular: {len(df)} registros, {len(df.columns)} colunas")


#  2: MATPLOTLIB (10 EXEMPLOS)

print("\n--- MATPLOTLIB / PYPLOT ---")

# A1) Linha simples (time series)
print("  A1) Linha simples (série temporal)")
plt.figure()
plt.plot(ts["date"], ts["value"])
plt.title("A1) Série temporal (linha)")
plt.xlabel("Data")
plt.ylabel("Valor")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# A2) Scatter
print("  A2) Scatter")
plt.figure()
plt.scatter(df["x"], df["valor"], alpha=0.6)
plt.title("A2) Scatter: x vs valor")
plt.xlabel("x")
plt.ylabel("valor")
plt.tight_layout()
plt.show()

# A3) Histograma
print("  A3) Histograma")
plt.figure()
plt.hist(df["valor"], bins=30)
plt.title("A3) Histograma de valor")
plt.xlabel("valor")
plt.ylabel("freq")
plt.tight_layout()
plt.show()

# A4) Barra (agregado por grupo)
print("  A4) Gráfico de barras (agregado)")
agg = df.groupby("grupo")["valor"].mean().sort_values()
plt.figure()
plt.bar(agg.index, agg.values)
plt.title("A4) Média de valor por grupo")
plt.xlabel("grupo")
plt.ylabel("média(valor)")
plt.tight_layout()
plt.show()

# A5) Boxplot (distribuição por grupo)
print("  A5) Boxplot")
grupos = ["A", "B", "C"]
data = [df.loc[df["grupo"] == g, "valor"].values for g in grupos]
plt.figure()
plt.boxplot(data, tick_labels=grupos)
plt.title("A5) Boxplot de valor por grupo")
plt.xlabel("grupo")
plt.ylabel("valor")
plt.tight_layout()
plt.show()

# A6) Subplots (2x2)
print("  A6) Subplots 2x2")
fig, ax = plt.subplots(2, 2, figsize=(10, 7))

ax[0, 0].plot(ts["date"], ts["value"])
ax[0, 0].set_title("A6) Time series")

ax[0, 1].scatter(df["x"], df["valor"], alpha=0.5)
ax[0, 1].set_title("A6) Scatter")

ax[1, 0].hist(df["valor"], bins=25)
ax[1, 0].set_title("A6) Hist")

ax[1, 1].bar(agg.index, agg.values)
ax[1, 1].set_title("A6) Bar")

for a in ax.ravel():
    a.tick_params(axis="x", labelrotation=30)

plt.tight_layout()
plt.show()

# A7) Linhas múltiplas + legenda
print("  A7) Múltiplas linhas")
ts2 = ts.copy()
ts2["value2"] = ts2["value"] * 0.8 + np.random.randn(len(ts2)) * 2
plt.figure()
plt.plot(ts2["date"], ts2["value"], label="value")
plt.plot(ts2["date"], ts2["value2"], label="value2")
plt.title("A7) Duas séries")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# A8) Anotação (máximo)
print("  A8) Anotação de ponto")
idx_max = ts["value"].idxmax()
dmax = ts.loc[idx_max, "date"]
vmax = ts.loc[idx_max, "value"]
plt.figure()
plt.plot(ts["date"], ts["value"])
plt.scatter([dmax], [vmax])
plt.annotate(
    "máximo",
    (dmax, vmax),
    xytext=(dmax, vmax + 5),
    arrowprops={"arrowstyle": "->"},
)
plt.title("A8) Anotação do ponto máximo")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# A9) Eixo log (cauda longa)
print("  A9) Eixo logarítmico")
vals = np.exp(np.random.randn(1000))
plt.figure()
plt.hist(vals, bins=50)
plt.yscale("log")
plt.title("A9) Hist com eixo Y log")
plt.tight_layout()
plt.show()

# A10) Salvar figura
print(f"  A10) Salvando figura em {save_matplotlib}")
plt.figure()
plt.plot(ts["date"], ts["value"])
plt.title("A10) Exemplo de salvar figura")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(save_matplotlib, dpi=200)
plt.show()
print(f"    ✅ Salvo: {save_matplotlib}")


#  3: SEABORN (9 EXEMPLOS)

print("\n--- SEABORN ---")
sns.set_theme(style="whitegrid")

# B2) Regressão
print("  B2) Regressão linear")
sns.regplot(data=df, x="x", y="valor")
plt.title("B2) Regressão: x vs valor")
plt.tight_layout()
plt.show()

# B3) Scatter com hue
print("  B3) Scatter com cores")
sns.scatterplot(data=df, x="x", y="valor", hue="grupo", alpha=0.7)
plt.title("B3) Scatter com hue=grupo")
plt.tight_layout()
plt.show()

# B4) Hist + KDE
print("  B4) Histograma com KDE")
sns.histplot(data=df, x="valor", bins=30, kde=True)
plt.title("B4) Hist + KDE")
plt.tight_layout()
plt.show()

# B5) Boxplot
print("  B5) Boxplot")
sns.boxplot(data=df, x="grupo", y="valor")
plt.title("B5) Boxplot por grupo")
plt.tight_layout()
plt.show()

# B6) Violinplot
print("  B6) Violinplot")
sns.violinplot(data=df, x="grupo", y="valor", inner="quartile")
plt.title("B6) Violin por grupo")
plt.tight_layout()
plt.show()

# B7) Barplot com IC
print("  B7) Barplot com intervalo de confiança")
sns.barplot(data=df, x="grupo", y="valor", estimator=np.mean, errorbar=("ci", 95))
plt.title("B7) Média por grupo + IC 95%")
plt.tight_layout()
plt.show()

# B8) Lineplot agregado por dia
print("  B8) Lineplot agregado")
df_daily = df.groupby(["data", "grupo"], as_index=False)["valor"].mean()
sns.lineplot(data=df_daily, x="data", y="valor", hue="grupo")
plt.title("B8) Valor médio por dia (por grupo)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# B9) Heatmap correlação
print("  B9) Heatmap de correlação")
corr = df[["x", "y", "valor"]].corr()
sns.heatmap(corr, annot=True, fmt=".2f", square=True)
plt.title("B9) Heatmap correlação")
plt.tight_layout()
plt.show()

# B10) Pairplot
print("  B10) Pairplot (pode demorar)")
sns.pairplot(df[["x", "y", "valor", "grupo"]], hue="grupo")
plt.show()


#  4: PLOTLY (9 EXEMPLOS)

print("\n--- PLOTLY ---")

# C1) Linha
print("  C1) Linha interativa")
fig = px.line(ts, x="date", y="value", title="C1) Série temporal (Plotly)")
fig.show()

# C2) Scatter com cor e hover
print("  C2) Scatter interativo")
fig = px.scatter(
    df, x="x", y="valor", color="grupo",
    hover_data=["segmento", "data"],
    title="C2) Scatter interativo"
)
fig.show()

# C3) Histograma
print("  C3) Histograma interativo")
fig = px.histogram(df, x="valor", nbins=30, title="C3) Hist interativo")
fig.show()

# C4) Boxplot
print("  C4) Boxplot interativo")
fig = px.box(df, x="grupo", y="valor", points="outliers", title="C4) Boxplot interativo")
fig.show()

# C5) Barras (média por grupo)
print("  C5) Barras agregadas")
agg_plotly = df.groupby("grupo", as_index=False)["valor"].mean().sort_values("valor")
fig = px.bar(agg_plotly, x="grupo", y="valor", title="C5) Média por grupo")
fig.show()

# C6) Facet por segmento
print("  C6) Facet grid")
fig = px.scatter(
    df, x="x", y="valor", color="grupo",
    facet_col="segmento",
    title="C6) Facet por segmento"
)
fig.show()

# C7) Graph Objects (linha)
print("  C7) Graph Objects")
fig = go.Figure()
fig.add_trace(go.Scatter(x=ts["date"], y=ts["value"], mode="lines", name="value"))
fig.update_layout(title="C7) GO: linha", xaxis_title="date", yaxis_title="value")
fig.show()

# C8) Dois eixos (secundário)
print("  C8) Dois eixos Y")
ts3 = ts.copy()
ts3["value2"] = ts3["value"] * 2 + np.random.randn(len(ts3)) * 3

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Scatter(x=ts3["date"], y=ts3["value"], name="value"), secondary_y=False)
fig.add_trace(go.Scatter(x=ts3["date"], y=ts3["value2"], name="value2"), secondary_y=True)
fig.update_layout(title="C8) Dois eixos")
fig.show()

# C9) Exportar HTML
print(f"  C9) Exportando HTML: {save_plotly_html}")
fig = px.line(ts, x="date", y="value", title="C9) Export HTML")
fig.write_html(save_plotly_html)
print(f"    ✅ Salvo: {save_plotly_html}")




