from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
POSSIVEIS_CSV = [
    ROOT / "tabela_analitica.csv",
    ROOT / "tabela_categorias_frente2.csv",
    ROOT / "data" / "tabela_analitica.csv",
    ROOT / "dados" / "processados" / "tabela_analitica_final.csv",
]

COLUNAS_ESPERADAS = [
    "categoria", "itens", "receita", "ticket_medio", "taxa_atraso",
    "taxa_nota_baixa", "razao_frete", "indice_frete",
    "frete_desproporcional", "participacao_volume", "amostra_pequena",
    "score_prioridade"
]

# [IA] registro 5
@st.cache_data
def carregar_dados():
    caminho = next((p for p in POSSIVEIS_CSV if p.exists()), None)
    if caminho is None:
        raise FileNotFoundError(
            "CSV não encontrado. Coloque 'tabela_analitica.csv' na mesma pasta "
            "do app.py ou ajuste o caminho em dashboard_utils.py."
        )
    df = pd.read_csv(caminho)
    faltantes = [c for c in COLUNAS_ESPERADAS if c not in df.columns]
    if faltantes:
        raise ValueError(
            "O CSV não corresponde à saída esperada da Frente 3. "
            f"Colunas ausentes: {faltantes}. Colunas encontradas: {list(df.columns)}"
        )
    return df, caminho.name

def aplicar_filtros(df):
    st.sidebar.header("Filtros")
    categorias = sorted(df["categoria"].dropna().astype(str).unique().tolist())
    selecionadas = st.sidebar.multiselect(
        "Categorias", categorias, default=categorias
    )
    max_itens = int(df["itens"].max()) if not df.empty else 0
    minimo = st.sidebar.slider(
        "Quantidade mínima de itens por categoria",
        min_value=0, max_value=max(1, max_itens), value=0
    )
    filtrado = df[
        df["categoria"].astype(str).isin(selecionadas)
        & (df["itens"] >= minimo)
    ].copy()
    st.sidebar.caption(f"{len(filtrado)} de {len(df)} categorias selecionadas.")
    return filtrado

def formatar_percentual(valor):
    if pd.isna(valor):
        return "Sem dados"
    return f"{valor:.1%}"

def mostrar_alerta_csv(caminho):
    st.sidebar.caption(f"Fonte: {caminho}")
