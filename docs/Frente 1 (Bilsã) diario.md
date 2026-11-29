📒 Diário de Decisões — Projeto Análise Exploratória

Responsável: [Bilsã]
Frente: 1

Utilizei a mesma estratégia de análise em todos os datasets, representado pelos codigos a seguir:




D1: Utilizei df.info(0) e df.describe para analise dos tipos das colunas e quantidade de linhas

D2: Utilizei o codigo abaixo para remover espacos inadequados,colocar todas as letras em minusculas e substituir espaços entre as palavras por "_".

D3: Na checagem das duplicatas, nenhum dataset apresentou duplicatas para possibilidade de tratamento.

D4: Na parte dos nulos , no dataset "olist_order_items_dataset" não foi encontrado nenhuma linha com dados nulos.
"olist_orders_dataset" apresentou 4.908 nulos somados;
"olist_products_dataset" apresentou 2.448 nulos;
e "olist_order_reviews_dataset" apresentou 144.903 nulos, destacando-se por ser o dataset com mais nulos dentre os demais.

Foi decidido por minha parte, substituir valores nulos do tipo object e string para 'Nao informado' para identiicar explicitamente a ausência de informação. 

Nas colunas numéricas, decidi não substituir os valores nulos automaticamente por "0", média ou mediana.
Para as colunas numéricas (Integer e Float), optou-se por não realizar substituições automáticas. Essa decisão foi tomada porque preencher valores ausentes com zero, média ou mediana sem uma investigação prévia poderia distorcer os dados e gerar informações que não representam a realidade.

D6: Transformação dos tipos de colunas com data para date.

D7: Checagem de numeros negativos, nenhum dataset apresentou valores negativos.

D8: Na análise de outliers, foi encontrado :

No total com todos os dataset foram encontrados : 61.072 outliers;
olist orders: Não foi encontrado nenhum outlier.
olist order items: Apresentou:34.545 outliers.
Products: Apresentou 11.952 outliers.
E order reviews: 14.575 outliers.

Após checagem de outliers e análise dos datasets, foi decidido manter os outliers identificados, uma vez que, após a análise, verificou-se que esses valores representam características reais dos dados, não indicando necessariamente erros ou inconsistências. Dessa forma, sua preservação evita a perda de informações relevantes e mantém a integridade da base de dados.
