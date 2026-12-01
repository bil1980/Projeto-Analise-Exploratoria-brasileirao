import streamlit as st
import plotly.express as px
from dashboard_utils import carregar_dados, aplicar_filtros, formatar_percentual, mostrar_alerta_csv

st.set_page_config(page_title="Problemas por categoria", page_icon="⚠️", layout="wide")
st.title("1. Problemas por categoria")
st.write("Compare a proporção de pedidos atrasados e de avaliações baixas (notas 1 e 2) por categoria.")

# [IA] registro 1

try:
    original, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)
    df = aplicar_filtros(original)
    if df.empty:
        st.warning("Nenhuma categoria corresponde aos filtros selecionados.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Categorias no recorte", len(df))
    c2.metric("Itens no recorte", f"{df['itens'].sum():,.0f}")
    c3.metric("Taxa média de atraso", formatar_percentual(df["taxa_atraso"].mean()))

    st.markdown("### Comparação das taxas")
    graf = df.melt(
        id_vars="categoria",
        value_vars=["taxa_atraso", "taxa_nota_baixa"],
        var_name="indicador", value_name="taxa"
    )
    graf["indicador"] = graf["indicador"].map({
        "taxa_atraso": "Atrasos",
        "taxa_nota_baixa": "Avaliações baixas"
    })
    fig = px.bar(
        graf, x="categoria", y="taxa", color="indicador", barmode="group",
        labels={"categoria": "Categoria", "taxa": "Proporção", "indicador": "Indicador"},
        title="Atrasos e avaliações baixas por categoria"
    )
    fig.update_yaxes(tickformat=".0%")
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Categorias com maiores taxas")
    a, b = st.columns(2)
    with a:
        st.caption("Maiores taxas de atraso")
        st.dataframe(
            df.sort_values("taxa_atraso", ascending=False)[
                ["categoria", "itens", "taxa_atraso", "taxa_nota_baixa"]
            ].head(10).style.format({"taxa_atraso": "{:.1%}", "taxa_nota_baixa": "{:.1%}"}),
            use_container_width=True, hide_index=True
        )
    with b:
        st.caption("Maiores taxas de avaliações baixas")
        st.dataframe(
            df.sort_values("taxa_nota_baixa", ascending=False)[
                ["categoria", "itens", "taxa_atraso", "taxa_nota_baixa"]
            ].head(10).style.format({"taxa_atraso": "{:.1%}", "taxa_nota_baixa": "{:.1%}"}),
            use_container_width=True, hide_index=True
        )

    st.markdown("### Leitura dos dados")
    validas = df[df["amostra_pequena"] == 0]
    if not validas.empty:
        pior_atraso = validas.loc[validas["taxa_atraso"].idxmax()]
        pior_nota = validas.loc[validas["taxa_nota_baixa"].idxmax()]
        st.write(
            f"No recorte filtrado, entre as categorias com pelo menos 50 itens, "
            f"**{pior_atraso['categoria']}** apresenta a maior taxa de atraso "
            f"({pior_atraso['taxa_atraso']:.1%}) e **{pior_nota['categoria']}** "
            f"apresenta a maior taxa de avaliações baixas "
            f"({pior_nota['taxa_nota_baixa']:.1%})."
        )
        st.caption("Verifique se esses resultados permanecem relevantes antes de registrar a conclusão final do grupo.")
    else:
        st.info("Não há categorias com amostra suficiente neste recorte para destacar uma leitura.")
except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
