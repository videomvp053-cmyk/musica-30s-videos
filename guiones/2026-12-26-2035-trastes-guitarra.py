"""En 30 Segundos — ¿Por qué los trastes de la guitarra se van juntando? (música · pregunta + mecanismo + giro)
Programa propio: noche azul petróleo con acentos latón/ámbar. Composición nueva en dos columnas: a la izquierda,
una guitarra dibujada en vertical (clavijero, mástil con 19 trastes colocados con la fórmula real 2^(-n/12),
cuerpo con boca y puente); a la derecha, el texto. Un dedo pisa trastes y la cuerda vibra solo entre el dedo y
el puente, un contador de hercios sube, una llave marca el 50 % / 50 % del traste 12, una barra va «recortando»
el 5,6 % de lo que queda en cada traste y el cierre muestra la «regla del 18» frente a 17,817.
Música original: cuerda pulsada sintetizada (Karplus-Strong) que toca exactamente la nota del traste pisado,
sobre un colchón suave en La menor a 96 ppm con un shaker discreto.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: R. M. Mottola, «Was the Rule of 18 Good Enough?» (liutaiomottola.com): el espaciado de los trastes se
basa en la raíz duodécima de 2; la constante de división sucesiva es 17,817; la «regla del 18» es un método
tradicional, probablemente empírico, que deja los trastes algo más cerca de la cejuela. Física básica: la mitad
de la cuerda vibra al doble de frecuencia (una octava), por eso el traste 12 está en la mitad del tiro.
"""
import sys, os, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
BG0 = (0.04, 0.13, 0.16); BG1 = (0.02, 0.07, 0.10)
CREAM = (0.97, 0.93, 0.84); AMBER = (1.0, 0.72, 0.22); BRASS = (0.83, 0.68, 0.38)
WOOD = (0.55, 0.31, 0.15); WOOD_D = (0.33, 0.17, 0.08); EBONY = (0.12, 0.08, 0.07); SPRUCE = (0.93, 0.78, 0.52)
MINT = (0.45, 0.90, 0.78); GREY = (0.60, 0.68, 0.70)

ESC = [(0.0, 3.6), (3.6, 10.2), (10.2, 16.2), (16.2, 23.6), (23.6, 28.8), (28.8, 33.5)]
DUR = ESC[-1][1]

# geometría de la guitarra (vertical)
NUT, BRIDGE = 250.0, 1470.0; L = BRIDGE - NUT; GX = 275.0
def fret_y(nf): return NUT + L * (1 - 2 ** (-nf / 12))
NFRETS = 19

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ guion de pulsaciones (tiempo, traste)
PLUCKS = [(0.25, 0), (1.9, 7)]
PLUCKS += [(4.3, 0), (5.7, 3), (7.1, 5), (8.5, 7)]
PLUCKS += [(11.0, 0), (12.3, 12), (13.6, 0), (14.9, 12)]
PLUCKS += [(16.8 + 0.5 * i, i + 1) for i in range(12)]
PLUCKS += [(24.2, 12), (25.6, 7), (27.0, 0)]
PLUCKS += [(29.2, 0), (29.7, 4), (30.2, 7), (30.7, 12)]

def fret_at(tm):
    f = 0
    for a, nf in PLUCKS:
        if a - 0.35 <= tm: f = nf
    return f
def finger_y(tm):
    """Posición suave del dedo (en 'trastes' continuos)."""
    prev, cur, t0 = 0, 0, 0.0
    for a, nf in PLUCKS:
        if a - 0.35 <= tm: prev, cur, t0 = cur, nf, a - 0.35
    return lerp(prev, cur, ease((tm - t0) / 0.3))
def last_pluck(tm):
    lp = -10
    for a, nf in PLUCKS:
        if a <= tm: lp = a
    return lp

