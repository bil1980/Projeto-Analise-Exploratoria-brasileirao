import streamlit as st
import plotly.express as px
from dashboard_utils import carregar_dados, aplicar_filtros, mostrar_alerta_csv

st.set_page_config(page_title="Análise do frete", page_icon="🚚", layout="wide")
st.title("2. Frete em relação ao preço dos produtos")
st.write(
    "O índice compara a razão frete/preço de cada categoria com a razão geral "
    "da plataforma. Pela regra adotada na Frente 2, índice acima de 1,5 indica "
    "frete desproporcional."
)

# [IA] registro 2

try:
    original, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)
    df = aplicar_filtros(original)
    if df.empty:
        st.warning("Nenhuma categoria corresponde aos filtros selecionados.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Categorias no recorte", len(df))
    c2.metric("Com frete desproporcional", int((df["indice_frete"] > 1.5).sum()))
    c3.metric("Índice médio de frete", f"{df['indice_frete'].mean():.2f}x")

    fig = px.bar(
        df.sort_values("indice_frete", ascending=False),
        x="categoria", y="indice_frete",
        color="frete_desproporcional",
        labels={
            "categoria": "Categoria", "indice_frete": "Índice de frete",
            "frete_desproporcional": "Acima do limite"
        },
        title="Índice de frete por categoria"
    )
    fig.add_hline(y=1.5, line_dash="dash", annotation_text="Limite adotado: 1,5")
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Detalhamento")
    colunas = ["categoria", "itens", "receita", "frete_total", "razao_frete", "indice_frete", "frete_desproporcional"]
    st.dataframe(
        df.sort_values("indice_frete", ascending=False)[colunas].style.format({
            "receita": "R$ {:,.2f}", "frete_total": "R$ {:,.2f}",
            "razao_frete": "{:.1%}", "indice_frete": "{:.2f}x"
        }),
        use_container_width=True, hide_index=True
    )

    st.markdown("### Leitura dos dados")
    validas = df[df["amostra_pequena"] == 0]
    desproporcionais = validas[validas["indice_frete"] > 1.5]
    if not desproporcionais.empty:
        destaque = desproporcionais.sort_values("indice_frete", ascending=False).iloc[0]
        st.write(
            f"Entre as categorias com pelo menos 50 itens, **{len(desproporcionais)}** "
            f"ultrapassam o limite de 1,5. O maior índice no recorte é de "
            f"**{destaque['categoria']}** ({destaque['indice_frete']:.2f}x a referência geral)."
        )
        st.caption("O limite de 1,5 é uma decisão metodológica do grupo e deve ser validado pela distribuição observada.")
    else:
        st.info("Nenhuma categoria com amostra suficiente ultrapassou o limite de 1,5 neste recorte.")
except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
