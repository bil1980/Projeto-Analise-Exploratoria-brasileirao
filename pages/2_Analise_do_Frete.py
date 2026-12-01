    
import streamlit as st
import plotly.express as px

from dashboard_utils import (
    carregar_dados,
    aplicar_filtros,
    mostrar_alerta_csv
)

st.set_page_config(
    page_title="Análise do frete",
    page_icon="🚚",
    layout="wide"
)

st.title("2. Frete em relação ao preço dos produtos")

st.write(
    "O índice compara a razão frete/preço de cada categoria "
    "com a razão geral da plataforma. Pela regra adotada na "
    "Frente 2, índice acima de 1,5 indica frete desproporcional."
)

try:
    original, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)

    df = aplicar_filtros(original)

    if df.empty:
        st.warning("Nenhuma categoria corresponde aos filtros.")
        st.stop()

    c1, c2, c3 = st.columns(3)

    c1.metric("Categorias no recorte", len(df))

    c2.metric(
        "Com frete desproporcional",
        int((df["indice_frete"] > 1.5).sum())
    )

    c3.metric(
        "Índice médio de frete",
        f"{df['indice_frete'].mean():.2f}x"
    )

    st.divider()

    st.subheader("Categorias com maior índice de frete")

    top15 = df.nlargest(15, "indice_frete").copy()

    top15["classificacao"] = top15["indice_frete"].apply(
        lambda x: "Acima do limite" if x > 1.5 else "Dentro do limite"
    )

    top15 = top15.sort_values("indice_frete")

    fig = px.bar(
        top15,
        x="indice_frete",
        y="categoria",
        orientation="h",
        color="classificacao",
        color_discrete_map={
            "Acima do limite": "#E76F51",
            "Dentro do limite": "#2878B5"
        },
        text="indice_frete",
        labels={
            "categoria": "Categoria",
            "indice_frete": "Índice de frete",
            "classificacao": "Classificação"
        },
        title="15 categorias com maior índice de frete"
    )

    fig.add_vline(
        x=1.5,
        line_dash="dash",
        line_color="#F4C542",
        annotation_text="Limite: 1,5"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}x",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        height=650,
        margin=dict(l=20, r=80, t=60, b=30),
        legend_title="Classificação"
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Detalhamento das categorias")

    colunas = [
        "categoria",
        "itens",
        "receita",
        "frete_total",
        "razao_frete",
        "indice_frete",
        "frete_desproporcional"
    ]

    detalhes = df.sort_values(
        "indice_frete",
        ascending=False
    )[colunas].copy()

    st.dataframe(
        detalhes,
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("Interpretação dos resultados")

    acima = df[df["indice_frete"] > 1.5]

    st.write(
        f"Foram identificadas **{len(acima)} categorias** "
        f"com índice de frete superior a 1,5, considerando "
        f"os filtros selecionados."
    )

    if not acima.empty:
        maior = acima.loc[acima["indice_frete"].idxmax()]

        st.info(
            f"A categoria **{maior['categoria']}** apresenta "
            f"o maior índice de frete, de "
            f"**{maior['indice_frete']:.2f}x**."
        )
    else:
        st.success(
            "Nenhuma categoria ultrapassou o limite de 1,5 "
            "no recorte selecionado."
        )

except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