# ------------------------------------------------------------------ música original
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
rng = np.random.default_rng(1712)
F0 = 220.0
def ks(t0, f, amp, dur=2.2, bright=0.5):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p)
    # suavizar el ruido inicial para un tono más cálido
    for _ in range(2): buf = 0.5 * (buf + np.roll(buf, 1))
    y = np.zeros(N); decay = 0.996
    for i in range(N):
        j = i % p; nj = (i + 1) % p
        y[i] = buf[j]
        buf[j] = decay * (bright * buf[j] + (1 - bright) * buf[nj]) if bright != 0.5 else decay * 0.5 * (buf[j] + buf[nj])
    y *= np.minimum(1, (dur - np.arange(N) / SR) / 0.3)
    out[s:s + N] += amp * y
for a, nf in PLUCKS:
    ks(a, F0 * 2 ** (nf / 12), 0.42, dur=2.0 if a < 16 or a > 23 else 1.0)
# colchón: Am - F - C - G, 2 compases cada uno a 96 ppm
BEAT = 60 / 96
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def pad(t0, dur, ms, amp):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    tt = np.arange(N) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 0.8)
    y = sum(np.sin(2 * np.pi * nota(m) * tt + 0.3 * np.sin(2 * np.pi * 0.25 * tt)) + 0.25 * np.sin(4 * np.pi * nota(m) * tt) for m in ms)
    out[s:s + N] += amp * env * y / len(ms)
prog = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]
tb, k = 0.0, 0
while tb < DUR:
    pad(tb, BEAT * 8 + 0.6, prog[k % 4], 0.10); tb += BEAT * 8; k += 1
tb = 0.0
while tb < DUR - 1:
    s = int(tb * SR); N = min(n - s, int(0.08 * SR)); tt = np.arange(N) / SR
    out[s:s + N] += (0.035 if int(round(tb / (BEAT / 2))) % 2 else 0.02) * rng.normal(0, 1, N) * np.exp(-tt * 60)
    tb += BEAT / 2
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.02)
out = out / np.max(np.abs(out)) * 0.8

# ------------------------------------------------------------------ utilidades de dibujo
def col(ctx, c, a=1.0): ctx.set_source_rgba(*c, a)
def text_at(ctx, s, x, y, size, font="Anton", c=CREAM, a=1.0, bold=False, maxw=430, align="l"):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[0] if align == "l" else x - ex[4] / 2 - ex[0]
    ctx.move_to(xx, y); col(ctx, c, a); ctx.show_text(s)
def wrap(ctx, s, size, font, maxw, bold=False):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size); ls, cur = [], ""
    for wd in s.split():
        tt = (cur + " " + wd).strip()
        if ctx.text_extents(tt)[4] > maxw and cur: ls.append(cur); cur = wd
        else: cur = tt
    return ls + ([cur] if cur else [])
def para(ctx, s, x, y, size, c=CREAM, a=1.0, maxw=420, font="DM Sans", lh=1.28, bold=True):
    for l in wrap(ctx, s, size, font, maxw, bold):
        text_at(ctx, l, x, y, size, font, c, a, bold, maxw + 30); y += size * lh
    return y
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

STR_X = [GX - 50 + 20 * i for i in range(6)]   # 6 cuerdas
HI = 2                                          # cuerda resaltada (La)

