"""Gera a planilha de entrada da TwoTone, alinhada ao tempo do vídeo dos girassóis.

A TwoTone toca uma linha por batida, em ritmo fixo (documentação oficial:
"TwoTone plays one row of data per beat", github.com/sonifydata/twotone).
Para casar com o vídeo, cada linha vale 0,5 s (120 BPM):
  introdução 2,5 s = 5 linhas · cada mês 1 s = 2 linhas · cada noite 2 s = 4 linhas
  total: 5 + 10 anos x (24 + 4) = 285 linhas = 142,5 s, a mesma duração do vídeo.

Coluna 'ativo': 1 = mês (toca), 0 = introdução ou noite (fica em silêncio usando
o filtro da TwoTone). Nas linhas silenciosas, 'notificacoes' repete um valor real
(o do mês vizinho) para não alterar o mínimo e o máximo que a TwoTone usa para
distribuir as notas.

Opção --notas-por-mes:
  2 (padrão): o mês toca nas duas linhas (a mesma nota repetida).
  1: só a primeira linha do mês fica ativa; a segunda fica em silêncio (o som
     ressoa). Assim cada nota corresponde a exatamente um mês (um dado = uma nota).

Como rodar:  python src/twotone_csv.py                  -> saida/twotone_2notas.csv
             python src/twotone_csv.py --notas-por-mes 1 -> saida/twotone_1nota.csv
"""
import argparse, csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import ler_dados  # mesma leitura do vídeo: som e imagem usam os mesmos dados

LINHA_S = 0.5
INTRO, NOITE, MES = 5, 4, 2  # em linhas


def main(dados='dados/Painel_Violencias_Campinas_filtrado.xlsx', saida='saida', notas_por_mes=2):
    rows = ler_dados(dados)
    linhas = []
    primeiro = rows[0][2]
    for _ in range(INTRO):
        linhas.append(dict(ano='', mes='', notificacoes=primeiro, ativo=0))
    anos = sorted({a for a, _, _ in rows})
    for a in anos:
        meses = [(m, n) for aa, m, n in rows if aa == a]
        for m, n in meses:
            for k in range(MES):
                ativo = 1 if k < notas_por_mes else 0
                linhas.append(dict(ano=a, mes=m, notificacoes=n, ativo=ativo))
        # 2026 vai só até outubro: os meses que faltam ficam em silêncio,
        # para o áudio continuar alinhado com o vídeo
        for _ in range((12 - len(meses)) * MES):
            linhas.append(dict(ano=a, mes='', notificacoes=meses[-1][1], ativo=0))
        for _ in range(NOITE):
            linhas.append(dict(ano=a, mes='', notificacoes=meses[-1][1], ativo=0))
    os.makedirs(saida, exist_ok=True)
    nome = 'twotone_1nota.csv' if notas_por_mes == 1 else 'twotone_2notas.csv'
    out = os.path.join(saida, nome)
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['tempo_s', 'ano', 'mes', 'notificacoes', 'ativo'])
        w.writeheader()
        for i, l in enumerate(linhas):
            w.writerow(dict(tempo_s=f'{i * LINHA_S:.1f}', **l))
    print(f'ok {out}: {len(linhas)} linhas = {len(linhas) * LINHA_S:.1f} s')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--notas-por-mes', type=int, choices=[1, 2], default=2)
    main(notas_por_mes=ap.parse_args().notas_por_mes)
