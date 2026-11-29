"""Extrai da planilha do painel os dados que o site usa e grava site/dados_planilha.json.

A planilha é a mesma do vídeo: visualizacao-girassois/dados/Painel_Violencias_Campinas_filtrado.xlsx
(painel da Prefeitura atualizado em 16/11/2026, filtros descritos no README da visualização).

Uso, na pasta raiz do repositório:
    pip install openpyxl
    python site/extrair_planilha.py
    python montar_site.py

Os outros números do site (faixa etária, raça/cor total, campos ignorados, unidade
notificadora etc.) estão escritos à mão no bloco DATA_CONFIG de site/modelo.html.
"""
import json
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parent.parent
PLANILHA = RAIZ / "visualizacao-girassois" / "dados" / "Painel_Violencias_Campinas_filtrado.xlsx"

wb = openpyxl.load_workbook(PLANILHA, data_only=True)
eh_ano = lambda v: isinstance(v, (int, float))
# aba Mensal: ano, mês, notificações
mensal = [[int(r[0]), int(r[1]), int(r[3])] for r in wb["Mensal"].iter_rows(min_row=4, values_only=True) if eh_ano(r[0])]
# aba Raça-cor por ano: ano, Branca, Negra, Amarela, Indígena, Ignorado
raca = [[int(r[0])] + [int(x) for x in r[1:6]] for r in wb["Raça-cor por ano"].iter_rows(min_row=4, values_only=True) if eh_ano(r[0])]
saida = Path(__file__).resolve().parent / "dados_planilha.json"
saida.write_text(json.dumps({"mensal": mensal, "racaPorAno": raca}, ensure_ascii=False), encoding="utf-8")
print(f"Gravado {saida.name}: {len(mensal)} meses, {sum(m[2] for m in mensal)} notificações; {len(raca)} anos de raça/cor")