def guitarra(ctx, tm, hl_frets=(), glow12=0.0, fingerk=1.0):
    # cuerpo
    ctx.save()
    by = 1330
    ctx.move_to(GX, 1060)
    ctx.curve_to(GX + 150, 1050, GX + 175, 1150, GX + 135, 1215)
    ctx.curve_to(GX + 120, 1245, GX + 215, 1300, GX + 215, 1420)
    ctx.curve_to(GX + 215, 1560, GX + 110, 1610, GX, 1610)
    ctx.curve_to(GX - 110, 1610, GX - 215, 1560, GX - 215, 1420)
    ctx.curve_to(GX - 215, 1300, GX - 120, 1245, GX - 135, 1215)
    ctx.curve_to(GX - 175, 1150, GX - 150, 1050, GX, 1060)
    ctx.close_path()
    g = cairo.LinearGradient(GX - 215, 0, GX + 215, 0)
    g.add_color_stop_rgb(0, *[c * 0.8 for c in SPRUCE]); g.add_color_stop_rgb(0.5, *SPRUCE); g.add_color_stop_rgb(1, *[c * 0.75 for c in SPRUCE])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(8); col(ctx, WOOD_D); ctx.stroke()
    # boca
    col(ctx, WOOD_D); ctx.arc(GX, 1250, 62, 0, 2 * math.pi); ctx.set_line_width(10); ctx.stroke()
    col(ctx, (0.08, 0.05, 0.04)); ctx.arc(GX, 1250, 52, 0, 2 * math.pi); ctx.fill()
    # puente
    col(ctx, EBONY); rrect(ctx, GX - 95, BRIDGE - 18, 190, 40, 12); ctx.fill()
    col(ctx, CREAM); ctx.rectangle(GX - 70, BRIDGE - 4, 140, 7); ctx.fill()
    ctx.restore()
    # clavijero
    col(ctx, WOOD); rrect(ctx, GX - 70, 120, 140, 125, 22); ctx.fill()
    for i in range(3):
        for sgn in (-1, 1):
            col(ctx, BRASS); ctx.arc(GX + sgn * 88, 145 + 38 * i, 13, 0, 2 * math.pi); ctx.fill()
    # mástil (diapasón)
    col(ctx, EBONY); ctx.move_to(GX - 62, NUT); ctx.line_to(GX + 62, NUT); ctx.line_to(GX + 78, fret_y(NFRETS) + 30)
    ctx.line_to(GX - 78, fret_y(NFRETS) + 30); ctx.close_path(); ctx.fill()
    # marcadores
    for m in (3, 5, 7, 9, 15, 17):
        y = (fret_y(m) + fret_y(m - 1)) / 2; col(ctx, CREAM, 0.55); ctx.arc(GX, y, 8, 0, 2 * math.pi); ctx.fill()
    y12 = (fret_y(12) + fret_y(11)) / 2
    for dx in (-22, 22): col(ctx, CREAM, 0.55); ctx.arc(GX + dx, y12, 8, 0, 2 * math.pi); ctx.fill()
    # cejuela
    col(ctx, CREAM); ctx.rectangle(GX - 64, NUT - 10, 128, 12); ctx.fill()
    # trastes
    for nf in range(1, NFRETS + 1):
        y = fret_y(nf); hw = 62 + 16 * (y - NUT) / (fret_y(NFRETS) + 30 - NUT)
        hl = nf in hl_frets or (nf == 12 and glow12 > 0)
        c = AMBER if hl else (0.78, 0.78, 0.74)
        if nf == 12 and glow12 > 0:
            col(ctx, AMBER, 0.25 * glow12); ctx.rectangle(GX - hw - 20, y - 10, 2 * hw + 40, 20); ctx.fill()
        ctx.set_line_width(7 if hl else 5); col(ctx, c); ctx.move_to(GX - hw, y); ctx.line_to(GX + hw, y); ctx.stroke()
    # cuerdas
    fy = finger_y(tm)
    stop = fret_y(fy) if fy > 0.02 else NUT
    lp = last_pluck(tm); vib = math.exp(-(tm - lp) * 2.2) if lp > 0 else 0.0
    for i, x in enumerate(STR_X):
        xb = GX - 60 + 24 * i
        ctx.set_line_width(2 + 0.5 * (5 - i))
        if i != HI:
            col(ctx, (0.85, 0.85, 0.80), 0.8); ctx.move_to(x, NUT - 4); ctx.line_to(xb, BRIDGE); ctx.stroke()
    # cuerda resaltada: parte muerta + parte que vibra
    x0, xb = STR_X[HI], GX - 60 + 24 * HI
    def sx(y): return lerp(x0, xb, (y - NUT) / L)
    col(ctx, (0.85, 0.85, 0.80), 0.5); ctx.set_line_width(4); ctx.move_to(sx(NUT - 4), NUT - 4); ctx.line_to(sx(stop), stop); ctx.stroke()
    seg = BRIDGE - stop
    col(ctx, AMBER, 0.35); ctx.set_line_width(14 * vib + 4)
    ctx.move_to(sx(stop), stop); ctx.line_to(xb, BRIDGE); ctx.stroke()
    ctx.set_line_width(5); col(ctx, AMBER)
    ctx.move_to(sx(stop), stop)
    for j in range(1, 61):
        y = stop + seg * j / 60
        amp = 9 * vib * math.sin(math.pi * j / 60) * math.sin(tm * 70)
        ctx.line_to(sx(y) + amp, y)
    ctx.stroke()
    # dedo
    if fy > 0.02 and fingerk > 0:
        yd = fret_y(fy) - min(26, (fret_y(fy) - fret_y(max(0, fy - 1))) * 0.45)
        col(ctx, (0.96, 0.74, 0.60), fingerk); ctx.arc(sx(yd), yd, 24, 0, 2 * math.pi); ctx.fill()
        col(ctx, (0.75, 0.50, 0.38), fingerk); ctx.set_line_width(4); ctx.arc(sx(yd), yd, 24, 0, 2 * math.pi); ctx.stroke()
    return stop

