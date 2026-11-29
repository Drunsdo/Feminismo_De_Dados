"""Converte as gravações baixadas (audio/fontes/originais/) para o formato usado na
sonificação: WAV, 44,1 kHz, 16 bits, estéreo, com o nome = número do som no Freesound.

Ex.: audio/fontes/originais/816688__pennywind__woman-humming.wav -> audio/fontes/wav/816688.wav

Como rodar (na pasta do projeto):  python src/preparar_sons.py
"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import caminho_ffmpeg

ORIG, DEST = 'audio/fontes/originais', 'audio/fontes/wav'
os.makedirs(DEST, exist_ok=True)
for nome in sorted(os.listdir(ORIG)):
    if nome.startswith('.'):          # arquivos ocultos (ex.: .gitkeep)
        continue
    m = re.match(r'(\d+)__', nome)
    if not m:
        print(f'ignorado (sem número do Freesound no nome): {nome}')
        continue
    out = os.path.join(DEST, f'{m.group(1)}.wav')
    subprocess.run([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-i', os.path.join(ORIG, nome),
                    '-ar', '44100', '-ac', '2', '-sample_fmt', 's16', out], check=True)
    print(f'ok {out}')
