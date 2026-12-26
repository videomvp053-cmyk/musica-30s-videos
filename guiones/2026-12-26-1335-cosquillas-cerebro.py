"""En 30 Segundos — ¿Por qué no puedes hacerte cosquillas a ti mismo? (cuerpo humano, pregunta + experimento)
Programa propio: fondo claro melocotón con tinta ciruela (primer vídeo de fondo claro), una mano dibujada
con una pluma que roza la palma, un cerebro con el cerebelo resaltado que envía una «copia del movimiento»,
un «cosquillómetro» horizontal que sube o baja, una segunda mano ajena, el experimento del brazo robótico
con un contador de retraso 0 -> 100 -> 200 ms y un cierre que invita a probarlo.
Música original: marimba FM en Re mayor a 112 ppm con bajo pizzicato y trinos agudos cuando hay cosquillas.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: Blakemore, Wolpert y Frith (1999) «Spatio-temporal prediction modulates the perception of
self-produced stimuli», J. Cogn. Neurosci. (robot: la mano izquierda mueve un brazo robótico que roza la palma
derecha; retrasos de 0, 100, 200 y 300 ms; la sensación de cosquillas aumenta progresivamente de 0 a 200 ms);
Scientific American «Why can't a person tickle himself?» (el cerebelo predice la sensación de los movimientos
propios y atenúa la respuesta; con retraso la sensación vuelve a ser cosquillosa); Horizon, Comisión Europea
«The science of tickling» (el cerebro amortigua el roce que puede predecir; el cerebelo y la corteza somatosensorial).
"""
import sys, os, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
BG0 = (0.99, 0.92, 0.84); BG1 = (0.97, 0.80, 0.72)
INK = (0.24, 0.11, 0.28); CORAL = (0.93, 0.36, 0.31); TEAL = (0.07, 0.52, 0.53)
SKIN = (0.98, 0.78, 0.62); SKIN_D = (0.80, 0.55, 0.42); SKIN2 = (0.72, 0.50, 0.36); SKIN2_D = (0.52, 0.34, 0.24)
PINK = (0.96, 0.62, 0.70); PINK_D = (0.78, 0.40, 0.52); STEEL = (0.55, 0.60, 0.66); STEEL_D = (0.32, 0.36, 0.42)
WHITE = (1, 1, 1); SOFT = (0.45, 0.30, 0.45)

ESC = [(0.0, 3.8), (3.8, 11.0), (11.0, 15.5), (15.5, 25.0), (25.0, 29.5), (29.5, 34.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ cosquillómetro (nivel 0..1 en el tiempo)
def nivel(tm):
    if tm < 3.8: return 0.55 + 0.05 * math.sin(tm * 3)          # pregunta: ¿cuánto?
    if tm < 11.0: return lerp(0.55, 0.12, smooth((tm - 5.5) / 1.5))
    if tm < 15.5: return lerp(0.12, 0.92, ease((tm - 12.0) / 0.9))
    if tm < 25.0:
        if tm < 18.5: return 0.12
        if tm < 20.6: return lerp(0.12, 0.40, ease((tm - 18.6) / 0.7))
        if tm < 22.7: return lerp(0.40, 0.72, ease((tm - 20.7) / 0.7))
        return 0.72
    return 0.72

# ------------------------------------------------------------------ música original
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(1999)
BEAT = 60 / 112
def marimba(t0, m, amp, dur=0.9):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    tt = np.arange(N) / SR; f = nota(m)
    mod = 1.8 * np.exp(-tt * 18) * np.sin(2 * np.pi * f * 4 * tt)
    y = np.sin(2 * np.pi * f * tt + mod) * np.exp(-tt * 6) * np.minimum(1, tt / 0.004)
    out[s:s + N] += amp * y
def pizz(t0, m, amp):
    s = int(t0 * SR); N = min(n - s, int(0.6 * SR))
    if N <= 0: return
    tt = np.arange(N) / SR; f = nota(m)
    y = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9) * np.minimum(1, tt / 0.003)
    out[s:s + N] += amp * y
def trino(t0, dur, amp):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    tt = np.arange(N) / SR
    f = 1760 + 220 * np.sign(np.sin(2 * np.pi * 14 * tt))
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.15)
    out[s:s + N] += amp * env * np.sin(2 * np.pi * np.cumsum(f) / SR)
