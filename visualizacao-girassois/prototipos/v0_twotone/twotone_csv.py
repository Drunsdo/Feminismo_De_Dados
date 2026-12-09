import argparse, csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from girassois import ler_dados

LINHA_S = 0.5
INTRO, NOITE, MES = 5, 4, 2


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
