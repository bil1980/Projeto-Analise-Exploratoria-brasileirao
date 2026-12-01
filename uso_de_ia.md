# Registro de uso de IA

Integrantes da equipe: Késsedy, Bilsã e Ismael.
Ferramenta usada: Claude (Anthropic), em conversa de chat.
Os registros 1 a 18 correspondem aos marcadores `# [IA] registro N` dos arquivos `frente1_limpeza.py`, `frente2_olist.py` e `frente3_pipeline.py`.

| Nº | Data | Integrante | Ferramenta | Etapa e o que foi pedido | O que foi aproveitado | O que a equipe alterou ou verificou |
|---|---|---|---|---|---|---|
| 1 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 1: função para contar outliers pelo critério do IQR, sem remover linhas. | Função `contar_outliers`. | Mantivemos a regra de contar e não remover (decisão L8). Conferimos a contagem no log da execução. |
| 2 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 1: função `limpar_dados` com padronização de colunas, duplicatas, datas, textos, pedidos entregues, itens sem categoria e uma avaliação por pedido. | Estrutura geral da função e o registro em log. | Definimos as regras L1 a L9. Corrigimos erros de importação no Colab (arquivo não enviado). Conferimos os totais do log: 2.971 pedidos removidos e 1.537 itens sem categoria. |
| 3 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 1: bloco principal de execução. | Leitura dos CSVs e impressão do log. | Pedimos para remover a importação da Frente 2 e o bloco que salvava CSVs intermediários. Simplificamos o código a pedido. |
| 4 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: constantes com os parâmetros das regras D2 a D6. | Nomes e valores das constantes. | Os valores foram escolhidos pela equipe: limite 50 itens, remoção da categoria desconhecida e pesos 30% e 70%, com justificativa no diário. |
| 5 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função `montar_base_itens`, que une as tabelas e calcula atraso e nota baixa por item. | Estrutura da junção entre tabelas e o cálculo do peso por valor. | Aplicamos as regras D1 e D2. Corrigimos um `KeyError` no Colab (arquivo antigo em memória). Conferimos 108.652 itens após a remoção. |
| 6 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função `tabela_categorias`, com agregações por categoria e razões de frete. | Agregações e fórmulas de razão. | Conferimos o índice de frete e a marcação de amostra pequena (15 categorias). A análise de sensibilidade do limite de 1,5 (de 1,3 a 2,0) foi feita depois, no relatório. |
| 7 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função `codificar_categorias`, com codificação one-hot no nível do item. | Função com `pd.get_dummies`. | A codificação no nível do item não entra na tabela final por categoria, que recebe apenas o código numérico. |
| 8 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: funções `minmax` e `zscore`. | Fórmulas padrão de normalização e padronização. | Tratamos colunas constantes para não dividir por zero. Conferimos os valores normalizados da tabela. |
| 9 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função `selecionar_atributos`, com filtros de baixa variância (1e-4) e correlação (0,9). | Lógica dos dois filtros. | Os limiares foram escolhidos a partir do briefing de seleção de atributos. Conferimos quais atributos saíram. |
| 10 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função `score_prioridade`, com 30% de volume e 70% de problemas. | Fórmula do score. | A regra D6 foi definida pela equipe. A versão adotada normaliza o volume, o atraso e a nota baixa entre todas as categorias, e o score fica vazio para as categorias com amostra pequena (D4). Conferimos o score de cama, mesa e banho (0,593) contra a tabela gerada pelo pipeline. |
| 11 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: função principal `transformar_frente2`, que reúne as etapas da Frente 2. | Ordem das etapas. | Conferimos a tabela gerada: 73 categorias e colunas esperadas. |
| 12 | 30/11 | Késsedy, Bilsã e Ismael | Claude | Frente 2: bloco principal de execução de exemplo. | Estrutura do bloco. | Ajustamos os caminhos dos arquivos para os nomes da Olist. |
| 13 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: lista de colunas obrigatórias para cada tabela. | Lista de colunas. | Conferimos os nomes contra os cabeçalhos dos CSVs da Olist. |
| 14 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: função `verificar_limpeza`, que confere colunas, chaves e preços antes de montar a base. | Lógica das verificações. | Ainda não testamos a execução sobre a base completa. |
| 15 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: função `verificar_tabela`, que confere totais, receita e intervalos. | Lógica das verificações. | Conferimos os totais da tabela final (108.652 itens e R$ 13.049.522,30 de receita), que são os valores que essa verificação compara. |
| 16 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: função `preprocessar`, que reúne todo o pipeline a partir das tabelas brutas. | Ordem do pipeline. | Corrigimos erros de importação no Colab (arquivos da Frente 1 e 2 não enviados). |
| 17 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: função `recorte_por_pedidos`, para testar o pipeline com uma amostra. | Fatiamento das tabelas por pedido. | Ainda não testamos com a amostra ao vivo. |
| 18 | 01/12 | Késsedy, Bilsã e Ismael | Claude | Frente 3: bloco principal de execução. | Estrutura do bloco e gravação da tabela. | O arquivo de saída foi renomeado para `tabela_analitica.csv`. |

## Origem da Frente 2 (a confirmar)

As funções da Frente 2 (registros 4 a 12, incluindo `transformar_frente2`) foram adotadas a partir de uma versão enviada por um integrante da equipe, e não escritas inteiramente pela Késsedy na conversa. A ferramenta usada para gerar essa versão precisa ser confirmada com o integrante e registrada aqui antes da entrega: [confirmar com o integrante].
