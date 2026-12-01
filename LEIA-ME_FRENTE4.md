# Frente 4 — Painel Streamlit (Olist, Briefing 3)

## Arquivos
- `app.py`: página inicial e indicadores gerais.
- `pages/`: três páginas, uma para cada pergunta do briefing.
- `dashboard_utils.py`: leitura do CSV e filtros compartilhados.
- `requirements.txt`: dependências.

## Preparação
1. Copie os arquivos desta pasta para a pasta principal do projeto.
2. Coloque o CSV gerado pela Frente 3 na mesma pasta de `app.py` com o nome `tabela_analitica.csv`.
   O código também procura `tabela_categorias_frente2.csv`, `data/tabela_analitica.csv`
   e `dados/processados/tabela_analitica_final.csv`.
3. Instale as dependências:
   python -m pip install -r requirements.txt
4. Execute:
   `streamlit run app.py`

## Publicação
Envie `app.py`, `dashboard_utils.py`, a pasta `pages/`, `requirements.txt` e o CSV para
o repositório GitHub. No Streamlit Community Cloud, selecione o repositório e indique
`app.py` como arquivo principal.

## Atenção metodológica
- O CSV esperado é a tabela agregada por categoria gerada pela Frente 3.
- Os filtros disponíveis são categoria e quantidade mínima de itens. Não há filtro por estado
  porque a tabela agregada da Frente 3 não contém coluna de estado.
- O limite de frete 1,5 e os pesos do score (30% volume; 70% problemas) vêm das decisões
  documentadas na Frente 2. A equipe deve validar e explicar essas escolhas.
- As caixas de “Leitura dos dados” apresentam descrições calculadas a partir do CSV.
  A equipe deve conferir os resultados e formular suas próprias conclusões e recomendações
  para cumprir a orientação do trabalho.
- O trabalho exige registrar o uso de IA em `uso_de_ia.md` e marcar trechos de código
  assistidos por IA conforme as regras do PDF.

## Acesso ao painel

O painel pode ser executado localmente com o comando:

streamlit run app.py

Após a publicação no Streamlit Community Cloud,
o acesso será realizado por meio do link público
gerado pela plataforma.

