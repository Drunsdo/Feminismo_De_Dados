"""Gera uma versão do mapa em arquivo único (HTML com os dados e o D3 embutidos).

Uso (na pasta do mapa):
    python gerar_arquivo_unico.py

Resultado: mapa_arquivo_unico.html, que abre direto no navegador, sem servidor e sem
internet. A versão publicada no GitHub Pages continua sendo index.html, que lê a pasta dados/.
"""
import json
from pathlib import Path

pasta = Path(__file__).resolve().parent
html = (pasta / "index.html").read_text(encoding="utf-8")
dados = {
    "distritos": json.loads((pasta / "dados/distritos_saude_campinas.geojson").read_text(encoding="utf-8")),
    "municipio": json.loads((pasta / "dados/limite_municipio_campinas.geojson").read_text(encoding="utf-8")),
    "csv": (pasta / "dados/notificacoes_por_distrito.csv").read_text(encoding="utf-8-sig"),
}
d3 = (pasta / "d3.v7.min.js").read_text(encoding="utf-8")

marca_dados = '<script type="application/json" id="dados-embutidos"></script>'
marca_d3 = '<script src="d3.v7.min.js"></script>'
for m in (marca_dados, marca_d3):
    if m not in html:
        raise SystemExit(f"Não achei {m} no index.html.")

js = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
saida = (html.replace(marca_dados, f'<script type="application/json" id="dados-embutidos">{js}</script>')
             .replace(marca_d3, "<script>" + d3.replace("</script", "<\\/script") + "</script>"))
(pasta / "mapa_arquivo_unico.html").write_text(saida, encoding="utf-8")
print("Gerado: mapa_arquivo_unico.html")
