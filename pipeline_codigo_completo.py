"""
PROJETO OLIST - CÓDIGO UNIFICADO
Frentes 1, 2 e 3: limpeza, transformação e pipeline de pré-processamento.

Ordem de execução:
    1. Frente 1: limpeza e tratamento inicial dos dados.
    2. Frente 2: montagem da base de itens e criação de indicadores por categoria.
    3. Frente 3: validações, execução do pipeline e exportação da tabela final.

Arquivos CSV necessários na mesma pasta deste script:
    - olist_orders_dataset.csv
    - olist_order_items_dataset.csv
    - olist_order_reviews_dataset.csv
    - olist_products_dataset.csv

Para executar:
    python pipeline_olist_completo.py
"""

import numpy as np
import pandas as pd


# =============================================================================
# CONFIGURAÇÕES GERAIS
# =============================================================================

# Colunas de dimensões e peso dos produtos que serão verificadas.
DIMENSOES = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
]

# [IA] registro 4: código gerado com IA
# Parâmetros utilizados nas transformações da Frente 2.
LIMITE_NOTA_BAIXA = 2
FATOR_FRETE = 1.5
LIMIAR_VARIANCIA = 1e-4
LIMIAR_CORRELACAO = 0.9
PESO_VOLUME_NO_SCORE = 0.3
MIN_ITENS = 50

# Indicadores candidatos à seleção de atributos.
ATRIBUTOS_CANDIDATOS = [
    "ticket_medio",
    "taxa_atraso",
    "taxa_nota_baixa",
    "nota_media_ponderada",
    "razao_frete",
    "indice_frete",
    "frete_por_kg",
    "log_volume_medio",
    "participacao_volume",
]

# Colunas dos produtos necessárias para montar a base analítica.
COLUNAS_PRODUTO = [
    "product_id",
    "product_category_name",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
]

