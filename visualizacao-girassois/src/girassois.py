import argparse, bisect, csv, math, os, subprocess
import numpy as np
import openpyxl
from PIL import Image, ImageDraw, ImageFont

W, H, K, FPS = 1920, 1080, 2, 24
INTRO, NOITE, MES = 2.5, 1.25, 0.75
FINAL = 6.0
HORIZ = 330
SUN_CX, SUN_RX, SUN_RY = 960, 780, 215
X0, DX = 150, 19.4
ROW_Y0, ROW_Y1 = 385, 1045
BLOOM = 0.55
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']

TERRA_HOR, TERRA_FRENTE, SULCO = (150, 112, 78), (112, 80, 52), (86, 60, 38)
CAULE, FOLHA = (58, 104, 38), (70, 122, 44)
PETALA, PETALA_FUNDO, MIOLO = (250, 200, 46), (214, 148, 22), (88, 54, 28)
CARTAO, TXT, TXT2, LINHA = (251, 246, 232, 252), (58, 40, 22), (118, 94, 64), (226, 212, 186)

_FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fontes')
CANDIDATAS = {
    'titulo': [os.path.join(_FONTES, 'InterDisplay-SemiBold.otf'),
               '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf',
               'C:/Windows/Fonts/seguisb.ttf', 'C:/Windows/Fonts/arialbd.ttf',
               '/System/Library/Fonts/Supplemental/Arial Bold.ttf'],
    'medio': [os.path.join(_FONTES, 'Inter-Medium.otf'),
              '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
              'C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf',
              '/System/Library/Fonts/Supplemental/Arial.ttf'],
    'normal': [os.path.join(_FONTES, 'Inter-Regular.otf'),
               '/usr/share/fonts/opentype/inter/Inter-Regular.otf',
               'C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf',
               '/System/Library/Fonts/Supplemental/Arial.ttf'],
}


def fonte(tipo, tam):
    for caminho in CANDIDATAS[tipo]:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default(size=tam)


FC_LEG = fonte('medio', 17 * K)
F_ROW, F_CONT = fonte('medio', 18), fonte('titulo', 20)
F_MES_SOL, F_TOTAL = fonte('medio', 24), fonte('medio', 22)
F_CARD1, F_CARD2 = fonte('titulo', 96), fonte('normal', 34)
F_NOTA, F_FIM1 = fonte('normal', 24), fonte('titulo', 64)


def fmt(n):
    return f'{n:,}'.replace(',', '.')


