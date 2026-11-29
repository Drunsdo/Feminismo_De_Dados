"""Gera os polígonos dos seis distritos de saúde de Campinas.

A Prefeitura não publica os limites dos distritos em formato geográfico (shapefile ou
GeoJSON). Por isso este script parte da imagem do mapa de distritos da Secretaria
Municipal de Saúde e a encaixa no limite oficial do município (IBGE):

1. separa os distritos da imagem pela cor de cada um;
2. encaixa a imagem no contorno do IBGE com uma transformação afim (algoritmo ECC do
   OpenCV), partindo da escala gráfica da imagem (10 km = 208 px, cerca de 48 m/px);
3. contorna cada distrito, recorta pelo limite do IBGE e converte para latitude e longitude;
4. calcula um ponto de rótulo por distrito (o ponto mais distante das bordas).

Uso, dentro da pasta metodo:
    pip install -r requirements.txt
    python gerar_distritos.py

Entradas (pasta entrada/):
    mapa_distritos_sms.png       mapa dos distritos (SMS/Devisa Campinas)
    limite_ibge_campinas.json    limite municipal do IBGE (via github.com/luizpedone/municipal-brazilian-geodata)

Saídas (pasta ../dados/):
    distritos_saude_campinas.geojson
    limite_municipio_campinas.geojson

Limitação: as divisas internas são aproximadas (vêm de uma imagem). Servem para um mapa
temático, não para decidir a que distrito pertence um endereço.
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

AQUI = Path(__file__).resolve().parent
ENTRADA, SAIDA = AQUI / "entrada", AQUI.parent / "dados"

NOMES = ["Leste", "Noroeste", "Norte", "Sudoeste", "Sul", "Suleste"]
# cor de cada distrito na imagem da SMS (RGB)
CORES = {"Leste": (173, 255, 251), "Noroeste": (250, 215, 220), "Norte": (171, 255, 174),
         "Sudoeste": (216, 172, 252), "Sul": (244, 252, 184), "Suleste": (253, 212, 137)}
RES = 15.0                 # metros por pixel da grade de trabalho
ESCALA_IMAGEM = 48.08      # metros por pixel da imagem original (escala gráfica 10 km = 208 px)
R_TERRA = 6371000.0
FONTE = "Divisas internas digitalizadas do mapa da SMS/Devisa Campinas; limite externo IBGE"


def segmentar():
    """1. Rótulo de distrito (0–5) para cada pixel da imagem; -1 fora do município."""
    im = np.array(Image.open(ENTRADA / "mapa_distritos_sms.png").convert("RGB")).astype(int)
    dist = np.stack([np.sqrt(((im - np.array(c)) ** 2).sum(-1)) for c in CORES.values()], -1)
    lab = np.where(dist.min(-1) < 35, dist.argmin(-1), -1)
    lab[550:, 925:] = -1          # legenda da imagem
    lab[:40, :] = -1              # título da imagem
    mascara = ndi.binary_fill_holes(ndi.binary_closing(lab >= 0, iterations=4))
    comp, n = ndi.label(mascara)
    mascara = comp == (np.argmax(ndi.sum(mascara, comp, range(1, n + 1))) + 1)
    # linhas pretas e textos: cada pixel sem cor recebe o distrito mais próximo
    idx = ndi.distance_transform_edt(lab < 0, return_distances=False, return_indices=True)
    cheio = lab[idx[0], idx[1]]
    cheio[~mascara] = -1
    return cheio


def limite_ibge():
    g = json.load(open(ENTRADA / "limite_ibge_campinas.json", encoding="utf-8"))
    P = np.array(g["geometry"]["coordinates"][0])
    lat0 = P[:, 1].mean()
    X = np.radians(P[:, 0]) * R_TERRA * np.cos(np.radians(lat0))
    Y = np.radians(P[:, 1]) * R_TERRA
    return P, lat0, X, Y


def registrar(lab, X, Y):
    """2. Encaixa a imagem segmentada no limite do IBGE. Devolve os rótulos na grade de trabalho."""
    x0, y1 = X.min(), Y.max()
    poly = np.stack([(X - x0) / RES + 20, (y1 - Y) / RES + 20], 1)          # y para baixo
    W, H = int(poly[:, 0].max()) + 20, int(poly[:, 1].max()) + 20
    real = np.zeros((H, W), np.uint8)
    cv2.fillPoly(real, [np.round(poly * 8).astype(np.int32)], 1, shift=3)
    src = (lab >= 0).astype(np.uint8)
    s = ESCALA_IMAGEM / RES
    cy, cx = ndi.center_of_mass(src)
    ry, rx = ndi.center_of_mass(real)
    A = np.array([[s, 0, rx - s * cx], [0, s, ry - s * cy]], np.float32)     # chute inicial: escala + centros
    iou = lambda a, b: (a & b).sum() / (a | b).sum()
    for sig in [12, 6, 3]:                                                   # do borrado ao nítido
        alvo = cv2.GaussianBlur(real.astype(np.float32), (0, 0), sig)
        fonte = cv2.GaussianBlur(src.astype(np.float32), (0, 0), sig * s)
        Ainv = cv2.invertAffineTransform(A).astype(np.float32)
        _, Ainv = cv2.findTransformECC(alvo, fonte, Ainv, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 500, 1e-7), None, 5)
        A = cv2.invertAffineTransform(Ainv)
    w = cv2.warpAffine(src, A, (W, H), flags=cv2.INTER_NEAREST)
    escalas = np.linalg.svd(A[:, :2])[1] * RES
    print(f"Encaixe: IoU com o limite do IBGE = {iou(w > 0, real > 0):.3f} · escala da imagem = "
          f"{escalas.mean():.1f} m/px")
    labw = cv2.warpAffine((lab + 1).astype(np.uint8), A, (W, H), flags=cv2.INTER_NEAREST).astype(int) - 1
    # suaviza o serrilhado da imagem e preenche tudo que fica dentro do limite oficial
    pilha = np.stack([ndi.gaussian_filter((labw == i).astype(float), 4) for i in range(6)])
    lab2 = np.where(pilha.max(0) > 0.3, pilha.argmax(0), -1)
    for i in range(6):
        m = lab2 == i
        c, k = ndi.label(m)
        if k > 1:
            lab2[m & (c != np.argmax(ndi.sum(m, c, range(1, k + 1))) + 1)] = -1
    idx = ndi.distance_transform_edt(lab2 < 0, return_distances=False, return_indices=True)
    lab2 = lab2[idx[0], idx[1]]
    lab2[~real.astype(bool)] = -1
    return lab2, x0, y1


def exportar(lab, P, lat0, x0, y1):
    """3 e 4. Polígonos em latitude/longitude e ponto de rótulo de cada distrito."""
    def px2ll(c):
        Xm = (c[:, 0] - 20) * RES + x0
        Ym = y1 - (c[:, 1] - 20) * RES
        return np.stack([np.degrees(Xm / (R_TERRA * np.cos(np.radians(lat0)))), np.degrees(Ym / R_TERRA)], 1)

    feats = []
    for i, nome in enumerate(NOMES):
        m = (lab == i).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 1.0, True)[:, 0, :].astype(float)
        ll = px2ll(c)
        ll = np.vstack([ll, ll[:1]])
        d = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]          # ponto mais longe das bordas
        py, px = np.unravel_index(np.argmax(d), d.shape)
        rot = px2ll(np.array([[px, py]], float))[0]
        area = m.sum() * RES * RES / 1e6
        feats.append({"type": "Feature",
                      "properties": {"distrito": nome, "area_km2": round(area, 1),
                                     "rotulo_lon": round(float(rot[0]), 5), "rotulo_lat": round(float(rot[1]), 5),
                                     "fonte": FONTE},
                      "geometry": {"type": "Polygon", "coordinates": [ll.round(6).tolist()]}})
        print(f"  {nome:9s} {area:6.1f} km²")
    SAIDA.mkdir(exist_ok=True)
    json.dump({"type": "FeatureCollection", "features": feats},
              open(SAIDA / "distritos_saude_campinas.geojson", "w", encoding="utf-8"), ensure_ascii=False)
    mun = {"type": "FeatureCollection", "features": [{"type": "Feature",
           "properties": {"municipio": "Campinas", "cod_ibge": "3509502",
                          "fonte": "Malha municipal IBGE (via github.com/luizpedone/municipal-brazilian-geodata)"},
           "geometry": {"type": "Polygon", "coordinates": [P.round(6).tolist()]}}]}
    json.dump(mun, open(SAIDA / "limite_municipio_campinas.geojson", "w", encoding="utf-8"), ensure_ascii=False)
    print("Gerados: dados/distritos_saude_campinas.geojson e dados/limite_municipio_campinas.geojson")


if __name__ == "__main__":
    lab = segmentar()
    P, lat0, X, Y = limite_ibge()
    lab_w, x0, y1 = registrar(lab, X, Y)
    exportar(lab_w, P, lat0, x0, y1)
