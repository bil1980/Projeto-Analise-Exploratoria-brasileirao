import streamlit as st
from dashboard_utils import carregar_dados, mostrar_alerta_csv

st.set_page_config(
    page_title="Olist | Análise de Categorias",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Análise de Categorias de Produtos — Olist")
st.subheader("Painel gerencial | Briefing 3")

# [IA] registro 4
try:
    df, arquivo = carregar_dados()
    mostrar_alerta_csv(arquivo)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Categorias analisadas", f"{df['categoria'].nunique():,}")
    c2.metric("Itens analisados", f"{df['itens'].sum():,.0f}")
    c3.metric("Receita dos itens", f"R$ {df['receita'].sum():,.2f}")
    c4.metric("Categorias com amostra pequena", f"{int(df['amostra_pequena'].sum())}")

    st.markdown("---")
    st.markdown("### Objetivo do painel")
    st.write(
        "Apoiar a Gerência de Categorias na identificação de categorias com "
        "maior concentração de atrasos e avaliações baixas, frete relativamente "
        "elevado e prioridade de revisão."
    )

    st.markdown("### Como navegar")
    st.write(
        "Use as três páginas no menu lateral para explorar cada pergunta do briefing. "
        "Os filtros de categoria e quantidade mínima de itens estão disponíveis "
        "em cada página."
    )

    st.info(
        "Atenção: categorias marcadas como amostra pequena devem ser interpretadas "
        "com cautela. As conclusões finais devem ser conferidas pela equipe à luz "
        "dos dados e das decisões registradas no diário."
    )
except Exception as erro:
    st.error(f"Não foi possível carregar a base: {erro}")
