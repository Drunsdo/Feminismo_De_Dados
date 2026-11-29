"""Monta o site integrado "Trazer à luz" (index.html) a partir das pastas do repositório.

Cada parte do projeto vive na sua própria pasta e funciona sozinha. Este script junta as
partes num único arquivo HTML, que abre com dois cliques, sem servidor e sem internet
(o vídeo do YouTube é a única exceção):

    caminho-do-dado/   index.html + casas.csv          -> aba "O caminho do dado"
    girassol-dss/      index.html + determinantes.csv  -> aba "Determinantes"
    mapa-campinas/     dados/*.geojson + *.csv         -> mapa da aba "A história"
    analises-datasus/  resultados/*.json               -> cartões 7 a 12 da aba "Comparações"
    site/              modelo.html, dados_planilha.json e d3.v7.min.js
    midia/             girassois_sonificacao.mp4 (opcional; sem ele o site usa o YouTube)

Uso, na pasta raiz do repositório (só usa a biblioteca padrão do Python):
    python montar_site.py

Mudou um texto do tabuleiro ou do girassol, ou um número do mapa? Edite o arquivo na pasta
da parte e rode o script de novo. Não edite o index.html da raiz à mão: ele é gerado.
"""
import json
import math
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ / "index.html"


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8-sig")


def trocar(texto, antigo, novo, vezes=1):
    """Troca com conferência: se o trecho não existir, a parte mudou e o script avisa."""
    n = texto.count(antigo)
    if n != vezes:
        raise SystemExit(f"Esperava {vezes} ocorrência(s) de {antigo[:70]!r} e achei {n}. "
                         "A página da parte mudou; ajuste montar_site.py.")
    return texto.replace(antigo, novo)


