"""Sonificação "jardim": as notificações, ano a ano, sincronizadas com o vídeo dos girassóis.

Inspiração de projeto: "Two Trains", de Brian Foo (Data-Driven DJ, 2015): o volume e o
número de camadas crescem com o dado, a partir de duas planilhas (dados + instrumentos),
e as mesmas regras valem para a música inteira.
Versão anterior (sons sintéticos, descartada por soar "apocalíptica"):
prototipos/v1_sintetico/.

REGRAS (cada uma documentada no relatório, na matriz de decisões):
  Nível do ano   = média mensal de notificações do ano (total / meses com dados).
                   Média, e não total, porque 2026 tem dados só até outubro.
  Volume         = volume percebido proporcional ao nível. Pela lei de Stevens (escala de
                   sones), o volume percebido dobra a cada +10 dB:
                   ganho_dB = 10 * log2(nível / nível_máximo).
  Camadas        = cada camada de config/camadas.csv entra quando o nível do ano passa
                   do seu limiar ("entra_a_partir_de"). As camadas contínuas de cada ano
                   são normalizadas para o mesmo volume médio antes do ganho: assim as
                   camadas mudam a textura, e o ganho controla o volume.
  Altura         = a caixinha de música toca um arpejo na pentatônica de ré menor
                   (ré, fá, sol, lá, dó), que combina com as notas da voz cantarolada.
                   O arpejo começa 1 degrau acima a cada 1/5 da distância entre o menor e
                   o maior nível (até 1 oitava). O desenho do arpejo é sempre o mesmo.
  Notificação    = um toque a cada girassol que nasce no vídeo (a cada 10 notificações),
                   no mesmo instante. A densidade dos toques segue os dados mês a mês.
  Silêncios      = introdução (2,5 s), noites entre os anos (2 s) e os meses de 2026
                   ainda sem dados (nov. e dez.).

Gravações de terceiros (Freesound) ficam em audio/fontes/wav/, convertidas para WAV
44,1 kHz; os originais estão em audio/fontes/originais/. Créditos e licenças: ver
config/camadas.csv e o datasheet.

Como rodar (na pasta do projeto):  python src/sonificacao.py
Saídas: saida/sonificacao.wav e saida/girassois_sonificacao.mp4 (se o vídeo existir)
"""
import argparse, csv, os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import ler_dados, montar, caminho_ffmpeg, MES

SR = 44100
D5 = 587.33                       # ré 5, em Hz (região de caixinha de música)
PENTA_MENOR = [0, 3, 5, 7, 10]    # ré, fá, sol, lá, dó (semitons acima de ré)
ARPEJO = [0, 2, 4, 5, 4, 2]       # graus tocados em cada mês (sempre o mesmo desenho)
RMS_ALVO = 0.20
CROSSFADE = 1.5                   # s, para emendar gravações sem estalos
rng = np.random.default_rng(2017) # semente fixa: o resultado é sempre o mesmo


# ------------------------------------------------------------ leitura de áudio
_cache = {}


def ler_wav(path):
    if path not in _cache:
        w = wave.open(path)
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
        x = x.reshape(-1, w.getnchannels())
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        assert w.getframerate() == SR, f'{path}: converta para {SR} Hz'
        _cache[path] = x
    return _cache[path]


def passa_alta(x, hz):
    """Remove graves abaixo de `hz` (ex.: ronco de vento na gravação de pássaros)."""
    if not hz:
        return x
    sos = butter(4, hz, 'highpass', fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


def em_loop(x):
    """Versão da gravação que emenda o fim no começo sem estalo: os últimos
    CROSSFADE segundos se misturam suavemente com os primeiros."""
    cf = int(CROSSFADE * SR)
    if len(x) <= 2 * cf:
        return x
    y = x[:-cf].copy()
    r = np.linspace(0, 1, cf)[:, None]
    y[:cf] = x[:cf] * r + x[-cf:] * (1 - r)
    return y


def trecho_em_loop(x, inicio, dur):
    """`dur` segundos da gravação (em loop) a partir de `inicio` segundos."""
    y = em_loop(x)
    n = int(dur * SR)
    pos = int(inicio * SR) % len(y)
    reps = int(np.ceil((pos + n) / len(y)))
    return np.tile(y, (reps, 1))[pos:pos + n]


def panorama(x, pan):
    """pan 0 = esquerda, 1 = direita."""
    m = x.mean(axis=1)
    return np.stack([m * np.cos(pan * np.pi / 2), m * np.sin(pan * np.pi / 2)], axis=1) * np.sqrt(2)


# ------------------------------------------------------------ caixinha de música
def nota_caixinha(f, dur=1.2):
    """Nota de caixinha de música por síntese FM: ataque brilhante que vira um som puro."""
    t = np.arange(int(dur * SR)) / SR
    indice = 2.2 * np.exp(-t / 0.12)
    y = np.sin(2 * np.pi * f * t + indice * np.sin(2 * np.pi * 3.5 * f * t))
    y += 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.3)
    return y * np.exp(-t / 0.55)


