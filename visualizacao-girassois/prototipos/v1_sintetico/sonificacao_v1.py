"""Sonificação das notificações, ano a ano, sincronizada com o vídeo dos girassóis.

Inspiração de projeto: "Two Trains", de Brian Foo (Data-Driven DJ, 2015), em que o
volume e o número de instrumentos crescem com o dado, a partir de duas planilhas
(dados + instrumentos), e as mesmas regras valem para a música inteira.

REGRAS (cada uma documentada no relatório, na matriz de decisões):
  Nível do ano  = média mensal de notificações do ano (total / meses com dados).
                  Usa-se a média, e não o total, porque 2026 tem dados só até outubro.
  Volume        = volume percebido proporcional ao nível. Pela lei de Stevens (escala
                  de sones), o volume percebido dobra a cada +10 dB, então
                  ganho_dB = 10 * log2(nível / nível_máximo).
  Altura        = o acorde de dó menor sobe 1 semitom a cada 1/12 da distância entre o
                  menor e o maior nível (até 1 oitava). Altura e volume sobem juntos
                  (mapeamento redundante; Peres & Lane).
  Camadas       = cada camada da planilha config/camadas.csv entra quando o nível do
                  ano passa do seu limiar ("entra_a_partir_de").
                  Antes do ganho, cada ano é normalizado para o mesmo volume médio:
                  assim as camadas mudam a textura e o ganho controla o volume.
  Batida mensal = um toque suave a cada mês, sempre igual (não carrega dado);
                  marca a passagem dos meses, como o sol no vídeo.
  Silêncios     = introdução (2,5 s), noites entre os anos (2 s) e os meses de 2026
                  ainda sem dados (nov. e dez.).

Os sons das camadas são, por enquanto, sintetizados (provisórios). Para usar uma
gravação, preencha a coluna "arquivo" da planilha com o caminho de um WAV.

Como rodar (na pasta do projeto):
  python src/sonificacao.py
Saídas: saida/sonificacao.wav e saida/girassois_sonificacao.mp4 (se o vídeo existir)
"""
import argparse, csv, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import ler_dados, montar, caminho_ffmpeg, INTRO, NOITE, MES

SR = 44100
C3 = 130.81                      # dó 3, em Hz
ACORDE = [0, 3, 7]               # dó menor: dó, mi bemol, sol (em semitons)
RMS_ALVO = 0.20                  # volume médio do ano mais alto, antes do ganho
rng = np.random.default_rng(2017)  # semente fixa: o resultado é sempre o mesmo


# ------------------------------------------------------------ sons provisórios
def semitom(f, s):
    return f * 2 ** (s / 12)


def oscilador_serrote(f, t, n_harm=14, vib=0.0):
    """Onda 'de corda' feita por soma de harmônicos (1/n), com vibrato leve."""
    fase_mod = vib * np.sin(2 * np.pi * 5.0 * t)
    y = np.zeros_like(t)
    for n in range(1, n_harm + 1):
        if f * n > 8000:
            break
        y += np.sin(2 * np.pi * f * n * t * (1 + fase_mod)) / n ** 1.3
    return y


def voz(f, t, vogal=((800, 80), (1150, 90), (2900, 120))):
    """Voz cantarolada aproximada: harmônicos de f filtrados pelas formantes da vogal 'a'."""
    vib = 0.006 * np.sin(2 * np.pi * 5.3 * t + rng.uniform(0, 6))
    y = np.zeros_like(t)
    for n in range(1, 40):
        fn = f * n
        if fn > 5000:
            break
        a = sum(np.exp(-((fn - F) / (B * 3)) ** 2) * (1 / (k + 1)) for k, (F, B) in enumerate(vogal))
        a += 0.15 / n
        y += a * np.sin(2 * np.pi * fn * t * (1 + vib))
    return y


def som_sintetizado(nome, dur, s):
    """Gera `dur` segundos do som `nome`, transposto `s` semitons. Retorna estéreo."""
    t = np.arange(int(dur * SR)) / SR
    L = np.zeros_like(t); R = np.zeros_like(t)

    def soma(y, pan):
        nonlocal L, R
        L += y * np.cos(pan * np.pi / 2); R += y * np.sin(pan * np.pi / 2)

    if nome == 'cordas_graves':
        for i, iv in enumerate([0, 7]):
            for d in (-0.003, 0.003):
                f = semitom(C3 / 2, s + iv) * (1 + d)
                soma(oscilador_serrote(f, t, 10, 0.002), 0.4 + 0.2 * i)
    elif nome in ('vozes_poucas', 'vozes_mais'):
        notas = [0, 7] if nome == 'vozes_poucas' else [0, 3, 7, 12, 15]
        for i, iv in enumerate(notas):
            f = semitom(C3 * 2, s + iv) * (1 + rng.uniform(-0.004, 0.004))
            soma(voz(f, t), 0.2 + 0.6 * i / max(1, len(notas) - 1))
    elif nome == 'cordas_agudas':
        for i, iv in enumerate(ACORDE):
            f = semitom(C3 * 4, s + iv)
            trem = 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t + i)
            soma(oscilador_serrote(f, t, 6, 0.004) * trem, 0.25 + 0.25 * i)
    elif nome == 'vibracao':
        # zumbido grave e áspero, em duas rajadas curtas a cada mês ("bzz-bzz")
        zumbido = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
        fase = (t % MES)
        jan = ((fase < 0.22) | ((fase > 0.32) & (fase < 0.54))).astype(float)
        jan = np.convolve(jan, np.ones(220) / 220, mode='same')   # bordas suaves
        soma(zumbido * jan * 0.5, 0.5)
    else:
        raise ValueError(f'som desconhecido: {nome}')
    return np.stack([L, R], axis=1)