TX = 520   # columna de texto

def bg(ctx):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *BG0); g.add_color_stop_rgb(1, *BG1)
    ctx.set_source(g); ctx.paint()
    # pentagrama tenue de fondo
    ctx.set_line_width(2); col(ctx, MINT, 0.05)
    for blk in (1650, 1700):
        pass
    for i in range(5):
        y = 1660 + 18 * i; ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()

def hz_box(ctx, tm, y, a):
    f = F0 * 2 ** (fret_at(tm) / 12)
    col(ctx, (1, 1, 1), 0.07 * a); rrect(ctx, TX, y, 420, 150, 26); ctx.fill()
    text_at(ctx, "LA CUERDA VIBRA A", TX + 30, y + 44, 28, "DM Sans", GREY, a, True)
    text_at(ctx, f"{f:.0f} Hz", TX + 30, y + 125, 74, "Anton", AMBER, a)
    text_at(ctx, f"traste {fret_at(tm)}", TX + 300, y + 120, 30, "DM Sans", CREAM, a * 0.8, True, maxw=110)

def frame(ctx, tm):
    bg(ctx)
    i = max(j for j, (a, b) in enumerate(ESC) if tm >= a)
    a0, b0 = ESC[i]; lt = tm - a0
    a = smooth(lt / 0.35) * smooth((b0 - tm) / 0.3) if i < len(ESC) - 1 else smooth(lt / 0.35)
    if i == 0: a = smooth((b0 - tm) / 0.3)

    hl = ()
    glow12 = 0.0
    if i == 3: hl = tuple(range(1, fret_at(tm) + 1))
    if i == 2: glow12 = smooth((lt - 0.6) / 0.5)
    if i == 4 and lt > 0.3: glow12 = 1.0
    stop = guitarra(ctx, tm, hl, glow12)

    if i == 0:
        text_at(ctx, "¿POR QUÉ", TX, 330, 112, c=CREAM)
        text_at(ctx, "LOS TRASTES", TX, 460, 112, c=CREAM)
        text_at(ctx, "SE VAN", TX, 590, 112, c=AMBER)
        text_at(ctx, "JUNTANDO?", TX, 720, 112, c=AMBER)
        # flechas de espaciado decreciente
        for k, nf in enumerate((1, 5, 10, 15)):
            y1, y2 = fret_y(nf - 1 if nf > 1 else 0), fret_y(nf)
            kk = smooth((tm - 0.4 - 0.35 * k) / 0.4)
            col(ctx, MINT, kk); ctx.set_line_width(4)
            ctx.move_to(GX + 105, y1 + 4); ctx.line_to(GX + 105, y2 - 4); ctx.stroke()
            for yy, d in ((y1 + 4, 1), (y2 - 4, -1)):
                ctx.move_to(GX + 95, yy + 10 * d); ctx.line_to(GX + 105, yy); ctx.line_to(GX + 115, yy + 10 * d); ctx.stroke()
        para(ctx, "Arriba, anchos. Abajo, cada vez más estrechos.", TX, 840, 42, GREY, smooth((tm - 1.2) / 0.5))
        hz_box(ctx, tm, 1060, smooth((tm - 0.3) / 0.4))
    elif i == 1:
        text_at(ctx, "PISAR UN TRASTE", TX, 330, 74, c=CREAM, a=a)
        text_at(ctx, "ACORTA LA CUERDA", TX, 420, 74, c=AMBER, a=a)
        para(ctx, "Solo vibra el trozo que queda entre tu dedo y el puente.", TX, 510, 40, GREY, a)
        para(ctx, "Cuerda más corta = nota más aguda.", TX, 700, 40, CREAM, a * smooth((lt - 1.5) / 0.5))
        hz_box(ctx, tm, 860, a)
        para(ctx, "Cada traste sube un semitono.", TX, 1090, 40, MINT, a * smooth((lt - 2.8) / 0.5))
        # llave de longitud vibrante
        col(ctx, AMBER, a * 0.8); ctx.set_line_width(4)
        xr = GX - 95
        ctx.move_to(xr + 12, stop); ctx.line_to(xr, stop); ctx.line_to(xr, BRIDGE); ctx.line_to(xr + 12, BRIDGE); ctx.stroke()
    elif i == 2:
        k = back((lt - 0.2) / 0.6)
        text_at(ctx, "TRASTE 12", TX, 330, 110 * (0.8 + 0.2 * k), c=AMBER, a=a)
        text_at(ctx, "= JUSTO LA MITAD", TX, 420, 64, c=CREAM, a=a)
        para(ctx, "Media cuerda vibra el doble de rápido: la misma nota, una octava más aguda.", TX, 510, 40, GREY, a)
        hz_box(ctx, tm, 760, a)
        kk = smooth((lt - 0.8) / 0.6)
        y12 = fret_y(12); xr = GX - 95
        col(ctx, MINT, a * kk); ctx.set_line_width(5)
        for ya, yb in ((NUT, y12), (y12, BRIDGE)):
            ctx.move_to(xr + 14, ya + 3); ctx.line_to(xr, ya + 3); ctx.line_to(xr, yb - 3); ctx.line_to(xr + 14, yb - 3); ctx.stroke()
        text_at(ctx, "50 %", 80, (NUT + y12) / 2 + 20, 50, "Anton", MINT, a * kk, maxw=95)
        text_at(ctx, "50 %", 80, y12 + 130, 50, "Anton", MINT, a * kk, maxw=95)
        para(ctx, "220 Hz → 440 Hz", TX, 1000, 52, AMBER, a * smooth((lt - 2.0) / 0.5), font="Anton", bold=False)
    elif i == 3:
        text_at(ctx, "12 PASOS IGUALES", TX, 330, 76, c=CREAM, a=a)
        text_at(ctx, "…EN PROPORCIÓN", TX, 420, 76, c=AMBER, a=a)
        para(ctx, "Cada traste recorta el 5,6 % de la cuerda que queda. Como queda menos, cada recorte mide menos.", TX, 510, 38, GREY, a)
        # barra de recortes: cuerda que queda desde la cejuela (horizontal, a escala)
        bx, bw, by = TX, 420, 900
        nf = fret_at(tm)
        col(ctx, (1, 1, 1), 0.06 * a); rrect(ctx, bx - 14, by - 70, bw + 28, 560, 24); ctx.fill()
        text_at(ctx, "LO QUE MIDE CADA TRASTE", bx, by - 24, 26, "DM Sans", GREY, a, True)
        for m in range(1, 13):
            seg = L * (2 ** (-(m - 1) / 12) - 2 ** (-m / 12))
            w = bw * seg / (L * (1 - 2 ** (-1 / 12)))
            yy = by + 10 + (m - 1) * 38
            on = m <= nf
            kk = smooth((tm - (16.8 + 0.5 * (m - 1) - 0.35)) / 0.25) if on else 0
            col(ctx, AMBER if m == nf else BRASS, a * (0.25 + 0.75 * kk)); rrect(ctx, bx, yy, max(8, w * kk), 26, 8); ctx.fill()
            if on: text_at(ctx, str(m), bx + w * kk + 12, yy + 23, 24, "DM Sans", CREAM, a * kk, True, maxw=60)
        text_at(ctx, "× 0,944 cada vez", bx, by + 505, 44, "Anton", MINT, a * smooth((lt - 3) / 0.5))
    elif i == 4:
        text_at(ctx, "EL TRUCO DE", TX, 330, 74, c=CREAM, a=a)
        text_at(ctx, "LOS LUTHIERES", TX, 420, 74, c=CREAM, a=a)
        para(ctx, "Un método tradicional para marcar trastes es la «regla del 18»: divide lo que queda entre 18 y pon el siguiente.", TX, 510, 38, GREY, a)
        k = back((lt - 1.6) / 0.6)
        text_at(ctx, "÷ 18", TX, 920, 130, c=BRASS, a=a * smooth((lt - 0.8) / 0.4))
        text_at(ctx, "aproximado", TX + 230, 900, 34, "DM Sans", GREY, a * smooth((lt - 0.8) / 0.4), True, maxw=200)
        text_at(ctx, "÷ 17,817", TX, 1110, 130 * (0.8 + 0.2 * k), c=AMBER, a=a * smooth((lt - 1.6) / 0.4))
        para(ctx, "El número exacto que sale de la raíz duodécima de 2.", TX, 1180, 36, CREAM, a * smooth((lt - 2.4) / 0.5))
    else:
        text_at(ctx, "AHORA LO VES:", TX, 330, 70, c=CREAM, a=a)
        text_at(ctx, "MATEMÁTICAS", TX, 440, 100, c=AMBER, a=a)
        text_at(ctx, "QUE SUENAN", TX, 550, 100, c=AMBER, a=a)
        para(ctx, "¿Qué instrumento con trastes tocas… o te gustaría aprender? Te leo en los comentarios.", TX, 680, 40, CREAM, a)
        col(ctx, (1, 1, 1), 0.07 * a); rrect(ctx, TX, 960, 420, 250, 26); ctx.fill()
        text_at(ctx, "TRASTE 12 → QUEDA ½", TX + 30, 1050, 46, "Anton", MINT, a * smooth((lt - 0.6) / 0.4), maxw=360)
        text_at(ctx, "TRASTE 24 → QUEDA ¼", TX + 30, 1150, 46, "Anton", MINT, a * smooth((lt - 1.2) / 0.4), maxw=360)
        text_at(ctx, "↓", TX + 180, 1340 + 14 * math.sin(tm * 4), 90, "DM Sans", AMBER, a, True)
    # marca y progreso (línea vertical a la derecha)
    col(ctx, CREAM, 0.12); rrect(ctx, 990, 260, 8, 1200, 4); ctx.fill()
    col(ctx, AMBER); rrect(ctx, 990, 260, 8, max(8, 1200 * tm / DUR), 4); ctx.fill()
    text_at(ctx, "EN 30 SEGUNDOS", W / 2, 1800, 34, "DM Sans", CREAM, 0.55, True, maxw=600, align="c")

def main():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if "--frames" in sys.argv:
        d = os.environ.get("FDIR", "."); os.makedirs(d, exist_ok=True)
        for s in sys.argv[sys.argv.index("--frames") + 1:]:
            frame(ctx, float(s)); surf.flush(); surf.write_to_png(f"{d}/f_{float(s):05.1f}.png")
        return
    OUT = sys.argv[1] if len(sys.argv) > 1 else "trastes.mp4"; WAV = OUT + ".wav"
    w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", WAV,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        frame(ctx, f / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait(); os.remove(WAV)

if __name__ == "__main__":
    main()