def caixinha(dur, n_meses, grau_base):
    y = np.zeros(int(dur * SR) + 2 * SR)
    passo = MES / len(ARPEJO)
    for m in range(n_meses):
        for k, g in enumerate(ARPEJO):
            grau = grau_base + g
            semi = 12 * (grau // 5) + PENTA_MENOR[grau % 5]
            nota = nota_caixinha(D5 * 2 ** (semi / 12)) * (0.9 if k else 1.0)
            i = int((m * MES + k * passo) * SR)
            y[i:i + len(nota)] += nota
    y = y[:int(dur * SR)]
    return np.stack([y, y], axis=1)


# ------------------------------------------------------------ montagem
def ler_camadas(path):
    with open(path, encoding='utf-8') as f:
        rs = list(csv.DictReader(f))
    for r in rs:
        r['entra_a_partir_de'] = float(r['entra_a_partir_de'])
        r['volume_db'] = float(r['volume_db'])
        r['passa_alta_hz'] = float(r['passa_alta_hz'] or 0)
        r['copias'] = int(r['copias'] or 1)
    return rs


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)))


def normalizado(x):
    """Leva o som a volume médio (RMS) 1: assim volume_db na planilha é o volume
    da camada em relação às outras, independente de quão alto o arquivo foi gravado."""
    return x / rms(x)


def camada_continua(c, dur, i_ano):
    x = normalizado(passa_alta(ler_wav(c['arquivo']), c['passa_alta_hz']))
    out = np.zeros((int(dur * SR), 2))
    for k in range(c['copias']):
        # cada ano começa num ponto diferente da gravação, para não repetir igual;
        # cópias do coro defasadas no tempo e espalhadas no estéreo
        inicio = i_ano * 12.7 + k * 9.3
        t = trecho_em_loop(x, inicio, dur)
        if c['copias'] > 1:
            t = panorama(t, 0.15 + 0.7 * k / (c['copias'] - 1))
        out += t / np.sqrt(c['copias'])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dados', default='dados/Painel_Violencias_Campinas_filtrado.xlsx')
    ap.add_argument('--camadas', default='config/camadas.csv')
    ap.add_argument('--video', default='saida/girassois_ate_2026.mp4')
    ap.add_argument('--saida', default='saida')
    a = ap.parse_args()

    rows = ler_dados(a.dados)
    anos, info, _, fim = montar(rows)
    camadas = ler_camadas(a.camadas)
    niveis = {y: info[y]['media'] for y in anos}
    lo, hi = min(niveis.values()), max(niveis.values())

    total = np.zeros((int(round(fim * SR)), 2))
    relatorio = []
    for i_ano, y in enumerate(anos):
        n_meses = sum(1 for yy, _, _ in rows if yy == y)
        dur = n_meses * MES
        v = niveis[y]
        grau = round((v - lo) / (hi - lo) * 5)            # 0 a 5 graus = até 1 oitava
        ganho_db = 10 * np.log2(v / hi)                   # Stevens: +10 dB = dobro do volume
        ativas = [c for c in camadas if v >= c['entra_a_partir_de']]
        n = int(dur * SR)
        cont = np.zeros((n, 2))
        eventos = np.zeros((n, 2))
        t0 = info[y]['t0']
        for c in ativas:
            g = 10 ** (c['volume_db'] / 20)
            if c['tipo'] == 'continuo':
                cont += camada_continua(c, dur, i_ano) * g
            elif c['tipo'] == 'caixinha':
                cont += normalizado(caixinha(dur, n_meses, grau)) * g
            elif c['tipo'] == 'evento_girassol':
                som = ler_wav(c['arquivo'])
                som = som / rms(som[np.abs(som).max(axis=1) > 0.01])   # RMS 1 na parte audível
                for tf in info[y]['flores']:
                    i = int((tf - t0) * SR)
                    j = min(n, i + len(som))
                    eventos[i:j] += som[:j - i] * g
        cont *= RMS_ALVO / np.sqrt(np.mean(cont ** 2))    # mesmo volume médio antes do ganho
        mix = (cont + eventos * RMS_ALVO) * 10 ** (ganho_db / 20)
        env = np.ones(n)
        a_, q_ = int(0.3 * SR), int(0.8 * SR)
        env[:a_] = np.linspace(0, 1, a_)
        env[-q_:] = np.linspace(1, 0, q_) ** 2
        mix *= env[:, None]
        i0 = int(round(t0 * SR))
        total[i0:i0 + n] += mix
        relatorio.append((y, round(v, 1), grau, round(ganho_db, 1),
                          len(info[y]['flores']), [c['nome'] for c in ativas]))

    pico = np.abs(total).max()
    if pico > 0.98:
        total *= 0.98 / pico
    os.makedirs(a.saida, exist_ok=True)
    out = os.path.join(a.saida, 'sonificacao.wav')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(total, -1, 1) * 32767).astype('<i2').tobytes())

    print('ano  média/mês  grau  ganho_dB  toques  camadas')
    for r in relatorio:
        print(f'{r[0]}  {r[1]:>8}  {r[2]:>4}  {r[3]:>8}  {r[4]:>6}  {", ".join(r[5])}')
    print(f'ok {out} ({len(total) / SR:.1f} s, pico antes do ajuste {pico:.2f})')

    if os.path.exists(a.video):
        mp4 = os.path.join(a.saida, 'girassois_sonificacao.mp4')
        subprocess.run([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-i', a.video, '-i', out,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', mp4], check=True)
        print(f'ok {mp4}')


if __name__ == '__main__':
    main()
