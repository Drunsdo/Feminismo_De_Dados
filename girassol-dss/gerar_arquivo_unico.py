"""Gera uma versão do girassol em arquivo único (HTML com o CSV embutido).

Uso (na pasta do girassol):
    python gerar_arquivo_unico.py

Resultado: girassol_arquivo_unico.html, que abre direto no navegador,
sem servidor. A versão publicada no GitHub Pages continua sendo index.html,
que lê determinantes.csv.
"""
from pathlib import Path

pasta = Path(__file__).resolve().parent
html = (pasta / "index.html").read_text(encoding="utf-8")
csv = (pasta / "determinantes.csv").read_text(encoding="utf-8-sig")

marca = '<script type="text/plain" id="dados-embutidos"></script>'
if marca not in html:
    raise SystemExit("Não achei o bloco dados-embutidos no index.html.")

csv_seguro = csv.replace("</script", "<\\/script")
saida = html.replace(marca, f'<script type="text/plain" id="dados-embutidos">\n{csv_seguro}</script>')
(pasta / "girassol_arquivo_unico.html").write_text(saida, encoding="utf-8")
print("Gerado: girassol_arquivo_unico.html")