def som_de_arquivo(path, dur, s):
    """Usa uma gravação: transpõe `s` semitons (reamostragem) e repete até `dur` segundos."""
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    x = x.reshape(-1, w.getnchannels())
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    r = 2 ** (s / 12) * w.getframerate() / SR
    idx = np.arange(0, len(x) - 1, r)
    x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
    n = int(dur * SR)
    reps = int(np.ceil(n / len(x)))
    return np.tile(x, (reps, 1))[:n]


def batida(dur, n_meses):
    """Toque suave e sempre igual no início de cada mês (marca o tempo, não carrega dado)."""
    y = np.zeros(int(dur * SR))
    tt = np.arange(int(0.25 * SR)) / SR
    toque = (np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / 0.06)
             + 0.3 * rng.standard_normal(len(tt)) * np.exp(-tt / 0.01))
    for m in range(n_meses):
        i = int(m * MES * SR)
        j = min(len(y), i + len(toque))
        y[i:j] += toque[:j - i]
    return np.stack([y, y], axis=1)


def envelope(n, ataque=0.15, queda=0.6):
    e = np.ones(n)
    a, q = int(ataque * SR), int(queda * SR)
    e[:a] = np.linspace(0, 1, a)
    e[-q:] = np.linspace(1, 0, q) ** 2
    return e


# ------------------------------------------------------------ montagem
def ler_camadas(path):
    with open(path, encoding='utf-8') as f:
        return [dict(r, entra_a_partir_de=float(r['entra_a_partir_de']),
                     volume_db=float(r['volume_db'])) for r in csv.DictReader(f)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dados', default='dados/Painel_Violencias_Campinas_filtrado.xlsx')
    ap.add_argument('--camadas', default='config/camadas.csv')
    ap.add_argument('--video', default='saida/girassois_ate_2026.mp4')
    ap.add_argument('--batida-db', type=float, default=-26.0, help='volume fixo da batida mensal')
    ap.add_argument('--saida', default='saida')
    a = ap.parse_args()

    rows = ler_dados(a.dados)
    anos, info, _, fim = montar(rows)
    camadas = ler_camadas(a.camadas)
    niveis = {y: info[y]['media'] for y in anos}
    lo, hi = min(niveis.values()), max(niveis.values())

    total = np.zeros((int(round(fim * SR)), 2))
    relatorio = []
    for y in anos:
        n_meses = sum(1 for yy, _, _ in rows if yy == y)
        dur = n_meses * MES
        v = niveis[y]
        s = round((v - lo) / (hi - lo) * 12)              # semitons acima de dó
        ganho_db = 10 * np.log2(v / hi)                   # Stevens: +10 dB = dobro do volume
        ativas = [c for c in camadas if v >= c['entra_a_partir_de']]
        mix = np.zeros((int(dur * SR), 2))
        for c in ativas:
            som = (som_de_arquivo(c['arquivo'], dur, s) if c['arquivo']
                   else som_sintetizado(c['som'], dur, s))
            mix += som[:len(mix)] * 10 ** (c['volume_db'] / 20)
        mix *= RMS_ALVO / np.sqrt(np.mean(mix ** 2))      # mesmo volume médio antes do ganho
        mix *= 10 ** (ganho_db / 20)
        mix *= envelope(len(mix))[:, None]
        mix += batida(dur, n_meses) * 10 ** (a.batida_db / 20)
        i0 = int(round(info[y]['t0'] * SR))
        total[i0:i0 + len(mix)] += mix
        relatorio.append((y, round(v, 1), s, round(ganho_db, 1), [c['som'] for c in ativas]))

    pico = np.abs(total).max()
    if pico > 0.98:
        total *= 0.98 / pico
    os.makedirs(a.saida, exist_ok=True)
    out = os.path.join(a.saida, 'sonificacao.wav')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(total, -1, 1) * 32767).astype('<i2').tobytes())

    print('ano  média/mês  semitons  ganho_dB  camadas')
    for r in relatorio:
        print(f'{r[0]}  {r[1]:>8}  {r[2]:>8}  {r[3]:>8}  {", ".join(r[4])}')
    print(f'ok {out} ({len(total) / SR:.1f} s, pico {pico:.2f})')

    if os.path.exists(a.video):
        mp4 = os.path.join(a.saida, 'girassois_sonificacao.mp4')
        subprocess.run([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-i', a.video, '-i', out,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', mp4], check=True)
        print(f'ok {mp4}')


if __name__ == '__main__':
    main()
