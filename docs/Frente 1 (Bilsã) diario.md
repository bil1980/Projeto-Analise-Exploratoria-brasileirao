📒 Diário de Decisões — Projeto de Análise Exploratória

Responsável: Bilsã
Frente: 1 — Limpeza e Tratamento dos Dados
Briefing: 3 — Gerência de Categorias de Produtos

1. Objetivo

A Frente 1 teve como objetivo realizar a limpeza e o tratamento inicial dos datasets do projeto Olist, garantindo maior qualidade, consistência e confiabilidade dos dados utilizados nas etapas posteriores da análise exploratória.

As decisões foram tomadas considerando a estrutura dos dados, a finalidade da análise e a necessidade de preservar informações relevantes para o briefing de Gerência de Categorias de Produtos.

2. Decisões de limpeza e tratamento

D1 — Padronização dos nomes das colunas

Foi realizada a padronização dos nomes das colunas de todos os datasets, removendo espaços desnecessários, convertendo letras para minúsculas e substituindo espaços entre palavras por underscores (_).

Justificativa: facilitar a manipulação dos dados, manter um padrão entre as tabelas e evitar problemas durante a utilização das colunas no Python.

D2 — Remoção de duplicatas

Foi realizada a verificação de registros duplicados em cada tabela. As duplicatas identificadas foram removidas por meio do método drop_duplicates().

A quantidade de registros duplicados encontrados e removidos foi contabilizada no log de execução.

Justificativa: evitar a repetição indevida de registros e possíveis distorções nos resultados das análises.

D3 — Conversão de colunas de datas

As colunas que representam datas foram convertidas utilizando pd.to_datetime() com o parâmetro errors='coerce'.

Os valores que não puderam ser convertidos foram transformados em NaT, e suas quantidades foram contabilizadas no log.

Justificativa: garantir que as datas fossem reconhecidas corretamente pelo Pandas, permitindo análises temporais e operações envolvendo períodos.

D4 — Tratamento de valores nulos em colunas textuais

Os valores ausentes em colunas do tipo texto foram preenchidos com 'Não informado', com exceção das categorias de produtos, que receberam um tratamento específico descrito na decisão L6.

Justificativa: identificar explicitamente a ausência de informações sem excluir registros que ainda poderiam ser relevantes para a análise.

D5 — Seleção de pedidos entregues

Foram mantidos na análise apenas os pedidos que apresentam status de entrega concluída, data de entrega preenchida e data estimada de entrega preenchida.

Justificativa: garantir que a análise considere pedidos efetivamente entregues e que possuam informações suficientes para avaliar aspectos relacionados à entrega e ao desempenho dos produtos.

D6 — Remoção de itens sem categoria de produto

Os itens que não apresentavam categoria de produto identificada foram removidos da base utilizada na análise.

A quantidade de registros removidos e a receita correspondente foram contabilizadas no log de execução.

Justificativa: como o objetivo do projeto é realizar uma análise voltada à gerência de categorias de produtos, a ausência dessa informação impossibilita a classificação adequada dos itens e pode comprometer as análises por categoria.

D7 — Tratamento de avaliações repetidas por pedido

Quando um mesmo pedido apresentava mais de uma avaliação, foi mantida somente a avaliação mais recente.

A quantidade de pedidos que apresentavam avaliações múltiplas foi registrada no log.

Justificativa: evitar que um mesmo pedido tenha peso excessivo nas análises de avaliações, mantendo uma única avaliação representativa por pedido.

D8 — Investigação de outliers

Foram analisados possíveis outliers nas colunas relacionadas a preços, fretes e dimensões dos produtos.

Os valores identificados foram contabilizados e sinalizados, mas não foram removidos automaticamente.

Justificativa: os valores extremos podem representar características reais dos produtos e das operações comerciais. A remoção automática poderia causar perda de informações relevantes e prejudicar os resultados da análise.

D9 — Valores ausentes em dimensões e peso dos produtos

Os valores ausentes nas colunas de dimensões e peso dos produtos foram mantidos, sem substituição automática por zero, média ou mediana.

Consequentemente, o volume dos produtos que apresentam dimensões ausentes permaneceu vazio.

Justificativa: preencher essas informações sem conhecimento dos valores reais poderia gerar medidas incorretas e comprometer análises relacionadas às características físicas dos produtos.