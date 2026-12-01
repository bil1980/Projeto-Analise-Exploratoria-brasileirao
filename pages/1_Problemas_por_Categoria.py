
import streamlit as st
import plotly.express as px

from dashboard_utils import (
    carregar_dados,
    aplicar_filtros,
    formatar_percentual,
    mostrar_alerta_csv
)

st.set_page_config(
    page_title="Problemas por categoria",
    page_icon="⚠️",
    layout="wide"
)

st.title("1. Problemas por categoria")

st.write(
    "Compare a proporção de pedidos atrasados e "
    "avaliações baixas (notas 1 e 2) por categoria."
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
    c2.metric("Itens no recorte", f"{df['itens'].sum():,.0f}")
    c3.metric(
        "Taxa média de atraso",
        formatar_percentual(df["taxa_atraso"].mean())
    )

    st.divider()
    st.subheader("Comparação das taxas")

    df_grafico = df.copy()

    df_grafico["maior_taxa"] = df_grafico[
        ["taxa_atraso", "taxa_nota_baixa"]
    ].max(axis=1)

    top15 = df_grafico.nlargest(15, "maior_taxa")

    categorias = top15.sort_values(
        "maior_taxa"
    )["categoria"].tolist()

    graf = top15.melt(
        id_vars="categoria",
        value_vars=["taxa_atraso", "taxa_nota_baixa"],
        var_name="indicador",
        value_name="taxa"
    )

    graf["indicador"] = graf["indicador"].map({
        "taxa_atraso": "Atrasos",
        "taxa_nota_baixa": "Avaliações baixas"
    })

    fig = px.bar(
        graf,
        x="taxa",
        y="categoria",
        color="indicador",
        barmode="group",
        orientation="h",
        category_orders={"categoria": categorias},
        labels={
            "categoria": "Categoria",
            "taxa": "Proporção",
            "indicador": "Indicador"
        },
        title="15 categorias com maiores taxas de problemas"
    )

    fig.update_xaxes(tickformat=".0%")

    fig.update_layout(
        height=650,
        legend_title="Indicador",
        margin=dict(l=20, r=20, t=60, b=30)
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()
    st.subheader("Categorias com maiores taxas")

    a, b = st.columns(2)

    with a:
        st.markdown("**Maiores taxas de atraso**")

        st.dataframe(
            df.sort_values(
                "taxa_atraso", ascending=False
            )[
                ["categoria", "itens", "taxa_atraso", "taxa_nota_baixa"]
            ].head(10).style.format({
                "taxa_atraso": "{:.1%}",
                "taxa_nota_baixa": "{:.1%}"
            }),
            width="stretch",
            hide_index=True
        )

    with b:
        st.markdown("**Maiores taxas de avaliações baixas**")

        st.dataframe(
            df.sort_values(
                "taxa_nota_baixa", ascending=False
            )[
                ["categoria", "itens", "taxa_atraso", "taxa_nota_baixa"]
            ].head(10).style.format({
                "taxa_atraso": "{:.1%}",
                "taxa_nota_baixa": "{:.1%}"
            }),
            width="stretch",
            hide_index=True
        )

    st.divider()
    st.subheader("Leitura dos dados")

    validas = df[df["amostra_pequena"] == 0]

    if not validas.empty:
        pior_atraso = validas.loc[
            validas["taxa_atraso"].idxmax()
        ]

        pior_nota = validas.loc[
            validas["taxa_nota_baixa"].idxmax()
        ]

        st.write(
            f"Entre as categorias com pelo menos 50 itens, "
            f"**{pior_atraso['categoria']}** apresenta a maior "
            f"taxa de atraso ({pior_atraso['taxa_atraso']:.1%}), "
            f"enquanto **{pior_nota['categoria']}** apresenta "
            f"a maior taxa de avaliações baixas "
            f"({pior_nota['taxa_nota_baixa']:.1%})."
        )
    else:
        st.info(
            "Não há categorias com amostra suficiente "
            "neste recorte para destacar uma leitura."
        )

except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
