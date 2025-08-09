import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Análise de Voos", layout="wide")
sns.set_theme(style="whitegrid")

# Opcional: levemente menor para fontes/anotações
sns.set_context("notebook", font_scale=0.9)

st.title("Análise de Voos")

arquivo = st.file_uploader("Carregar arquivo CSV", type=["csv"])

@st.cache_data
def carregar_csv(f):
    return pd.read_csv(f)

def fig_compacto(w=5, h=3):
    return plt.subplots(figsize=(w, h))

def render(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=False)

if arquivo:
    df = carregar_csv(arquivo)

    # Conversões numéricas
    for col in ["Preco_R$", "Duracao_min", "Atraso_min"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 1 - Preço médio
    preco_medio = df["Preco_R$"].mean()

    # 2 - Mediana duração
    mediana_duracao = df["Duracao_min"].median()

    # 3 - Companhia com maior preço médio
    comp_maior_preco = df.groupby("Companhia")["Preco_R$"].mean().idxmax()

    # 4 - Atraso médio
    atraso_medio = df["Atraso_min"].mean()

    # 5 - Máximo e mínimo
    preco_max = df["Preco_R$"].max()
    preco_min = df["Preco_R$"].min()

    # 6 - Mês com maior preço médio
    mes_maior_preco = df.groupby("Mes")["Preco_R$"].mean().idxmax()

    # 7 - Origem com maior atraso médio
    origem_maior_atraso = df.groupby("Origem")["Atraso_min"].mean().idxmax()

    # 8 - Companhia com menor duração média
    comp_menor_duracao = df.groupby("Companhia")["Duracao_min"].mean().idxmin()

    # 9 - Rotas repetidas
    rotas = df["Origem"] + " -> " + df["Destino"]
    rota_freq = rotas.value_counts()
    rota_mais_frequente = rota_freq.index[0]
    qtd_mais_freq = rota_freq.iloc[0]
    existe_repetida = (rota_freq > 1).any()

    # 10 - Diferença entre mais cara e mais barata
    medias = df.groupby("Companhia")["Preco_R$"].mean()
    diferenca_preco = medias.max() - medias.min()

    # MÉTRICAS
    st.subheader("Métricas")
    st.write(f"Preço médio das passagens: **{preco_medio:.2f}**")
    st.write(f"Mediana da duração dos voos: **{mediana_duracao:.2f}** min")
    st.write(f"Companhia com maior preço médio: **{comp_maior_preco}**")
    st.write(f"Atraso médio dos voos: **{atraso_medio:.2f}** min")
    st.write(f"Preço máximo: **{preco_max:.2f}**, preço mínimo: **{preco_min:.2f}**")
    st.write(f"Mês com maior preço médio: **{mes_maior_preco}**")
    st.write(f"Origem com maior atraso médio: **{origem_maior_atraso}**")
    st.write(f"Companhia com menor duração média: **{comp_menor_duracao}**")
    st.write(f"Rota mais frequente: **{rota_mais_frequente}** ({qtd_mais_freq} ocorrências)")
    st.write(f"Há rotas repetidas? **{'Sim' if existe_repetida else 'Não'}**")
    st.write(f"Diferença de preço médio (mais cara - mais barata): **{diferenca_preco:.2f}**")

    st.markdown("---")
    st.subheader("Gráficos")

    # 11 - Gráfico de barras: preço médio por companhia
    st.write("Preço médio por companhia")
    fig, ax = fig_compacto(5, 3)
    medias.sort_values(ascending=False).plot(kind="bar", ax=ax, color="#4C78A8")
    ax.set_ylabel("Preço médio")
    ax.tick_params(axis="x", rotation=45)
    render(fig)

    # 12 - Boxplot: preços por mês
    st.write("Distribuição dos preços por mês")
    fig, ax = fig_compacto(5, 3)
    sns.boxplot(data=df, x="Mes", y="Preco_R$", ax=ax)
    ax.tick_params(axis="x", rotation=45)
    render(fig)

    # 13 - Histograma: duração dos voos
    st.write("Distribuição das durações dos voos")
    fig, ax = fig_compacto(5, 3)
    sns.histplot(df["Duracao_min"].dropna(), bins=20, ax=ax, color="#72B7B2")
    render(fig)

    # 14 - Mapa de calor: correlação
    st.write("Correlação entre preço, duração e atraso")
    fig, ax = fig_compacto(5, 3)
    corr = df[["Preco_R$", "Duracao_min", "Atraso_min"]].corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax, cbar_kws={"shrink": 0.8})
    render(fig)

    # 15 - Relação duração x preço
    st.write("Relação entre duração e preço")
    fig, ax = fig_compacto(5, 3)
    sns.scatterplot(data=df, x="Duracao_min", y="Preco_R$", ax=ax)
    render(fig)
    correlacao = df["Duracao_min"].corr(df["Preco_R$"])
    st.write(f"Correlação (r): **{correlacao:.2f}**")

    # 16 - Atraso médio por mês e por companhia
    st.write("Atraso médio por mês")
    fig, ax = fig_compacto(5, 3)
    df.groupby("Mes")["Atraso_min"].mean().plot(kind="bar", ax=ax, color="#E45756")
    ax.tick_params(axis="x", rotation=45)
    render(fig)

    st.write("Atraso médio por companhia")
    fig, ax = fig_compacto(5, 3)
    df.groupby("Companhia")["Atraso_min"].mean().plot(kind="bar", ax=ax, color="#F58518")
    ax.tick_params(axis="x", rotation=45)
    render(fig)

    variacao_mes = df.groupby("Mes")["Atraso_min"].mean().max() - df.groupby("Mes")["Atraso_min"].mean().min()
    variacao_comp = df.groupby("Companhia")["Atraso_min"].mean().max() - df.groupby("Companhia")["Atraso_min"].mean().min()
    if variacao_mes > variacao_comp:
        st.write("O atraso médio varia mais conforme o **mês**.")
    else:
        st.write("O atraso médio varia mais conforme a **companhia**.")

    # 17 - Outliers de preço por companhia
    st.write("Outliers de preço por companhia (regra 1.5 IQR)")
    outliers_info = []
    for comp, grupo in df.groupby("Companhia"):
        q1 = grupo["Preco_R$"].quantile(0.25)
        q3 = grupo["Preco_R$"].quantile(0.75)
        iqr = q3 - q1
        limite_sup = q3 + 1.5 * iqr
        outliers = grupo[grupo["Preco_R$"] > limite_sup]
        outliers_info.append({"Companhia": comp, "Qtd outliers": len(outliers)})
    st.dataframe(pd.DataFrame(outliers_info).sort_values("Qtd outliers", ascending=False))

else:
    st.info("Carregue o arquivo CSV para começar")
