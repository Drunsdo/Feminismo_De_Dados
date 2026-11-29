"""Sonificação "jardim": as notificações, ano a ano, sincronizadas com o vídeo dos girassóis.

Inspiração de projeto: "Two Trains", de Brian Foo (Data-Driven DJ, 2015): o volume e o
número de camadas crescem com o dado, a partir de duas planilhas (dados + instrumentos),
e as mesmas regras valem para a música inteira.
Versões anteriores, guardadas como registro do processo: prototipos/v1_sintetico/ (sons
sintéticos, descartada por soar "apocalíptica") e prototipos/v2_jardim_com_voz/ (com voz
cantarolada, descartada pelo grupo; a altura ainda representava os dados).

REGRAS (cada uma documentada no relatório, na matriz de decisões):
  Princípio      = o som deve "falar por si": quantidade de toques, volume e número de
                   camadas crescem com os dados, sem precisar de legenda. A altura NÃO
                   representa dados (ouvintes divergem sobre "agudo = mais").
  Nível do ano   = média mensal de notificações do ano (total / meses com dados).
                   Média, e não total, porque 2026 tem dados só até outubro.
  Volume         = volume percebido proporcional ao nível. Pela lei de Stevens (escala de
                   sones), o volume percebido dobra a cada +10 dB:
                   ganho_dB = 10 * log2(nível / nível_máximo).
  Camadas        = cada camada de config/camadas.csv aparece aos poucos: seu peso vai de 0
                   (nível <= "entra_de") a 1 (nível >= "cheio_em"), em linha reta.
                   Pássaros: sempre. Caixinha: de 15 a 30/mês. Sinos: de 40 a 60/mês.
                   A entrada gradual evita que uma diferença pequena nos dados vire um
                   salto no som (versão anterior, com limiares liga/desliga:
                   prototipos/v3_limiares/). As camadas contínuas de cada ano são
                   normalizadas para o mesmo volume médio antes do ganho.
  Notificação    = um toque a cada 20 notificações ("escala" na planilha), no instante
                   em que a 20ª notificação do grupo acontece no vídeo (a cada 2
                   girassóis). O dado está na QUANTIDADE de toques. O volume dos toques
                   varia só 1/3 da variação do jardim ("curva_volume" = 0,333), para que
                   nenhum toque fique inaudível nos anos com menos notificações.
  Caixinha       = arpejo sempre igual na pentatônica de ré menor (ré, fá, sol, lá, dó),
                   um ciclo por mês: marca a passagem dos meses, não carrega dado.
  Silêncios      = introdução, noites entre os anos e os meses de 2026 ainda sem dados
                   (nov. e dez.). Os tempos vêm de girassois.py (INTRO, NOITE, MES).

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


def caixinha(dur, n_meses, grau_base=0):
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


def limitador_suave(x, limiar=0.7, teto=0.98):
    """Acima de `limiar`, a amplitude é comprimida suavemente até no máximo `teto`."""
    a = np.abs(x)
    acima = a > limiar
    y = x.copy()
    k = teto - limiar
    y[acima] = np.sign(x[acima]) * (limiar + k * np.tanh((a[acima] - limiar) / k))
    return y


# ------------------------------------------------------------ montagem
def ler_camadas(path):
    with open(path, encoding='utf-8') as f:
        rs = list(csv.DictReader(f))
    for r in rs:
        r['entra_de'] = float(r['entra_de'])
        r['cheio_em'] = float(r['cheio_em'])
        r['volume_db'] = float(r['volume_db'])
        r['curva_volume'] = float(r['curva_volume'] or 1)
        r['passa_alta_hz'] = float(r['passa_alta_hz'] or 0)
        r['copias'] = int(r['copias'] or 1)
        r['escala'] = int(r.get('escala') or 0)
    return rs


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)))


def normalizado(x):
    """Leva o som a volume médio (RMS) 1: assim volume_db na planilha é o volume
    da camada em relação às outras, independente de quão alto o arquivo foi gravado."""
    return x / rms(x)


def peso(c, v):
    """Peso da camada (0 a 1) para o nível v: entrada gradual entre entra_de e cheio_em."""
    if c['cheio_em'] <= c['entra_de']:
        return 1.0 if v >= c['entra_de'] else 0.0
    return float(np.clip((v - c['entra_de']) / (c['cheio_em'] - c['entra_de']), 0, 1))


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
        ganho_db = 10 * np.log2(v / hi)                   # Stevens: +10 dB = dobro do volume
        ativas = [c for c in camadas if peso(c, v) > 0]
        n = int(dur * SR)
        cont = np.zeros((n, 2))
        eventos = np.zeros((n, 2))
        t0 = info[y]['t0']
        for c in ativas:
            g = 10 ** (c['volume_db'] / 20) * peso(c, v)
            if c['tipo'] == 'continuo':
                cont += camada_continua(c, dur, i_ano) * g
            elif c['tipo'] == 'caixinha':
                cont += normalizado(caixinha(dur, n_meses, 0)) * g
            elif c['tipo'] == 'evento':
                som = ler_wav(c['arquivo'])
                som = som / rms(som[np.abs(som).max(axis=1) > 0.01])   # RMS 1 na parte audível
                # instante em que se completa cada grupo de `escala` notificações no ano
                toques = info[y]['tempos'][c['escala'] - 1::c['escala']]
                g *= 10 ** (ganho_db * (c['curva_volume'] - 1) / 20)  # curva própria de volume
                for tf in toques:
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
        n_toques = sum(len(info[y]['tempos'][c['escala'] - 1::c['escala']])
                       for c in ativas if c['tipo'] == 'evento')
        relatorio.append((y, round(v, 1), round(ganho_db, 1), n_toques,
                          [f"{c['nome']} {peso(c, v):.2f}" for c in ativas]))

    # Masterização: leva o áudio a um volume confortável e passa um limitador suave,
    # que só comprime os picos curtos (toques sobrepostos), sem alterar a proporção
    # de volume entre os anos (a parte contínua fica abaixo do limiar).
    pico = np.abs(total).max()
    total *= 0.6 / np.percentile(np.abs(total), 99.5)
    total = limitador_suave(total, limiar=0.7, teto=0.98)
    os.makedirs(a.saida, exist_ok=True)
    out = os.path.join(a.saida, 'sonificacao.wav')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(total, -1, 1) * 32767).astype('<i2').tobytes())

    print('ano  média/mês  ganho_dB  toques  camadas (peso)')
    for r in relatorio:
        print(f'{r[0]}  {r[1]:>8}  {r[2]:>8}  {r[3]:>6}  {", ".join(r[4])}')
    print(f'ok {out} ({len(total) / SR:.1f} s, pico antes do ajuste {pico:.2f})')

    if os.path.exists(a.video):
        mp4 = os.path.join(a.saida, 'girassois_sonificacao.mp4')
        subprocess.run([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-i', a.video, '-i', out,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', mp4], check=True)
        print(f'ok {mp4}')


if __name__ == '__main__':
    main()
