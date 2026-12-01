 
import streamlit as st
import plotly.express as px

from dashboard_utils import (
    carregar_dados,
    aplicar_filtros,
    mostrar_alerta_csv
)

st.set_page_config(
    page_title="Categorias prioritárias",
    page_icon="🎯",
    layout="wide"
)

st.title("3. Categorias prioritárias")

st.write(
    "O score da Frente 2 combina participação no volume (30%) "
    "e indicadores de problemas (70%). Categorias com menos "
    "de 50 itens não recebem score."
)

try:
    original, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)

    df = aplicar_filtros(original)
    df = df[df["score_prioridade"].notna()].copy()

    if df.empty:
        st.warning(
            "Não há categorias com score de prioridade "
            "no recorte selecionado."
        )
        st.stop()

    ranking = df.sort_values(
        "score_prioridade",
        ascending=False
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Categorias elegíveis",
        len(ranking)
    )

    c2.metric(
        "Itens nas categorias",
        f"{ranking['itens'].sum():,.0f}"
    )

    c3.metric(
        "Maior score",
        f"{ranking['score_prioridade'].max():.3f}"
    )

    st.divider()

    st.subheader("Ranking das 15 categorias prioritárias")

    top15 = ranking.head(15).copy()
    top15 = top15.sort_values("score_prioridade")

    fig = px.bar(
        top15,
        x="score_prioridade",
        y="categoria",
        orientation="h",
        color="score_prioridade",
        color_continuous_scale="Blues",
        text="score_prioridade",
        labels={
            "categoria": "Categoria",
            "score_prioridade": "Score de prioridade"
        },
        title="15 categorias com maior prioridade"
    )

    fig.update_traces(
        texttemplate="%{text:.3f}",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        height=650,
        margin=dict(l=20, r=80, t=60, b=30),
        coloraxis_colorbar_title="Score"
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Classificação completa")

    colunas = [
        "categoria",
        "itens",
        "participacao_volume",
        "taxa_atraso",
        "taxa_nota_baixa",
        "score_prioridade"
    ]

    tabela = ranking[colunas].copy()

    st.dataframe(
        tabela.style.format({
            "participacao_volume": "{:.1%}",
            "taxa_atraso": "{:.1%}",
            "taxa_nota_baixa": "{:.1%}",
            "score_prioridade": "{:.3f}"
        }),
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("Interpretação dos resultados")

    maior = ranking.iloc[0]

    st.success(
        f"A categoria **{maior['categoria']}** apresenta "
        f"a maior prioridade de revisão, com score de "
        f"**{maior['score_prioridade']:.3f}**."
    )

    st.write(
        "A classificação considera a participação no volume "
        "de itens e os indicadores de problemas definidos "
        "na metodologia da Frente 2. As categorias com maior "
        "pontuação devem receber atenção prioritária da "
        "Gerência de Categorias."
    )

except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
