import streamlit as st
import plotly.express as px
from dashboard_utils import carregar_dados, aplicar_filtros, mostrar_alerta_csv

st.set_page_config(page_title="Categorias prioritárias", page_icon="🎯", layout="wide")
st.title("3. Categorias prioritárias")
st.write(
    "O score da Frente 2 combina participação no volume (30%) e indicadores "
    "de problemas (70%). Categorias com menos de 50 itens não recebem score."
)

# [IA] registro 3

try:
    original, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)
    df = aplicar_filtros(original)
    df = df[df["score_prioridade"].notna()].copy()
    if df.empty:
        st.warning("Não há categorias com score de prioridade no recorte selecionado.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Categorias elegíveis", len(df))
    c2.metric("Itens nas categorias", f"{df['itens'].sum():,.0f}")
    c3.metric("Maior score", f"{df['score_prioridade'].max():.3f}")

    ranking = df.sort_values("score_prioridade", ascending=False)
    fig = px.bar(
        ranking.head(15).sort_values("score_prioridade"),
        x="score_prioridade", y="categoria", orientation="h",
        color="score_prioridade",
        labels={"score_prioridade": "Score de prioridade", "categoria": "Categoria"},
        title="Até 15 categorias com maior prioridade"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Ranking completo")
    st.dataframe(
        ranking[["categoria", "itens", "participacao_volume", "taxa_atraso",
                 "taxa_nota_baixa", "score_prioridade"]].style.format({
            "participacao_volume": "{:.1%}", "taxa_atraso": "{:.1%}",
            "taxa_nota_baixa": "{:.1%}", "score_prioridade": "{:.3f}"
        }),
        use_container_width=True, hide_index=True
    )

    primeiro = ranking.iloc[0]
    st.markdown("### Leitura dos dados")
    st.write(
        f"No recorte filtrado, **{primeiro['categoria']}** ocupa a primeira posição "
        f"do ranking, com score **{primeiro['score_prioridade']:.3f}**, "
        f"{primeiro['itens']:.0f} itens e participação de "
        f"{primeiro['participacao_volume']:.1%} no volume analisado."
    )
    st.caption("O ranking segue os pesos definidos pela equipe (30% volume e 70% problemas); valide a regra antes da recomendação final.")
except Exception as erro:
    st.error(f"Erro ao montar a página: {erro}")