# progresión D - Bm - G - A (2 compases de 4 tiempos cada acorde = 4.29 s)
prog = [(50, [62, 66, 69, 74]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74]), (45, [61, 64, 69, 73])]
k = 0; tb = 0.0
while tb < DUR - 0.3:
    bass, ch = prog[(k // 8) % 4]
    pizz(tb, bass if k % 2 == 0 else bass + 7, 0.20)
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    marimba(tb, ch[pat[k % 8]], 0.13)
    if k % 4 == 3: marimba(tb + BEAT / 2, ch[(pat[k % 8] + 1) % 4] + 12, 0.07)
    k += 1; tb += BEAT
for a, b in ((1.0, 2.6), (12.2, 14.8), (19.0, 20.3), (21.0, 24.0)):
    trino(a, b - a, 0.05)
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.8

# ------------------------------------------------------------------ utilidades de dibujo
def col(ctx, c, a=1.0): ctx.set_source_rgba(*c, a)
def text_c(ctx, s, x, y, size, font="Anton", c=INK, a=1.0, bold=False, maxw=850):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 3; ctx.set_font_size(size); ex = ctx.text_extents(s)
    ctx.move_to(x - ex[4] / 2 - ex[0], y); col(ctx, c, a); ctx.show_text(s)
def wrap(ctx, s, size, font, maxw):
    ctx.select_font_face(font); ctx.set_font_size(size); ls, cur = [], ""
    for wd in s.split():
        tt = (cur + " " + wd).strip()
        if ctx.text_extents(tt)[4] > maxw and cur: ls.append(cur); cur = wd
        else: cur = tt
    return ls + ([cur] if cur else [])
def para(ctx, s, y, size, c=SOFT, a=1.0, maxw=860, font="DM Sans", lh=1.3, bold=False):
    for l in wrap(ctx, s, size, font, maxw):
        text_c(ctx, l, W / 2, y, size, font, c, a, bold, maxw + 40); y += size * lh
    return y
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
def capsule(ctx, x1, y1, x2, y2, r):
    ang = math.atan2(y2 - y1, x2 - x1)
    ctx.new_sub_path(); ctx.arc(x2, y2, r, ang - math.pi / 2, ang + math.pi / 2); ctx.arc(x1, y1, r, ang + math.pi / 2, ang + 1.5 * math.pi); ctx.close_path()

def mano(ctx, cx, cy, s, c=SKIN, cd=SKIN_D, palma_arriba=True, dedos=0.0):
    """Mano abierta vista de frente, palma hacia el espectador. dedos: flexión (0..1)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_line_width(5 / s * s * 1.0)
    # muñeca
    col(ctx, c); rrect(ctx, -70, 90, 140, 150, 40); ctx.fill_preserve(); col(ctx, cd); ctx.set_line_width(5); ctx.stroke()
    # dedos
    fx = [-78, -27, 24, 72]; fl = [150, 185, 175, 135]
    for i in range(4):
        ln = fl[i] * (1 - 0.25 * dedos * (0.5 + 0.5 * math.sin(i)))
        col(ctx, c); capsule(ctx, fx[i], -40, fx[i] + (i - 1.5) * 8, -40 - ln, 24); ctx.fill_preserve(); col(ctx, cd); ctx.stroke()
    # pulgar
    col(ctx, c); capsule(ctx, -80, 50, -165, -40, 27); ctx.fill_preserve(); col(ctx, cd); ctx.stroke()
    # palma
    col(ctx, c); rrect(ctx, -105, -70, 210, 200, 70); ctx.fill()
    ctx.set_line_width(5); col(ctx, cd); rrect(ctx, -105, -70, 210, 200, 70); ctx.stroke()
    # tapar costuras de dedos
    col(ctx, c); rrect(ctx, -98, -64, 196, 60, 30); ctx.fill()
    # pliegues
    ctx.set_line_width(4); col(ctx, cd, 0.7)
    ctx.move_to(-80, 10); ctx.curve_to(-30, -10, 30, -5, 85, 5); ctx.stroke()
    ctx.move_to(-60, 60); ctx.curve_to(-20, 40, 20, 40, 50, 50); ctx.stroke()
    ctx.restore()

def pluma(ctx, x, y, ang, s, c=CORAL, a=1.0):
    """Pluma: punta en (x,y)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # raquis
    ctx.set_line_width(5); col(ctx, INK, a)
    ctx.move_to(0, 0); ctx.curve_to(60, -20, 160, -30, 300, -10); ctx.stroke()
    # barbas
    for i in range(20):
        u = 0.15 + i / 22; px = lerp(20, 290, u); py = -15 - 10 * math.sin(u * 3)
        L = 55 * math.sin(math.pi * u) + 10
        col(ctx, c, a * 0.9); ctx.set_line_width(7)
        ctx.move_to(px, py); ctx.line_to(px + 20, py - L); ctx.stroke()
        col(ctx, c, a * 0.7)
        ctx.move_to(px, py); ctx.line_to(px + 22, py + L * 0.8); ctx.stroke()
    ctx.restore()

def cerebro(ctx, cx, cy, s, glow=0.0, a=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # silueta
    ctx.new_path()
    ctx.move_to(-160, 40)
    ctx.curve_to(-200, -40, -150, -130, -60, -135)
    ctx.curve_to(0, -170, 90, -150, 140, -100)
    ctx.curve_to(200, -50, 200, 30, 160, 60)
    ctx.curve_to(120, 90, 40, 80, 0, 85)
    ctx.curve_to(-60, 95, -130, 90, -160, 40)
    ctx.close_path()
    col(ctx, PINK, a); ctx.fill_preserve(); col(ctx, PINK_D, a); ctx.set_line_width(6); ctx.stroke()
    # surcos
    ctx.set_line_width(5); col(ctx, PINK_D, a * 0.8)
    for pts in (((-120, -40), (-80, -90), (-30, -60), (-10, -110)), ((10, -20), (50, -80), (90, -40), (130, -80)),
                ((-130, 20), (-80, -10), (-40, 40), (0, 0)), ((20, 40), (60, 10), (100, 50), (150, 10))):
        ctx.move_to(*pts[0]); ctx.curve_to(*pts[1], *pts[2], *pts[3]); ctx.stroke()
    # cerebelo (detrás y abajo)
    if glow > 0:
        rg = cairo.RadialGradient(120, 105, 0, 120, 105, 130); rg.add_color_stop_rgba(0, *TEAL, 0.45 * glow * a); rg.add_color_stop_rgba(1, *TEAL, 0)
        ctx.set_source(rg); ctx.arc(120, 105, 130, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(120, 100); ctx.scale(1.4, 0.8)
    ctx.arc(0, 0, 48, 0, 2 * math.pi); ctx.restore()
    col(ctx, lerp_c(PINK, TEAL, glow), a); ctx.fill_preserve(); col(ctx, lerp_c(PINK_D, INK, glow), a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(3)
    for k in range(3):
        ctx.move_to(85, 90 + k * 12); ctx.curve_to(110, 85 + k * 12, 135, 85 + k * 12, 160, 92 + k * 12); ctx.stroke()
    ctx.restore()

def lerp_c(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))

def onda(ctx, x0, x1, y, amp, tm, c, a=1.0, freq=9):
    ctx.set_line_width(7); col(ctx, c, a); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for x in range(int(x0), int(x1), 4):
        u = (x - x0) / (x1 - x0)
        yy = y + amp * math.sin(math.pi * u) * math.sin(u * freq * math.pi - tm * 10)
        (ctx.move_to if x == int(x0) else ctx.line_to)(x, yy)
    ctx.stroke()

def medidor(ctx, tm, a=1.0, y=1395):
    v = nivel(tm)
    text_c(ctx, "COSQUILLÓMETRO", W / 2, y - 30, 40, "DM Sans", INK, a * 0.85, bold=True)
    x0, x1 = 130, 950
    col(ctx, WHITE, 0.75 * a); rrect(ctx, x0, y, x1 - x0, 56, 28); ctx.fill()
    gr = cairo.LinearGradient(x0, 0, x1, 0); gr.add_color_stop_rgb(0, *TEAL); gr.add_color_stop_rgb(1, *CORAL)
    ctx.set_source(gr); rrect(ctx, x0 + 6, y + 6, max(44, (x1 - x0 - 12) * v), 44, 22); ctx.fill()
    ctx.set_line_width(4); col(ctx, INK, a); rrect(ctx, x0, y, x1 - x0, 56, 28); ctx.stroke()
    for i in range(1, 10):
        xx = lerp(x0, x1, i / 10); col(ctx, INK, 0.25 * a); ctx.move_to(xx, y + 44); ctx.line_to(xx, y + 56); ctx.stroke()
    text_c(ctx, f"{int(round(v * 100))} %", W / 2, y + 125, 58, "Anton", CORAL if v > 0.5 else TEAL, a)

def fondo(ctx, tm):
    gr = cairo.LinearGradient(0, 0, 0, H); gr.add_color_stop_rgb(0, *BG0); gr.add_color_stop_rgb(1, *BG1); ctx.set_source(gr); ctx.paint()
    # puntitos que flotan, suaves
    for i in range(26):
        px = (i * 197 + tm * (8 + i % 5) * 3) % (W + 80) - 40
        py = (i * 331) % H + 12 * math.sin(tm * 0.8 + i)
        col(ctx, CORAL if i % 3 else TEAL, 0.09); ctx.arc(px, py, 6 + i % 4 * 3, 0, 2 * math.pi); ctx.fill()

def alpha_esc(tm, i):
    a0, a1 = ESC[i]
    ai = 1.0 if i == 0 else ease((tm - a0) / 0.45)
    ao = 1.0 if i == len(ESC) - 1 else 1 - ease((tm - (a1 - 0.3)) / 0.3)
    return ai * ao

def roce(tm, base=0.0):
    """oscilación de la pluma sobre la palma"""
    return math.sin(tm * 9) * 34 + base

def frame(ctx, tm):
    fondo(ctx, tm)
    i = next((k for k, (a, b) in enumerate(ESC) if a <= tm < b), len(ESC) - 1)
    a = alpha_esc(tm, i); lt = tm - ESC[i][0]
    if i == 0:
        text_c(ctx, "¿POR QUÉ NO PUEDES", W / 2, 330, 104, c=INK)
        text_c(ctx, "HACERTE COSQUILLAS?", W / 2, 450, 104, c=CORAL)
        para(ctx, "Inténtalo: no funciona. Y tiene explicación.", 540, 44, SOFT)
        mano(ctx, 470, 980, 1.25)
        dx = roce(tm)
        pluma(ctx, 460 + dx, 930, -0.55, 1.15)
        medidor(ctx, tm)
        text_c(ctx, "?", 885, 1395 - 60, 110, c=CORAL, a=0.6 + 0.4 * math.sin(tm * 4))
    elif i == 1:
        text_c(ctx, "TU CEREBRO", W / 2, 300, 110, c=INK, a=a)
        text_c(ctx, "LO VE VENIR", W / 2, 415, 110, c=TEAL, a=a)
        g = smooth((lt - 0.8) / 1.0)
        cerebro(ctx, 540, 610, 0.95 * (0.85 + 0.15 * back(lt / 0.6)), glow=g, a=a)
        # mano propia sujetando la pluma (abajo)
        mano(ctx, 360, 1000, 0.95)
        dx = roce(tm) * 0.8
        pluma(ctx, 350 + dx, 960, -0.5, 0.95)
        # mano que mueve (la propia, a la derecha, sujetando el extremo)
        ex, ey = 350 + dx + 0.95 * 300 * math.cos(-0.5) - 10, 960 + 0.95 * 300 * math.sin(-0.5) + 10
        col(ctx, SKIN, a); ctx.arc(ex + 40, ey, 46, 0, 2 * math.pi); ctx.fill_preserve(); col(ctx, SKIN_D, a); ctx.set_line_width(5); ctx.stroke()
        # flecha punteada: copia del movimiento cerebro -> mano
        k = smooth((lt - 1.6) / 1.2)
        if k > 0:
            ctx.set_dash([18, 14], -tm * 60); ctx.set_line_width(7); col(ctx, TEAL, a * k)
            ctx.move_to(650, 730); ctx.curve_to(820, 760, 860, 800, ex + 60, ey - 40); ctx.stroke(); ctx.set_dash([])
            col(ctx, WHITE, 0.9 * a * k); rrect(ctx, 600, 740, 400, 110, 30); ctx.fill()
            ctx.set_line_width(4); col(ctx, TEAL, a * k); rrect(ctx, 600, 740, 400, 110, 30); ctx.stroke()
            text_c(ctx, "«Ya sé lo que viene»", 800, 808, 40, "DM Sans", INK, a * k, bold=True, maxw=370)
        para(ctx, "El cerebelo predice el roce de tus propios movimientos y lo atenúa.", 1262, 41, INK, a * smooth((lt - 2.5) / 0.8), maxw=860)
        medidor(ctx, tm, a, y=1405)
    elif i == 2:
        text_c(ctx, "SI TE LO HACE OTRA", W / 2, 300, 98, c=INK, a=a)
        text_c(ctx, "PERSONA…", W / 2, 410, 98, c=CORAL, a=a)
        mano(ctx, 360, 830, 1.05)
        ent = ease((lt - 0.3) / 0.8)
        dx = roce(tm * 1.3) * 1.1
        hx = lerp(1250, 780, ent)
        pluma(ctx, 380 + dx + (hx - 780), 790, -0.45, 1.05, c=TEAL)
        # mano ajena (otro tono de piel), sujeta el extremo
        px = 380 + dx + (hx - 780) + 1.05 * 300 * math.cos(-0.45); py = 790 + 1.05 * 300 * math.sin(-0.45)
        col(ctx, SKIN2); ctx.arc(px + 30, py + 5, 52, 0, 2 * math.pi); ctx.fill_preserve(); col(ctx, SKIN2_D); ctx.set_line_width(5); ctx.stroke()
        capsule(ctx, px + 30, py + 5, px + 300, py + 90, 48); col(ctx, SKIN2); ctx.fill_preserve(); col(ctx, SKIN2_D); ctx.stroke()
        k = smooth((lt - 0.9) / 0.6)
        onda(ctx, 140, 940, 1150, 70 * k, tm, CORAL, a)
        para(ctx, "…no hay predicción: el roce llega por sorpresa.", 1262, 42, SOFT, a * k)
        medidor(ctx, tm, a, y=1405)
    elif i == 3:
        text_c(ctx, "EL EXPERIMENTO", W / 2, 285, 104, c=INK, a=a)
        text_c(ctx, "DEL ROBOT · 1999", W / 2, 395, 80, c=TEAL, a=a)
        para(ctx, "Mueves una palanca y un brazo robótico te roza la palma… con retraso.", 470, 40, SOFT, a, maxw=880)
        # mano derecha (recibe)
        mano(ctx, 360, 860, 0.8)
        # base + brazo robótico
        bx, by = 720, 1010
        sw = math.sin(tm * 6) * 0.18
        j1 = (bx, by); L1, L2 = 240, 230
        tx, ty_ = 400 + math.sin(tm * 6) * 32, 870
        dxr, dyr = tx - bx, ty_ - by; d = min(L1 + L2 - 1, math.hypot(dxr, dyr))
        base = math.atan2(dyr, dxr); off = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
        ang1 = base + off
        j2 = (j1[0] + L1 * math.cos(ang1), j1[1] + L1 * math.sin(ang1)); j3 = (tx, ty_)
        col(ctx, STEEL_D, a); rrect(ctx, bx - 90, by - 10, 180, 70, 20); ctx.fill()
        for (p, q) in ((j1, j2), (j2, j3)):
            capsule(ctx, *p, *q, 26); col(ctx, STEEL, a); ctx.fill_preserve(); col(ctx, STEEL_D, a); ctx.set_line_width(5); ctx.stroke()
        for p in (j1, j2):
            col(ctx, CORAL, a); ctx.arc(*p, 20, 0, 2 * math.pi); ctx.fill()
        col(ctx, (1.0, 0.86, 0.35), a); ctx.arc(*j3, 30, 0, 2 * math.pi); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
        # palanca de la mano izquierda (izquierda abajo)
        lx, ly = 210, 1100
        col(ctx, STEEL_D, a); rrect(ctx, lx - 80, ly, 160, 34, 12); ctx.fill()
        la = -1.57 + math.sin(tm * 6 + 0.0) * 0.35
        ctx.set_line_width(16); col(ctx, INK, a); ctx.move_to(lx, ly); ctx.line_to(lx + 110 * math.cos(la), ly + 110 * math.sin(la)); ctx.stroke()
        col(ctx, CORAL, a); ctx.arc(lx + 110 * math.cos(la), ly + 110 * math.sin(la), 24, 0, 2 * math.pi); ctx.fill()
        # contador de retraso
        if lt < 3.0: ms = 0
        elif lt < 5.1: ms = 100
        else: ms = 200
        pulso = back((lt - (0 if ms == 0 else 3.0 if ms == 100 else 5.1)) / 0.4)
        col(ctx, INK, a); rrect(ctx, 590, 1140, 360, 140, 30); ctx.fill()
        text_c(ctx, "RETRASO", 770, 1180, 30, "DM Sans", (1, 0.9, 0.8), a, bold=True)
        text_c(ctx, f"{ms} ms", 770, 1262, 70 * (0.85 + 0.15 * pulso), "Anton", (1.0, 0.86, 0.35), a)
        # línea temporal: mueves -> roce
        gap = ms / 200 * 230
        ty = 1245
        col(ctx, CORAL, a); ctx.arc(140, ty, 16, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(5); col(ctx, INK, 0.5 * a); ctx.move_to(160, ty); ctx.line_to(160 + max(10, gap), ty); ctx.stroke()
        col(ctx, TEAL, a); ctx.arc(176 + gap, ty, 16, 0, 2 * math.pi); ctx.fill()
        text_c(ctx, "mueves", 140, ty + 52, 28, "DM Sans", INK, a, bold=True)
        text_c(ctx, "roce", 176 + gap, ty - 30, 28, "DM Sans", INK, a, bold=True)
        medidor(ctx, tm, a, y=1405)
    elif i == 4:
        k = back(lt / 0.6)
        text_c(ctx, "CON SOLO", W / 2, 330, 90, c=INK, a=a)
        text_c(ctx, "0,2 s", W / 2, 640, 300 * (0.7 + 0.3 * k), "Anton", CORAL, a)
        text_c(ctx, "DE RETRASO", W / 2, 780, 90, c=INK, a=a)
        y = para(ctx, "la predicción ya no encaja con el roce… y las cosquillas aumentan.", 900, 50, INK, a * smooth((lt - 0.8) / 0.6), maxw=860, bold=True)
        cerebro(ctx, 540, 1180, 0.6, glow=0.4 + 0.3 * math.sin(tm * 3), a=a)
        text_c(ctx, "?", 700, 1120, 90, c=TEAL, a=a * (0.6 + 0.4 * math.sin(tm * 5)))
        medidor(ctx, tm, a, y=1405)
    else:
        text_c(ctx, "PRUÉBALO", W / 2, 360, 150, c=CORAL, a=a)
        text_c(ctx, "AHORA MISMO", W / 2, 500, 110, c=INK, a=a)
        mano(ctx, 540, 900, 0.95, dedos=0.3 + 0.3 * math.sin(tm * 6))
        pluma(ctx, 530 + roce(tm) * 0.6, 860, -0.5, 0.9, c=TEAL)
        y = para(ctx, "¿Te haces cosquillas tú solo o no sientes nada? Cuéntalo en los comentarios.", 1220, 50, INK, a, maxw=860, bold=True)
        text_c(ctx, "↓", W / 2, 1440 + 14 * math.sin(tm * 4), 90, "DM Sans", CORAL, a, bold=True)
    # barra de progreso y marca
    col(ctx, INK, 0.12); rrect(ctx, 80, 1760, W - 160, 10, 5); ctx.fill()
    col(ctx, CORAL); rrect(ctx, 80, 1760, max(10, (W - 160) * tm / DUR), 10, 5); ctx.fill()
    text_c(ctx, "EN 30 SEGUNDOS", W / 2, 1840, 34, "DM Sans", INK, 0.6, bold=True)

def main():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if "--frames" in sys.argv:
        d = os.environ.get("FDIR", "."); os.makedirs(d, exist_ok=True)
        for s in sys.argv[sys.argv.index("--frames") + 1:]:
            frame(ctx, float(s)); surf.flush(); surf.write_to_png(f"{d}/f_{float(s):05.1f}.png")
        return
    OUT = sys.argv[1] if len(sys.argv) > 1 else "cosquillas.mp4"; WAV = OUT + ".wav"
    w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", WAV,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        frame(ctx, f / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait(); os.remove(WAV)

if __name__ == "__main__":
    main()