# [IA] registro 13: código gerado com IA
# Colunas mínimas que precisam existir depois da limpeza.
COLUNAS_OBRIGATORIAS = {
    "orders": [
        "order_id",
        "order_status",
        "order_estimated_delivery_date",
        "order_delivered_customer_date",
    ],
    "items": ["order_id", "product_id", "price", "freight_value"],
    "reviews": [
        "order_id",
        "review_score",
        "review_answer_timestamp",
        "review_creation_date",
    ],
    "products": [
        "product_id",
        "product_category_name",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
}


# =============================================================================
# FRENTE 1 - LIMPEZA E TRATAMENTO DOS DADOS
# =============================================================================

# [IA] registro 1: código gerado com IA
def contar_outliers(serie):
    """
    Conta os valores considerados outliers pela regra do IQR.
    Os valores são apenas identificados; não são removidos.
    """
    serie = serie.dropna()

    if serie.empty:
        return 0

    q1, q3 = serie.quantile([0.25, 0.75])
    limite = 1.5 * (q3 - q1)

    return int(
        ((serie < q1 - limite) | (serie > q3 + limite)).sum()
    )


# [IA] registro 2: código gerado com IA
def limpar_dados(orders, items, reviews, products):
    """
    Recebe os quatro DataFrames brutos e devolve:
    - as tabelas após a limpeza;
    - um dicionário com os registros das alterações e verificações.
    """
    log = {}
    tabelas = {}

    # L1 - L4: padroniza colunas, verifica duplicatas, converte datas
    # e preenche valores ausentes em colunas textuais.
    dados = {
        "orders": orders,
        "items": items,
        "reviews": reviews,
        "products": products,
    }

    for nome, df in dados.items():
        df = df.copy()

        # Padronização dos nomes das colunas.
        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

        # Conta e remove linhas totalmente duplicadas.
        log[f"{nome}.duplicadas"] = int(df.duplicated().sum())
        df = df.drop_duplicates().reset_index(drop=True)

        # Converte colunas relacionadas a datas para datetime.
        for col in df.columns:
            if (
                "date" in col
                or "timestamp" in col
                or "approved_at" in col
            ):
                antes = df[col].notna().sum()
                df[col] = pd.to_datetime(df[col], errors="coerce")
                log[f"{nome}.{col}.viraram_NaT"] = int(
                    antes - df[col].notna().sum()
                )

        # Preenche valores ausentes em colunas textuais.
        # A categoria do produto é mantida sem preenchimento para que
        # os itens sem categoria possam ser identificados e contabilizados.
        texto = df.select_dtypes(
            include=["object", "string"]
        ).columns.drop(
            "product_category_name",
            errors="ignore",
        )
        df[texto] = df[texto].fillna("Não informado")

        tabelas[nome] = df

    orders = tabelas["orders"]
    items = tabelas["items"]
    reviews = tabelas["reviews"]
    products = tabelas["products"]

    # L5: mantém somente pedidos entregues que possuem as duas datas
    # necessárias para calcular se a entrega ocorreu com atraso.
    total = len(orders)

    orders = orders[
        (orders["order_status"] == "delivered")
        & orders["order_delivered_customer_date"].notna()
        & orders["order_estimated_delivery_date"].notna()
    ].reset_index(drop=True)

    log["orders.removidos"] = total - len(orders)
    log["orders.removidos_%"] = (
        round(100 * (total - len(orders)) / total, 2)
        if total > 0
        else 0
    )

    # L6: mantém itens pertencentes a pedidos entregues e remove
    # itens cujo produto não possui categoria cadastrada.
    items = items[
        items["order_id"].isin(orders["order_id"])
    ].copy()

    categoria = items["product_id"].map(
        products.set_index("product_id")["product_category_name"]
    )

    sem_categoria = categoria.isna()

    log["items.sem_categoria"] = int(sem_categoria.sum())
    log["items.receita_sem_categoria"] = round(
        items.loc[sem_categoria, "price"].sum(),
        2,
    )

    items = items.loc[~sem_categoria].reset_index(drop=True)

    # L7: mantém uma avaliação por pedido, escolhendo a mais recente.
    log["reviews.pedidos_com_mais_de_uma"] = int(
        (reviews.groupby("order_id").size() > 1).sum()
    )

    reviews = (
        reviews.sort_values(
            ["review_answer_timestamp", "review_creation_date"],
            na_position="first",
        )
        .drop_duplicates("order_id", keep="last")
        .reset_index(drop=True)
    )

    # L8: investiga outliers de preço, frete, peso e dimensões.
    # A contagem é registrada, mas nenhum valor é excluído nesta etapa.
    for col in ["price", "freight_value"]:
        log[f"items.outliers.{col}"] = contar_outliers(items[col])

    for col in DIMENSOES:
        log[f"products.outliers.{col}"] = contar_outliers(
            products[col]
        )

    # L9: registra produtos com dimensões/peso ausentes e itens
    # com preço ou frete negativo.
    log["products.dimensoes_ou_peso_ausentes"] = int(
        products[DIMENSOES].isna().any(axis=1).sum()
    )

    log["items.preco_ou_frete_negativo"] = int(
        (
            (items["price"] < 0)
            | (items["freight_value"] < 0)
        ).sum()
    )

    return {
        "orders": orders,
        "items": items,
        "reviews": reviews,
        "products": products,
        "log": log,
    }


# =============================================================================
# FRENTE 2 - TRANSFORMAÇÕES E FEATURE ENGINEERING
# =============================================================================

# [IA] registro 5: código gerado com IA
def montar_base_itens(orders, items, reviews, products):
    """
    Junta pedidos, itens, avaliações e produtos em uma base única
    no nível de item vendido.
    """

    # Seleciona pedidos entregues e as datas usadas no cálculo de atraso.
    pedidos = orders.loc[
        orders["order_status"] == "delivered",
        [
            "order_id",
            "order_estimated_delivery_date",
            "order_delivered_customer_date",
        ],
    ].copy()

    pedidos["order_estimated_delivery_date"] = pd.to_datetime(
        pedidos["order_estimated_delivery_date"]
    )
    pedidos["order_delivered_customer_date"] = pd.to_datetime(
        pedidos["order_delivered_customer_date"]
    )

    pedidos = pedidos.dropna(
        subset=[
            "order_estimated_delivery_date",
            "order_delivered_customer_date",
        ]
    )

    # Cria uma coluna booleana indicando se o pedido atrasou.
    pedidos["atrasado"] = (
        pedidos["order_delivered_customer_date"].dt.normalize()
        > pedidos["order_estimated_delivery_date"].dt.normalize()
    )

    # Garante uma avaliação por pedido, mantendo a resposta mais recente.
    avaliacoes = (
        reviews.sort_values(
            "review_answer_timestamp",
            na_position="first",
        )
        .drop_duplicates("order_id", keep="last")[
            ["order_id", "review_score"]
        ]
    )

    # Seleciona os dados principais dos itens e remove preços ausentes.
    base = items[
        ["order_id", "product_id", "price", "freight_value"]
    ].dropna(subset=["price"]).copy()

    # Relaciona os itens aos pedidos entregues e às avaliações.
    base = base.merge(
        pedidos[["order_id", "atrasado"]],
        on="order_id",
        how="inner",
    )

    base = base.merge(
        avaliacoes,
        on="order_id",
        how="left",
    )

    # Marca avaliações iguais ou inferiores ao limite definido.
    base["nota_baixa"] = (
        (base["review_score"] <= LIMITE_NOTA_BAIXA)
        .astype(float)
        .where(base["review_score"].notna())
    )

    # Calcula a participação do preço de cada item no valor total do pedido.
    total_pedido = base.groupby("order_id")["price"].transform("sum")

    base["peso_valor"] = (
        base["price"] / total_pedido
    ).replace([np.inf, -np.inf], np.nan)

    # Adiciona categoria, peso e dimensões dos produtos.
    base = base.merge(
        products[COLUNAS_PRODUTO],
        on="product_id",
        how="left",
    )

    # Remove itens sem categoria para manter o foco na análise por categoria.
    base = base.dropna(
        subset=["product_category_name"]
    ).copy()

    # Converte peso de gramas para quilogramas e calcula o volume em cm³.
    base["peso_kg"] = base["product_weight_g"] / 1000

    base["volume_cm3"] = (
        base["product_length_cm"]
        * base["product_height_cm"]
        * base["product_width_cm"]
    )

    return base[
        [
            "order_id",
            "product_id",
            "product_category_name",
            "price",
            "freight_value",
            "atrasado",
            "review_score",
            "nota_baixa",
            "peso_valor",
            "peso_kg",
            "volume_cm3",
        ]
    ].reset_index(drop=True)


# [IA] registro 6: código gerado com IA
def tabela_categorias(base):
    """
    Agrupa os itens por categoria e calcula indicadores de vendas,
    frete, entrega e avaliações.
    """
    chave = base["product_category_name"]
    grupos = base.groupby(chave)

    tabela = pd.DataFrame(index=grupos.size().index)

    # Indicadores de volume e receita.
    tabela["itens"] = grupos.size()
    tabela["receita"] = grupos["price"].sum()
    tabela["ticket_medio"] = (
        tabela["receita"] / tabela["itens"]
    )

    # Indicadores de atraso e frete.
    tabela["taxa_atraso"] = grupos["atrasado"].mean()
    tabela["frete_total"] = grupos["freight_value"].sum()
    tabela["peso_total_kg"] = grupos["peso_kg"].sum()
    tabela["volume_medio_cm3"] = grupos["volume_cm3"].mean()

    # Calcula as avaliações ponderando pela participação do item no pedido.
    pesos = base["peso_valor"].fillna(0).where(
        base["review_score"].notna(),
        0.0,
    )

    soma_pesos = pesos.groupby(chave).sum().where(
        lambda serie: serie > 0
    )

    tabela["taxa_nota_baixa"] = (
        (base["nota_baixa"].fillna(0) * pesos)
        .groupby(chave)
        .sum()
        / soma_pesos
    )

    tabela["nota_media_ponderada"] = (
        (base["review_score"].fillna(0) * pesos)
        .groupby(chave)
        .sum()
        / soma_pesos
    )

    # Compara a proporção de frete da categoria com a proporção geral da base.
    referencia = (
        base["freight_value"].sum()
        / base["price"].sum()
    )

    tabela["razao_frete"] = (
        tabela["frete_total"] / tabela["receita"]
    )

    tabela["indice_frete"] = (
        tabela["razao_frete"] / referencia
    )

    tabela["frete_desproporcional"] = (
        tabela["indice_frete"] > FATOR_FRETE
    ).astype(int)

    # Indicadores derivados de peso, volume e participação no total de itens.
    tabela["frete_por_kg"] = (
        tabela["frete_total"]
        / tabela["peso_total_kg"].where(
            lambda serie: serie > 0
        )
    )

    tabela["log_volume_medio"] = np.log1p(
        tabela["volume_medio_cm3"]
    )

    tabela["participacao_volume"] = (
        tabela["itens"] / tabela["itens"].sum()
    )

    # Identifica categorias com poucos itens para evitar comparações frágeis.
    tabela["amostra_pequena"] = (
        tabela["itens"] < MIN_ITENS
    ).astype(int)

    return tabela, referencia


# [IA] registro 7: código gerado com IA
def codificar_categorias(base):
    """Transforma as categorias em colunas binárias (one-hot encoding)."""
    return pd.get_dummies(
        base["product_category_name"],
        prefix="cat",
        dtype=int,
    )


# [IA] registro 8: código gerado com IA
def minmax(df):
    """Normaliza os valores para a escala de 0 a 1."""
    minimo = df.min()
    amplitude = df.max() - minimo
    divisor = amplitude.where(amplitude > 0, 1.0)

    return (df - minimo) / divisor


# [IA] registro 8: código gerado com IA
def zscore(df):
    """Padroniza os valores usando média e desvio-padrão."""
    desvio = df.std(ddof=0)
    divisor = desvio.where(desvio > 0, 1.0)

    return (df - df.mean()) / divisor


# [IA] registro 9: código gerado com IA
def selecionar_atributos(tabela, colunas):
    """
    Seleciona atributos removendo variáveis com baixa variância
    ou correlação muito alta com outra variável.
    """
    log = []
    X = tabela[colunas].astype(float)

    # Verifica a variância depois de normalizar as variáveis.
    variancia = minmax(X).var(ddof=0)
    mantidas = []

    for coluna in colunas:
        if variancia[coluna] > LIMIAR_VARIANCIA:
            mantidas.append(coluna)
        else:
            log.append(
                f"removida por baixa variância: {coluna} "
                f"(var={variancia[coluna]:.2e})"
            )

    # Entre as variáveis mantidas, identifica correlações elevadas.
    if mantidas:
        correlacao = X[mantidas].corr().abs()
    else:
        correlacao = pd.DataFrame()

    removidas = set()

    for i, atributo_a in enumerate(mantidas):
        if atributo_a in removidas:
            continue

        for atributo_b in mantidas[i + 1:]:
            if (
                atributo_b not in removidas
                and correlacao.loc[atributo_a, atributo_b]
                > LIMIAR_CORRELACAO
            ):
                removidas.add(atributo_b)
                log.append(
                    f"removida por correlação com {atributo_a}: "
                    f"{atributo_b} "
                    f"(|r|={correlacao.loc[atributo_a, atributo_b]:.3f})"
                )

    selecionadas = [
        coluna for coluna in mantidas
        if coluna not in removidas
    ]

    return selecionadas, log


# [IA] registro 10: código gerado com IA
def score_prioridade(cat, peso_volume=PESO_VOLUME_NO_SCORE):
    """
    Calcula um score para priorizar categorias.
    Normaliza volume, atraso e nota baixa entre todas as categorias
    (nota baixa ausente conta como 0). Categorias com amostra pequena ficam sem score.
    """
    score = pd.Series(np.nan, index=cat.index, dtype=float)

    elegivel = cat["amostra_pequena"] == 0
    if not elegivel.any():
        return score

    n = minmax(cat[["participacao_volume", "taxa_atraso", "taxa_nota_baixa"]].fillna(0))
    problema = (n["taxa_atraso"] + n["taxa_nota_baixa"]) / 2
    score.loc[elegivel] = (peso_volume * n["participacao_volume"] + (1 - peso_volume) * problema)[elegivel]
    return score


# [IA] registro 11: código gerado com IA
def transformar_frente2(base):
    """
    Cria a tabela de indicadores por categoria, seleciona atributos
    e acrescenta versões normalizadas e padronizadas.
    """
    cat, _ = tabela_categorias(base)
    cat = cat.copy()

    # Cria um código numérico para cada categoria.
    cat["codigo_categoria"] = pd.factorize(
        cat.index,
        sort=True,
    )[0]

    # Seleciona os atributos que serão usados nas análises.
    selecionadas, log = selecionar_atributos(
        cat,
        ATRIBUTOS_CANDIDATOS,
    )

    # Calcula o score de prioridade de cada categoria.
    cat["score_prioridade"] = score_prioridade(cat)

    # Adiciona versões Min-Max e Z-score dos atributos selecionados.
    if selecionadas:
        cat = cat.join(
            minmax(cat[selecionadas]).add_suffix("_minmax")
        )

        cat = cat.join(
            zscore(cat[selecionadas]).add_suffix("_zscore")
        )

    return cat, log


# =============================================================================
# FRENTE 3 - PIPELINE, REPRODUTIBILIDADE E VALIDAÇÕES
# =============================================================================

# [IA] registro 14: código gerado com IA
def verificar_limpeza(limpos):
    """
    Confere se as tabelas limpas possuem as colunas necessárias
    e se algumas regras básicas foram respeitadas.
    """

    # Verifica a existência das colunas obrigatórias.
    for nome, colunas in COLUNAS_OBRIGATORIAS.items():
        faltando = [
            coluna for coluna in colunas
            if coluna not in limpos[nome].columns
        ]

        if faltando:
            raise ValueError(
                f"{nome}: colunas ausentes {faltando}"
            )

    # Confere se todos os itens pertencem a pedidos mantidos na limpeza.
    if not limpos["items"]["order_id"].isin(
        limpos["orders"]["order_id"]
    ).all():
        raise ValueError(
            "items: há itens de pedidos que não estão na base de pedidos"
        )

    # Confere se existe apenas uma avaliação por pedido.
    if limpos["reviews"]["order_id"].duplicated().any():
        raise ValueError(
            "reviews: ainda há mais de uma avaliação por pedido"
        )

    # Confere se os preços estão preenchidos.
    if limpos["items"]["price"].isna().any():
        raise ValueError(
            "items: há preços ausentes"
        )


# [IA] registro 15: código gerado com IA
def verificar_tabela(tabela, base):
    """
    Confere se os totais da tabela por categoria correspondem
    aos valores da base de itens utilizada na transformação.
    """

    # O total de itens agrupados deve ser igual ao número de linhas da base.
    if tabela["itens"].sum() != len(base):
        raise ValueError(
            "tabela: total de itens não bate com a base"
        )

    # A soma da receita por categoria deve corresponder à receita da base.
    if abs(
        tabela["receita"].sum() - base["price"].sum()
    ) > 0.01:
        raise ValueError(
            "tabela: receita não bate com a base"
        )

    # A soma das participações deve ser igual a 1 (100%).
    if abs(
        tabela["participacao_volume"].sum() - 1
    ) > 1e-9:
        raise ValueError(
            "tabela: as participações não somam 1"
        )

    # Confere se não restaram categorias sem identificação.
    if (tabela["categoria"] == "Não informado").any():
        raise ValueError(
            "tabela: categoria 'Não informado' presente"
        )

    # As taxas devem estar no intervalo entre 0 e 1.
    for coluna in ["taxa_atraso", "taxa_nota_baixa"]:
        serie = tabela[coluna].dropna()

        if ((serie < 0) | (serie > 1)).any():
            raise ValueError(
                f"tabela: {coluna} fora do intervalo [0, 1]"
            )


# [IA] registro 16: código gerado com IA
def preprocessar(orders, items, reviews, products):
    """
    Função principal do projeto.

    Recebe os quatro DataFrames brutos, executa a Frente 1,
    depois a Frente 2 e, por fim, valida a tabela final.

    Retorna:
        tabela: tabela analítica por categoria;
        log: registros da limpeza e da seleção de atributos.
    """

    # ETAPA 1: executa a limpeza da Frente 1.
    limpos = limpar_dados(
        orders,
        items,
        reviews,
        products,
    )

    # ETAPA 2: verifica se a limpeza foi executada corretamente.
    verificar_limpeza(limpos)

    # ETAPA 3: monta a base analítica no nível de item.
    base = montar_base_itens(
        limpos["orders"],
        limpos["items"],
        limpos["reviews"],
        limpos["products"],
    )

    # ETAPA 4: executa as transformações e indicadores da Frente 2.
    tabela, log_frente2 = transformar_frente2(base)

    # Transforma o índice de categorias em uma coluna comum.
    tabela = tabela.rename_axis("categoria").reset_index()

    # ETAPA 5: valida os resultados da tabela final.
    verificar_tabela(tabela, base)

    # Junta o log da limpeza com o log da seleção de atributos.
    log_completo = {
        **limpos["log"],
        "frente2.selecao": log_frente2,
    }

    return tabela, log_completo


# [IA] registro 17: código gerado com IA
def recorte_por_pedidos(
    orders,
    items,
    reviews,
    products,
    n=500,
):
    """
    Cria um recorte pequeno dos primeiros pedidos para testes.
    Ajuda a verificar o funcionamento do pipeline sem usar
    inicialmente todo o conjunto de dados.
    """
    pedidos = orders.head(n)
    ids = pedidos["order_id"]

    return (
        pedidos,
        items[items["order_id"].isin(ids)],
        reviews[reviews["order_id"].isin(ids)],
        products,
    )


# =============================================================================
# EXECUÇÃO DO PROJETO
# =============================================================================

# [IA] registro 18: código gerado com IA
if __name__ == "__main__":

    # 1. Carrega os quatro arquivos CSV originais da Olist.
    orders = pd.read_csv("olist_orders_dataset.csv")
    items = pd.read_csv("olist_order_items_dataset.csv")
    reviews = pd.read_csv("olist_order_reviews_dataset.csv")
    products = pd.read_csv("olist_products_dataset.csv")

    # 2. Executa o pipeline completo: limpeza, transformações e validações.
    tabela, log = preprocessar(
        orders,
        items,
        reviews,
        products,
    )

    # 3. Exporta a tabela analítica final para um arquivo CSV.
    tabela.to_csv(
        "tabela_analitica.csv",
        index=False,
    )

    # 4. Exibe o registro das operações realizadas.
    print("\n========== LOG DO PROCESSAMENTO ==========")

    for chave, valor in log.items():
        print(f"{chave}: {valor}")

    # 5. Exibe um resumo da tabela final.
    print("\n========== RESULTADO FINAL ==========")
    print(
        f"Tabela final: {len(tabela)} categorias, "
        f"{tabela.shape[1]} colunas"
    )
    print("Arquivo gerado: tabela_analitica.csv")