def ler_dados(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb['Mensal']
    rows = []
    for r in ws.iter_rows(min_row=5, values_only=True):
        if isinstance(r[0], (int, float)) and r[3] is not None:
            rows.append((int(r[0]), int(r[1]), int(r[3])))
    return rows


def montar(rows):
    anos = sorted({a for a, _, _ in rows})
    tot = {a: sum(n for y, _, n in rows if y == a) for a in anos}
    media = {a: tot[a] / sum(1 for y, _, _ in rows if y == a) for a in anos}
    lo, hi = min(media.values()), max(media.values())
    info, eventos, antes = {}, [], 0
    for i, a in enumerate(anos):
        t0 = INTRO + i * (12 * MES + NOITE)
        c, flores, tempos, broto = 0, [], [], []
        for m, n in sorted((m, n) for y, m, n in rows if y == a):
            ini = t0 + (m - 1) * MES
            for k in range(n):
                tk = ini + (k + 0.5) / n * MES
                c += 1
                tempos.append(tk)
                broto.append((c % 10) / 10)
                if c % 10 == 0:
                    flores.append(tk)
                    eventos.append({'tempo_s': round(tk, 3), 'ano': a, 'mes': m,
                                    'fileira': i + 1, 'posicao': len(flores),
                                    'notificacoes_no_mes': n})
        n_meses = sum(1 for y, _, _ in rows if y == a)
        info[a] = {'i': i, 't0': t0, 'total': tot[a], 'antes': antes,
                   'meses': n_meses, 'parcial': n_meses < 12,
                   'flores': flores, 'tempos': tempos, 'broto': broto,
                   'media': media[a],
                   'I': (media[a] - lo) / (hi - lo) if hi > lo else 1.0}
        antes += tot[a]
    fim = INTRO + len(anos) * (12 * MES + NOITE) + FINAL
    return anos, info, eventos, fim


def lerp(a, b, t):
    return tuple(a[j] + (b[j] - a[j]) * t for j in range(3))


def estado(t, anos, info):
    for a in anos:
        d = info[a]
        if d['t0'] <= t < d['t0'] + 12 * MES + NOITE:
            u = (t - d['t0']) / MES
            if u < 12:
                return a, u, math.sin(math.pi * u / 12) ** 0.6
            return a, None, 0.0
    return None, None, 0.0


def ceu(L, I):
    noite_t, noite_h = (10, 16, 38), (26, 36, 70)
    dia_t = lerp((78, 120, 168), (58, 138, 214), I)
    dia_h = lerp((176, 192, 204), (206, 228, 242), I)
    top, hor = lerp(noite_t, dia_t, L), lerp(noite_h, dia_h, L)
    hor = lerp(hor, (238, 152, 92), max(0.0, min(1.0, 4 * L * (1 - L))) * 0.55)
    g = np.linspace(0, 1, HORIZ)[:, None] ** 1.3
    img = np.zeros((H, W, 3))
    img[:HORIZ] = (np.array(top)[None, :] * (1 - g) + np.array(hor)[None, :] * g)[:, None, :]
    g2 = np.linspace(0, 1, H - HORIZ)[:, None]
    img[HORIZ:] = (np.array(TERRA_HOR)[None, :] * (1 - g2) + np.array(TERRA_FRENTE)[None, :] * g2)[:, None, :]
    return img


def row_y(i):
    return ROW_Y0 + (ROW_Y1 - ROW_Y0) * i / 9


def row_s(i):
    return 0.9 + 0.1 * i / 9


def girassol(d, x, y, s, p, tilt, k=K):
    p = max(0.0, min(1.0, p))
    Z = k * s
    x, y = x * k, y * k
    hs = 52 * Z * min(1, p / 0.55)
    hx = x + tilt * k * min(1, p)
    d.line([(x, y), (hx, y - hs)], fill=CAULE, width=max(1, int(2.3 * Z)))
    if p > 0.3:
        q = min(1, (p - 0.3) / 0.4)
        ly, lw = y - hs * 0.45, 8.5 * Z * q
        d.polygon([(x, ly), (x - lw, ly - lw * 0.55), (x - lw * 0.35, ly + lw * 0.15)], fill=FOLHA)
        d.polygon([(x, ly - 4 * Z), (x + lw, ly - 4 * Z - lw * 0.5), (x + lw * 0.35, ly - 4 * Z + lw * 0.2)], fill=FOLHA)
    if p > 0.45:
        q = 1 - (1 - (p - 0.45) / 0.55) ** 3
        R, cx, cy = 11.2 * Z * q, hx, y - hs
        for col, off, rr in [(PETALA_FUNDO, 0.13, 1.0), (PETALA, 0.0, 0.92)]:
            for j in range(12):
                a = 2 * math.pi * j / 12 + off
                tip = (cx + R * rr * math.cos(a), cy + R * rr * math.sin(a))
                l1 = (cx + R * 0.42 * math.cos(a - 0.27), cy + R * 0.42 * math.sin(a - 0.27))
                l2 = (cx + R * 0.42 * math.cos(a + 0.27), cy + R * 0.42 * math.sin(a + 0.27))
                d.polygon([(cx, cy), l1, tip, l2], fill=col)
        rc = 4.9 * Z * q
        d.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=MIOLO)


def broto(d, x, y, s, f, k=K):
    if f <= 0:
        return
    Z, f = k * s, max(0.3, f)
    x, y = x * k, y * k
    hs = 40 * Z * f
    d.line([(x, y), (x, y - hs)], fill=(80, 140, 50), width=max(1, int(2 * Z)))
    lw = 8 * Z * f
    d.polygon([(x, y - hs * 0.4), (x - lw, y - hs * 0.4 - lw * 0.6), (x - lw * 0.3, y - hs * 0.4 + lw * 0.2)], fill=(92, 156, 58))
    d.polygon([(x, y - hs * 0.55), (x + lw, y - hs * 0.55 - lw * 0.6), (x + lw * 0.3, y - hs * 0.55 + lw * 0.2)], fill=(92, 156, 58))
    rb = 4 * Z * f
    d.ellipse([x - rb, y - hs - rb * 1.4, x + rb, y - hs + rb * 0.6], fill=(104, 150, 54))


LW, LH = 440, 46
LX, LY = W - 32 - LW, 28


