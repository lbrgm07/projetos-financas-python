import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


# 1: CONFIGURAÇÃO DA PÁGINA

st.set_page_config(page_title="Mini Dashboard (Streamlit)", layout="wide")


# 2: CABEÇALHO E UPLOAD DE DADOS

st.title(" Mini Dashboard – Streamlit")
st.write("Carregue um CSV ou use dados de exemplo.")

uploaded = st.file_uploader("CSV", type=["csv"])


# 3: CARREGAMENTO DE DADOS (UPLOAD OU EXEMPLO)

if uploaded:
    df = pd.read_csv(uploaded)
    st.info(f" CSV carregado: {uploaded.name}")
else:
    # Gera dados de exemplo
    rng = pd.date_range("2024-01-01", periods=180, freq="D")
    df = pd.DataFrame({
        "date": rng,
        "categoria": np.random.choice(["A", "B", "C"], size=len(rng)),
        "valor": np.random.randn(len(rng)).cumsum() + 100
    })
    st.info(" Usando dados de exemplo (180 dias, 3 categorias)")


# 4: FILTROS NO SIDEBAR

st.sidebar.header("Filtros")

# Verifica se existe coluna categoria
cats = sorted(df["categoria"].unique()) if "categoria" in df.columns else []

if cats:
    pick = st.sidebar.multiselect("Categorias", cats, default=cats)
    df_f = df[df["categoria"].isin(pick)]
    st.sidebar.write(f"Selecionadas: {len(pick)} de {len(cats)}")
else:
    df_f = df
    st.sidebar.write("Nenhuma coluna 'categoria' encontrada")


# 5: MÉTRICAS (3 COLUNAS)

col1, col2, col3 = st.columns(3)

# Métrica 1: Total de linhas
col1.metric("Linhas", len(df_f))

# Métrica 2: Número de categorias únicas
if "categoria" in df_f.columns:
    col2.metric("Categorias", df_f["categoria"].nunique())
else:
    col2.metric("Categorias", "—")

# Métrica 3: Valor médio
if "valor" in df_f.columns:
    col3.metric("Valor médio", f"{df_f['valor'].mean():.2f}")
else:
    col3.metric("Valor médio", "—")


# 6: GRÁFICO DE SÉRIE TEMPORAL

if {"date", "valor"}.issubset(df_f.columns):
    st.subheader(" Série Temporal")

    # Cria gráfico de linha com Plotly
    fig = px.line(
        df_f,
        x="date",
        y="valor",
        color="categoria" if "categoria" in df_f.columns else None,
        title="Evolução do Valor ao Longo do Tempo"
    )

    # Exibe gráfico
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning(" Colunas 'date' e 'valor' necessárias para o gráfico")


# 7: TABELA DE DADOS

st.subheader(" Dados Filtrados")
st.write(f"Exibindo primeiras 50 linhas de {len(df_f)} total")
st.dataframe(df_f.head(50))


# 8: INFORMAÇÕES ADICIONAIS NO SIDEBAR

st.sidebar.markdown("---")
st.sidebar.subheader(" Sobre")
st.sidebar.write("""
Este é um mini dashboard interativo feito com Streamlit.

**Funcionalidades:**
- Upload de CSV
- Filtros por categoria
- Métricas resumidas
- Gráfico de série temporal
- Visualização de dados
""")

st.sidebar.markdown("---")
st.sidebar.caption("Desenvolvido com Streamlit + Plotly")
