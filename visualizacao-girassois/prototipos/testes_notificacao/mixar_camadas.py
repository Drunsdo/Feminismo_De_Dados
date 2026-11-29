"""Protótipo da decisão 8: mistura uma camada de "notificações" ao áudio da TwoTone.

Cada som de notificação toca no instante exato em que uma unidade se completa,
usando os mesmos tempos do vídeo (função montar de girassois.py):
  --escala 10 -> 1 som a cada 10 notificações = 1 som por girassol (480 sons)
  --escala 50 -> 1 som a cada 50 notificações (mesma escala do bordado)

O som de notificação é um arquivo de áudio qualquer (--ping). Para testes internos
foi usado um som de referência enviado pelo grupo; para a versão pública, deve ser
trocado por um som original ou licenciado.

Como rodar (na pasta do projeto):
  python src/mixar_camadas.py --base audio/twotone_2notas_G.wav \
      --ping audio/referencia/notificacao_teste.wav --escala 10 --ganho-db -15
  Só a camada de notificação, sem a TwoTone: acrescente --sem-base
Saídas: saida/mix_escala{N}.wav (ou so_notificacao_escala{N}.wav) e, se existir o vídeo, saida/girassois_mix_escala{N}.mp4
"""
import argparse, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import ler_dados, montar, caminho_ffmpeg


def ler_wav(path):
    w = wave.open(path)
    assert w.getsampwidth() == 2, 'use WAV 16 bits'
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    return x.reshape(-1, w.getnchannels()), w.getframerate()


def salvar_wav(path, x, sr):
    y = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype('<i2').tobytes())


def preparar_ping(ping, sr, limiar=0.01):
    """Corta o silêncio inicial do som, para ele começar exatamente no instante do evento."""
    env = np.abs(ping).max(axis=1)
    ini = int(np.argmax(env > limiar))
    return ping[ini:]


def tempos_eventos(dados, escala):
    """Instantes em que se completa cada grupo de `escala` notificações, ano a ano
    (mesma lógica dos girassóis: a contagem recomeça a cada ano)."""
    anos, info, _, _ = montar(ler_dados(dados))
    t = []
    for a in anos:
        t += info[a]['tempos'][escala - 1::escala]
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='audio/twotone_2notas_G.wav')
    ap.add_argument('--ping', default='audio/referencia/notificacao_teste.wav')
    ap.add_argument('--escala', type=int, default=10)
    ap.add_argument('--ganho-db', type=float, default=-15.0,
                    help='volume da camada de notificação em relação ao arquivo original')
    ap.add_argument('--dados', default='dados/Painel_Violencias_Campinas_filtrado.xlsx')
    ap.add_argument('--video', default='saida/girassois_ate_2026.mp4')
    ap.add_argument('--saida', default='saida')
    ap.add_argument('--sem-base', action='store_true',
                    help='só a camada de notificação, sem o áudio da TwoTone (silêncio no lugar)')
    a = ap.parse_args()

    base, sr = ler_wav(a.base)
    if a.sem_base:
        base = np.zeros_like(base)   # mantém a mesma duração (142,5 s) para casar com o vídeo
    ping, sr2 = ler_wav(a.ping)
    assert sr == sr2, 'os dois WAV precisam ter a mesma taxa de amostragem'
    if ping.shape[1] != base.shape[1]:
        ping = np.repeat(ping.mean(axis=1, keepdims=True), base.shape[1], axis=1)
    ping = preparar_ping(ping, sr) * 10 ** (a.ganho_db / 20)

    camada = np.zeros_like(base)
    ts = tempos_eventos(a.dados, a.escala)
    for t in ts:
        i = int(round(t * sr))
        j = min(len(camada), i + len(ping))
        camada[i:j] += ping[:j - i]

    mix = base + camada
    pico = np.abs(mix).max()
    if pico > 0.98:            # limitador suave: só atua se a soma passar do máximo
        mix = np.tanh(mix / pico * 1.5) / np.tanh(1.5) * 0.98
    os.makedirs(a.saida, exist_ok=True)
    sufixo = f'so_notificacao_escala{a.escala}' if a.sem_base else f'mix_escala{a.escala}'
    out = os.path.join(a.saida, f'{sufixo}.wav')
    salvar_wav(out, mix, sr)
    print(f'ok {out}: {len(ts)} sons de notificação, pico antes do limitador {pico:.2f}')

    if os.path.exists(a.video):
        mp4 = os.path.join(a.saida, f'girassois_{sufixo}.mp4')
        subprocess.run([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-i', a.video, '-i', out,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', mp4], check=True)
        print(f'ok {mp4}')


if __name__ == '__main__':
    main()
