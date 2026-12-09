from pathlib import Path

pasta = Path(__file__).resolve().parent
html = (pasta / "index.html").read_text(encoding="utf-8")
csv = (pasta / "casas.csv").read_text(encoding="utf-8-sig")

marca = '<script type="text/plain" id="casas-embutido"></script>'
if marca not in html:
    raise SystemExit("Não achei o bloco casas-embutido no index.html.")

csv_seguro = csv.replace("</script", "<\\/script")
saida = html.replace(marca, f'<script type="text/plain" id="casas-embutido">\n{csv_seguro}</script>')
(pasta / "tabuleiro_arquivo_unico.html").write_text(saida, encoding="utf-8")
print("Gerado: tabuleiro_arquivo_unico.html")