def legenda():
    img = Image.new('RGBA', (LW * K, LH * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, LW * K - 1, LH * K - 1], radius=LH * K // 2, fill=(251, 246, 232, 238))
    girassol(d, 30, 41, 0.5, 1.0, 0)
    d.text((48 * K, 23 * K), '= 10 notificações', font=FC_LEG, fill=TXT2, anchor='lm')
    broto(d, 246, 39, 0.7, 0.6)
    d.text((262 * K, 23 * K), '= menos de 10', font=FC_LEG, fill=TXT2, anchor='lm')
    return img.resize((LW, LH), Image.LANCZOS)


LEGENDA = None


def texto_sombra(d, xy, txt, font, cor, alpha=255, anchor='la'):
    d.text((xy[0] + 1, xy[1] + 2), txt, font=font, fill=(20, 24, 40, int(alpha * 0.45)), anchor=anchor)
    d.text(xy, txt, font=font, fill=cor + (alpha,), anchor=anchor)


def quadro(t, anos, info, fim):
    a_cur, u, L = estado(t, anos, info)
    I = info[a_cur]['I'] if a_cur else 0.0
    img = ceu(L, I)
    frame = Image.fromarray(img.clip(0, 255).astype(np.uint8))

    sunx, sol = None, None
    if u is not None:
        ang = math.pi * u / 12
        sunx = SUN_CX - SUN_RX * math.cos(ang)
        suny = HORIZ + 24 - SUN_RY * math.sin(ang)
        r = 26 + 20 * I
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for rr, al in [(4.2, 18), (3.0, 30), (2.1, 48), (1.5, 70)]:
            A = int(al * (0.45 + 0.9 * I) * (0.35 + 0.65 * L))
            gd.ellipse([sunx - r * rr, suny - r * rr, sunx + r * rr, suny + r * rr], fill=(255, 214, 120, A))
        gd.ellipse([sunx - r, suny - r, sunx + r, suny + r], fill=(255, 226, 140, 255))
        frame = Image.alpha_composite(frame.convert('RGBA'), glow).convert('RGB')
        arr = np.array(frame)
        arr[HORIZ:] = img[HORIZ:].clip(0, 255).astype(np.uint8)
        frame = Image.fromarray(arr)
        sol = (sunx, suny, r)

    big = frame.resize((W * K, H * K), Image.BILINEAR)
    d = ImageDraw.Draw(big)
    for a in anos:
        di = info[a]
        y, s = row_y(di['i']), row_s(di['i'])
        d.line([((X0 - 14) * K, (y + 3) * K), ((W - 40) * K, (y + 3) * K)], fill=SULCO, width=int(5 * K))
        if t < di['t0']:
            continue
        n = 0
        for j, bt in enumerate(di['flores']):
            if bt > t:
                break
            fx = X0 + j * DX
            tilt = 3.0 * s * max(-1, min(1, (sunx - fx) / 700)) * L if sunx is not None else 0.0
            girassol(d, fx, y, s, (t - bt) / BLOOM, tilt)
            n += 1
        k = bisect.bisect_right(di['tempos'], t)
        broto(d, X0 + n * DX, y, s, di['broto'][k - 1] if k else 0.0)
        di['_cont'] = (k, X0 + n * DX + 16, y)
    frame = big.resize((W, H), Image.LANCZOS)

    arr = np.array(frame).astype(float)
    arr[HORIZ:] *= 0.38 + 0.62 * L
    frame = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')

    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for a in anos:
        if t >= info[a]['t0']:
            yr = row_y(info[a]['i']) - 24
            rotulo = f'{a}*' if info[a]['parcial'] else str(a)
            d.text((X0 - 22, yr), rotulo, font=F_ROW, fill=(247, 238, 218, 235), anchor='rm')
            k, xc, _ = info[a]['_cont']
            if k:
                d.text((xc, yr), fmt(k), font=F_CONT, fill=(252, 238, 200, 245), anchor='lm')
    if sol is not None:
        texto_sombra(d, (sol[0], sol[1] - sol[2] - 22), MESES[min(11, int(u))], F_MES_SOL,
                     (255, 255, 255), int(255 * min(1.0, 0.4 + L)), anchor='mb')
    if a_cur:
        di = info[a_cur]
        n_tot = di['antes'] + bisect.bisect_right(di['tempos'], t)
        texto_sombra(d, (36, 34), f'Notificações desde 2017: {fmt(n_tot)}', F_TOTAL, (255, 255, 255))
    for a in anos:
        if info[a]['parcial'] and t >= info[a]['t0']:
            texto_sombra(d, (W - 36, LY + LH + 22), f"*{a}: dados até {MESES[info[a]['meses'] - 1]}",
                         F_NOTA, (255, 255, 255), 225, anchor='rm')
    frame = Image.alpha_composite(frame, over)
    global LEGENDA
    if LEGENDA is None:
        LEGENDA = legenda()
    frame.alpha_composite(LEGENDA, (LX, LY))

    card = None
    if t < INTRO:
        card = ('Campinas, 2017–2026', 'Tentativas de suicídio de mulheres notificadas · 1 dia = 1 ano',
                min(1, t / 0.6, (INTRO - t) / 0.4))
    elif a_cur and u is None:
        tn = t - (info[a_cur]['t0'] + 12 * MES)
        parcial = info[a_cur]['parcial']
        card = (f'{a_cur}*' if parcial else str(a_cur), f"{fmt(info[a_cur]['total'])} notificações",
                min(1, tn / 0.25, (NOITE - tn) / 0.25),
                f"*dados até {MESES[info[a_cur]['meses'] - 1]} de {a_cur}" if parcial else None)
    if card and card[2] > 0:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        A = int(255 * card[2])
        cx = W / 2
        dd.text((cx, 150), card[0], font=F_CARD1, fill=(255, 255, 255, A), anchor='mm')
        dd.text((cx, 232), card[1], font=F_CARD2, fill=(236, 230, 210, A), anchor='mm')
        if len(card) > 3 and card[3]:
            dd.text((cx, 284), card[3], font=F_NOTA, fill=(236, 230, 210, A), anchor='mm')
        frame = Image.alpha_composite(frame, ov)

    t_final = fim - FINAL
    if t >= t_final:
        f = min(1.0, (t - t_final) / 0.8)
        ov = Image.new('RGBA', (W, H), (8, 12, 30, int(238 * f)))
        dd = ImageDraw.Draw(ov)
        A = int(255 * min(1.0, max(0.0, (t - t_final - 0.3) / 0.8)))
        cy = H / 2
        dd.text((W / 2, cy - 70), 'Se você precisar de ajuda, ligue 188', font=F_FIM1,
                fill=(255, 255, 255, A), anchor='mm')
        dd.text((W / 2, cy + 10), 'CVV – Centro de Valorização da Vida', font=F_CARD2,
                fill=(250, 214, 92, A), anchor='mm')
        dd.text((W / 2, cy + 64), 'Ligação gratuita, 24 horas · também por chat e e-mail em cvv.org.br',
                font=F_NOTA, fill=(236, 230, 210, A), anchor='mm')
        frame = Image.alpha_composite(frame, ov)
    return frame.convert('RGB')


def caminho_ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return 'ffmpeg'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dados', default='dados/Painel_Violencias_Campinas_filtrado.xlsx')
    ap.add_argument('--saida', default='saida')
    ap.add_argument('--ate-ano', type=int, default=None)
    ap.add_argument('--quadro-final', action='store_true')
    ap.add_argument('--t', type=float, default=None)
    args = ap.parse_args()
    os.makedirs(args.saida, exist_ok=True)
    anos, info, eventos, fim = montar(ler_dados(args.dados))

    with open(os.path.join(args.saida, 'partitura_eventos.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(eventos[0].keys()))
        w.writeheader()
        w.writerows(eventos)

    if args.t is not None:
        quadro(args.t, anos, info, fim).save(os.path.join(args.saida, f'quadro_{args.t:.1f}.png'))
        return
    if args.quadro_final:
        a = anos[-1]
        quadro(info[a]['t0'] + 6.0, anos, info, fim).save(os.path.join(args.saida, 'quadro_campo_completo.png'))
        return

    ate = args.ate_ano or anos[-1]
    nfr = int((fim if ate == anos[-1] else info[ate]['t0'] + 12 * MES + NOITE) * FPS)
    out = os.path.join(args.saida, f'girassois_ate_{ate}.mp4')
    proc = subprocess.Popen([caminho_ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                             '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                             '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for k in range(nfr):
        proc.stdin.write(quadro(k / FPS, anos, info, fim).tobytes())
        if k % (FPS * 5) == 0:
            print(f'  {k / FPS:5.0f} s de {nfr / FPS:.0f} s')
    proc.stdin.close()
    proc.wait()
    print('ok', out, nfr, 'quadros')


if __name__ == '__main__':
    main()