def escopar_css(css, prefixo, raiz_dentro):
    """Prefixa cada seletor (ex.: '.casa' -> '#p-caminho .casa') para o estilo de uma parte
    não vazar para o resto do site."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    def pref(seletores):
        saida = []
        for s in (x.strip() for x in seletores.split(",")):
            if not s:
                continue
            if s == ":root":
                saida.append(prefixo)
            elif s in ("body", "main"):
                saida.append(f"{prefixo} {raiz_dentro}")
            elif s == "*":
                saida.append(prefixo + " *")
            else:
                saida.append(f"{prefixo} {s}")
        return ",".join(saida)

    def blocos(texto):
        res, i = [], 0
        while True:
            j = texto.find("{", i)
            if j < 0:
                break
            cab, prof, k = texto[i:j].strip(), 1, j + 1
            while prof:
                prof += {"{": 1, "}": -1}.get(texto[k], 0)
                k += 1
            corpo = texto[j + 1:k - 1]
            if cab.startswith("@keyframes"):
                res.append(cab + "{" + corpo + "}")
            elif cab.startswith("@media"):
                res.append(cab + "{" + blocos(corpo) + "}")
            else:
                res.append(pref(cab) + "{" + corpo.strip() + "}")
            i = k
        return "\n".join(res)

    return blocos(css)


def prefixar_arquivos(csv, pasta):
    """Links para arquivos da própria pasta (ex.: boletim.pdf#page=5) passam a apontar
    para pasta/boletim.pdf, porque o site fica na raiz."""
    return re.sub(r"(?<=;)(?!https?:|mailto:|#|/)([\w.\-]+\.(?:pdf|png|jpe?g|csv|html?)(?:#[^;\r\n]*)?)(?=;|\r?$)",
                  lambda m: f"{pasta}/{m.group(1)}", csv, flags=re.M)


def partes_da_pagina(html):
    css = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    corpo = re.search(r"<main>(.*?)</main>", html, re.S).group(1)
    return css, corpo


# ------------------------------------------------------------------ caminho do dado
def caminho_do_dado():
    pasta = "caminho-do-dado"
    html, csv = ler(f"{pasta}/index.html"), ler(f"{pasta}/casas.csv")
    css, corpo = partes_da_pagina(html)
    script = re.search(r'<script type="text/plain" id="casas-embutido"></script>\s*<script>(.*?)</script>', html, re.S).group(1)
    css = escopar_css(css, "#p-caminho", ".cd")
    css = trocar(css, '--serif:"Fraunces", Georgia, "Times New Roman", serif;', "--serif:var(--display);")
    css = trocar(css, '--sans:"Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;', "--sans:var(--body);")
    css += ("\n#p-caminho #painel h3{font-family:var(--sans)}"
            "\n#p-caminho .cd{background:transparent;color:var(--texto)}"
            "\n#p-caminho .cd h1{font-family:var(--display)}"
            # no site há o menu fixo no alto: o tabuleiro para logo abaixo dele
            "\n#p-caminho{--topo:calc(var(--altura-menu, 64px) + 10px)}")
    corpo = trocar(corpo, "<h1>O caminho do dado</h1>", '<span class="tag">do atendimento ao painel</span>\n  <h1>O caminho do dado</h1>')
    csv = prefixar_arquivos(csv, pasta)
    if "</script" in csv.lower():
        raise SystemExit("casas.csv contém '</script', o que quebraria a página.")
    js = (f"<!-- Conteúdo das casas: gerado de {pasta}/casas.csv por montar_site.py -->\n"
          f'<script type="text/plain" id="casas-embutido">\n{csv}\n</script>\n<script>{script}</script>')
    return css, corpo, js


# ------------------------------------------------------------------ girassol dos determinantes
def girassol_dss():
    pasta = "girassol-dss"
    html, csv = ler(f"{pasta}/index.html"), ler(f"{pasta}/determinantes.csv")
    css, corpo = partes_da_pagina(html)
    script = re.search(r'<script type="text/plain" id="dados-embutidos"></script>\s*<script>(.*?)</script>', html, re.S).group(1)
    # o tabuleiro já usa ids como "painel" e "flor"; aqui eles ganham o prefixo dss-
    css = css.replace("#painel", "#dss-painel").replace("svg#flor", "svg#dss-flor")
    css = escopar_css(css, "#p-dss", ".dss")
    css = css.replace("@keyframes abrir", "@keyframes dssAbrir").replace("animation:abrir ", "animation:dssAbrir ")
    css = trocar(css, '--serif:"Fraunces", Georgia, "Times New Roman", serif;', "--serif:var(--display);")
    css = trocar(css, '--sans:"Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;', "--sans:var(--body);")
    css += ("\n#p-dss .dss{background:transparent;color:var(--titulo)}"
            "\n#p-dss #dss-painel h3{font-family:var(--sans)}"
            "\n#p-dss .cartao-ficha b{font-family:var(--display)}")
    for a in ["painel", "anterior", "proximo", "geral", "passo", "flor"]:
        corpo = trocar(corpo, f'id="{a}"', f'id="dss-{a}"')
        script = trocar(script, f'getElementById("{a}")', f'getElementById("dss-{a}")', vezes=script.count(f'getElementById("{a}")') or 1)
    corpo = trocar(corpo, 'href="ficha_sisnov_sinan2015.pdf"', f'href="{pasta}/ficha_sisnov_sinan2015.pdf"')
    for a, b in [('getElementById("dados-embutidos")', 'getElementById("dss-dados")'),
                 ('document.querySelectorAll(".parte")', 'document.querySelectorAll("#p-dss .parte")'),
                 ('document.querySelector(".rolagem")', 'document.querySelector("#p-dss .rolagem")'),
                 ('"arco-" + it.id', '"dss-arco-" + it.id'),
                 ("`arco-${it.id}-${i}`", "`dss-arco-${it.id}-${i}`"),
                 ('const FICHA = "ficha_sisnov_sinan2015.pdf";', f'const FICHA = "{pasta}/ficha_sisnov_sinan2015.pdf";'),
                 ("rol.scrollLeft = (rol.scrollWidth - rol.clientWidth) / 2;",
                  "rol.scrollLeft = (rol.scrollWidth - rol.clientWidth) / 2;\n"
                  "  window.dssCentrar = () => { rol.scrollLeft = (rol.scrollWidth - rol.clientWidth) / 2; };")]:
        script = trocar(script, a, b)
    csv = prefixar_arquivos(csv, pasta)
    if "</script" in csv.lower():
        raise SystemExit("determinantes.csv contém '</script', o que quebraria a página.")
    js = (f"<!-- Conteúdo do girassol: gerado de {pasta}/determinantes.csv por montar_site.py -->\n"
          f'<script type="text/plain" id="dss-dados">\n{csv}\n</script>\n<script>{script}</script>')
    return css, corpo, js


# ------------------------------------------------------------------ mapa
def mapa():
    pasta = RAIZ / "mapa-campinas" / "dados"
    mun = json.loads((pasta / "limite_municipio_campinas.geojson").read_text(encoding="utf-8"))
    dist = json.loads((pasta / "distritos_saude_campinas.geojson").read_text(encoding="utf-8"))
    anel = mun["features"][0]["geometry"]["coordinates"][0]
    lon0 = sum(p[0] for p in anel) / len(anel)
    lat0 = sum(p[1] for p in anel) / len(anel)
    k, c = math.pi / 180 * 6371, math.cos(math.radians(lat0))
    km = lambda p: [round((p[0] - lon0) * k * c, 2), round((p[1] - lat0) * k, 2)]   # coordenadas planas em km
    geo = {"distritos": {}, "municipio": [km(p) for p in anel], "labels": {}}
    for f in dist["features"]:
        n = f["properties"]["distrito"]
        geo["distritos"][n] = [km(p) for p in f["geometry"]["coordinates"][0]]
        geo["labels"][n] = km([f["properties"]["rotulo_lon"], f["properties"]["rotulo_lat"]])

    num = lambda s: float(s.replace(".", "").replace(",", "."))
    linhas = (pasta / "notificacoes_por_distrito.csv").read_text(encoding="utf-8-sig").strip().splitlines()
    cab = linhas[0].split(";")
    distritos = []
    for l in linhas[1:]:
        r = dict(zip(cab, l.split(";")))
        distritos.append("{nome:%s, casos:%d, inc:%s, casos20:%d, inc20:%s}" % (
            json.dumps(r["distrito"], ensure_ascii=False), num(r["notificacoes"]), num(r["incidencia_100mil"]),
            num(r["notificacoes_20mais"]), num(r["incidencia_20mais"])))
    return geo, "[\n    " + ",\n    ".join(distritos) + "\n  ]"


# ------------------------------------------------------------------ análises do DATASUS
def datasus():
    pasta = RAIZ / "analises-datasus" / "resultados"
    arqs = {"r02": pasta / "resultados_02.json", "r03": pasta / "resultados_03.json"}
    if not all(a.exists() for a in arqs.values()):
        print("Aviso: analises-datasus/resultados/ incompleta; os cartões do DATASUS ficam de fora.")
        return None
    return {k: json.loads(a.read_text(encoding="utf-8")) for k, a in arqs.items()}


# ------------------------------------------------------------------ montagem
def montar():
    t = ler("site/modelo.html")
    css_cd, html_cd, js_cd = caminho_do_dado()
    css_dss, html_dss, js_dss = girassol_dss()
    geo, distritos = mapa()
    planilha = json.loads(ler("site/dados_planilha.json"))
    d3 = ler("site/d3.v7.min.js").replace("</script", "<\\/script")
    compacto = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))

    t = trocar(t, "/* @@CSS:caminho-do-dado@@ */", "/* ---------- O caminho do dado (gerado de caminho-do-dado/index.html) ---------- */\n" + css_cd)
    t = trocar(t, "/* @@CSS:girassol-dss@@ */", "/* ---------- O girassol dos determinantes (gerado de girassol-dss/index.html) ---------- */\n" + css_dss)
    t = trocar(t, "<!-- @@HTML:caminho-do-dado@@ -->", html_cd.strip("\n"))
    t = trocar(t, "<!-- @@HTML:girassol-dss@@ -->", html_dss.strip("\n"))
    t = trocar(t, "<!-- @@JS:caminho-do-dado@@ -->", js_cd)
    t = trocar(t, "<!-- @@JS:girassol-dss@@ -->", js_dss)
    t = trocar(t, "<!-- @@D3@@ -->", "<!-- D3 v7.8.5 (licença ISC), embutido para o site funcionar sem internet -->\n<script>" + d3 + "</script>")
    t = trocar(t, "__DISTRITOS__", distritos)
    t = trocar(t, "__MENSAL__", compacto(planilha["mensal"]))
    t = trocar(t, "__RACA__", compacto(planilha["racaPorAno"]))
    t = trocar(t, "__GEO__", compacto(geo))
    t = trocar(t, "__DATASUS__", compacto(datasus()).replace("</", "<\\/"))
    sobra = re.findall(r"@@[A-Z0-9:\-]+@@|__[A-Z]+__", t)
    if sobra:
        raise SystemExit(f"Marcadores não substituídos: {sobra}")
    SAIDA.write_text(t, encoding="utf-8")
    video = RAIZ / "midia" / "girassois_sonificacao.mp4"
    print(f"Gerado: {SAIDA.name} ({SAIDA.stat().st_size / 1e3:.0f} KB)")
    print("Vídeo:", "midia/girassois_sonificacao.mp4" if video.exists() else "não encontrado em midia/, o site vai usar o YouTube")


if __name__ == "__main__":
    montar()
