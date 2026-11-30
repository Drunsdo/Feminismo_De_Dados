# site/

Arquivos usados só pelo site integrado. O `index.html` da raiz é gerado a partir deles e das
pastas das partes pelo `montar_site.py` (veja o [README principal](../README.md#3-como-montar-o-site)).

| Arquivo | Para que serve |
|---|---|
| `modelo.html` | O site sem as partes: textos das abas Início, A base, Luz, Sombra, Comparações, Os 7 Princípios, Raízes, Equipe e Apoio; estilos; gráficos. Os marcadores `@@...@@` e `__...__` são trocados pelo `montar_site.py`. Os números escritos à mão ficam no bloco `DATA_CONFIG`. |
| `dados_planilha.json` | Série mensal de notificações e raça/cor por ano, extraídas da planilha do painel. |
| `extrair_planilha.py` | Refaz o `dados_planilha.json` a partir de `visualizacao-girassois/dados/Painel_Violencias_Campinas_filtrado.xlsx` (precisa de `openpyxl`). |
| `d3.v7.min.js` | Biblioteca D3 7.8.5 (licença ISC), embutida no site para os gráficos funcionarem sem internet. |
