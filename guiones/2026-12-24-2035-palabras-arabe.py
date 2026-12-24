"""En 30 Segundos — ¿De qué idioma vienen ALMOHADA, AZÚCAR y ACEITE? (idiomas/palabras, quiz de opción múltiple)
Programa propio: fichas de letras de madera que caen y se ordenan sobre un fondo turquesa con un mosaico
geométrico de estrellas de 8 puntas (geometría genérica), tres tarjetas de respuesta (A latín / B griego / C árabe)
con un reloj circular de cuenta atrás, dibujos de una almohada, terrones de azúcar y una aceitera con rama de olivo,
la ficha «AL» que se separa de la palabra, una línea del tiempo 711-1492 y un tarro que se llena de fichas,
y una trampa final (ALTO viene del latín).
Paleta turquesa profundo + terracota + crema + oro. Música original: punteo tipo cuerda pulsada (Karplus-Strong)
en La frigio dominante, compás 6/8 a 112 ppm y pandero sintetizado con ruido filtrado.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: DLE (RAE) «almohada»: del ár. hisp. almuẖádda; «aceite»: del ár. hisp. azzáyt; «azúcar»: del ár. hisp.
assúkkar; «alto»: del lat. altus. BBC Mundo/La Nación (28-01-2023): influencia del árabe desde 711 hasta 1492,
unos ocho siglos; los estudios hablan de entre 2.000 y 4.000 palabras; «al-» es el artículo árabe.
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "palabras.mp4"
WAV = OUT + ".wav"

BG0 = (0.03, 0.22, 0.25); BG1 = (0.02, 0.13, 0.16); TILE = (0.93, 0.82, 0.62); TILE_D = (0.70, 0.52, 0.32)
INK = (0.18, 0.10, 0.06); TERRA = (0.85, 0.38, 0.22); GOLD = (0.98, 0.78, 0.30); CREAM = (0.99, 0.95, 0.86)
TURQ = (0.35, 0.85, 0.80); RED = (0.95, 0.30, 0.28); OLIVE = (0.55, 0.65, 0.25)

ESC = [(0.0, 3.6), (3.6, 9.6), (9.6, 12.8), (12.8, 19.8), (19.8, 25.4), (25.4, 30.0), (30.0, 34.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ música original
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
rng = np.random.default_rng(2035)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(t0, m, amp, dur=1.4):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    p = max(2, int(SR / nota(m))); buf = rng.uniform(-1, 1, p); y = np.zeros(N)
    for i in range(N):
        y[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    out[s:s + N] += amp * y
def drum(t0, amp, low=True):
    s = int(t0 * SR); N = min(n - s, int(0.25 * SR))
    if N <= 0: return
    tt = np.arange(N) / SR
    if low: y = np.sin(2 * np.pi * (90 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
    else:
        y = rng.standard_normal(N); y = np.convolve(y, [1, -1], "same") * np.exp(-tt * 35) * 0.6
    out[s:s + N] += amp * y
# La frigio dominante: A Bb C# D E F G
SC = [57, 58, 61, 62, 64, 65, 67, 69, 70, 73, 74, 76]
EIGHTH = 60 / 112 / 2
mel = [0, 2, 3, 4, 3, 2, 1, 0, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1]
for b in range(int(DUR / EIGHTH)):
    tb = b * EIGHTH
    if tb > DUR - 1.2: break
    pos = b % 6
    if pos == 0: drum(tb, 0.55, True); pluck(tb, 45, 0.30, 1.6)
    if pos == 3: drum(tb, 0.30, True)
    if pos in (2, 5): drum(tb, 0.20, False)
    if pos in (0, 2, 3, 5) or tb > 12.8:
        k = mel[b % len(mel)] + (2 if 19.8 < tb < 25.4 else 0)
        pluck(tb, SC[min(k, len(SC) - 1)] + (0 if tb < 9.6 else 12 * (b % 12 == 0)), 0.16)
pluck(9.65, 69, 0.4, 2.0); pluck(9.65, 73, 0.3, 2.0); pluck(9.65, 76, 0.3, 2.0)  # acorde de la respuesta
pluck(30.05, 57, 0.4, 3.0); pluck(30.05, 61, 0.3, 3.0); pluck(30.05, 64, 0.3, 3.0)
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.03)
out = out / np.max(np.abs(out)) * 0.8
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def text(s, x, y, size, font="Anton", col=CREAM, a=1.0, bold=False, maxw=900, shadow=True):
    if a <= 0: return
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0]
    if shadow:
        ctx.move_to(xx + 4, y + 5); ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.show_text(s)
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def rrect(x, y, w, h, r):
    ctx.new_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path()

def star8(cx, cy, r):
    ctx.new_path()
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.62; an = i * math.pi / 8 + math.pi / 8
        (ctx.move_to if i == 0 else ctx.line_to)(cx + rr * math.cos(an), cy + rr * math.sin(an))
    ctx.close_path()

def background(tm, warm=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *[lerp(a, b, warm) for a, b in zip(BG0, (0.30, 0.14, 0.10))])
    g.add_color_stop_rgb(1, *BG1); ctx.set_source(g); ctx.paint()
    off = (tm * 8) % 180
    ctx.set_line_width(2)
    for gy in range(-1, 12):
        for gx in range(-1, 7):
            cx = gx * 180 + (90 if gy % 2 else 0); cy = gy * 180 + off
            star8(cx, cy, 62); ctx.set_source_rgba(*TURQ, 0.07); ctx.stroke()
            ctx.arc(cx, cy, 14, 0, 6.29); ctx.set_source_rgba(*GOLD, 0.06); ctx.fill()

def tile(ch, x, y, s, a=1.0, hl=None, rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(-s / 2 + 5, -s / 2 + 8, s, s, s * 0.14); ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.fill()
    rrect(-s / 2, -s / 2, s, s, s * 0.14)
    g = cairo.LinearGradient(0, -s / 2, 0, s / 2)
    base = hl if hl else TILE
    g.add_color_stop_rgba(0, *[min(1, c + 0.06) for c in base], a); g.add_color_stop_rgba(1, *[c * 0.85 for c in base], a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*TILE_D, a); ctx.set_line_width(3); ctx.stroke()
    ctx.select_font_face("Anton"); ctx.set_font_size(s * 0.62); ex = ctx.text_extents(ch)
    ctx.move_to(-ex[4] / 2 - ex[0], s * 0.22); ctx.set_source_rgba(*INK, a); ctx.show_text(ch)
    ctx.restore(); ctx.new_path()

def word(wd, cx, y, s, a=1.0, prog=1.0, tm=0, hl_n=0, hl=None, gap=6, split=0.0):
    n_ = len(wd); total = n_ * s + (n_ - 1) * gap + split
    x0 = cx - total / 2 + s / 2
    for i, ch in enumerate(wd):
        k = ease((prog * (n_ + 3) - i) / 3)
        if k <= 0: continue
        dx = split if i >= hl_n and hl_n else 0
        tile(ch, x0 + i * (s + gap) + dx, y - (1 - k) * 160, s, a * k, hl if i < hl_n else None,
             0.05 * math.sin(tm * 2 + i) * (1 - k))

# --- dibujos de objetos
def pillow(cx, cy, sc, a):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    ctx.new_path(); ctx.move_to(-150, -70)
    ctx.curve_to(-60, -95, 60, -95, 150, -70); ctx.curve_to(170, 0, 170, 0, 150, 70)
    ctx.curve_to(60, 95, -60, 95, -150, 70); ctx.curve_to(-170, 0, -170, 0, -150, -70); ctx.close_path()
    ctx.set_source_rgba(*CREAM, a); ctx.fill_preserve(); ctx.set_source_rgba(*TERRA, a); ctx.set_line_width(5); ctx.stroke()
    for k in (-1, 1):
        ctx.move_to(k * 60, -40); ctx.curve_to(k * 20, -10, k * 20, 10, k * 60, 40)
        ctx.set_source_rgba(*TILE_D, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def sugar(cx, cy, sc, a):
    for i, (dx, dy) in enumerate([(-70, 20), (40, 20), (-15, -70)]):
        x, y = cx + dx * sc, cy + dy * sc; s = 95 * sc
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + s, y); ctx.line_to(x + s, y + s); ctx.line_to(x, y + s); ctx.close_path()
        ctx.set_source_rgba(*CREAM, a); ctx.fill()
        ctx.move_to(x, y); ctx.line_to(x + s * 0.3, y - s * 0.3); ctx.line_to(x + s * 1.3, y - s * 0.3); ctx.line_to(x + s, y); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
        ctx.move_to(x + s, y); ctx.line_to(x + s * 1.3, y - s * 0.3); ctx.line_to(x + s * 1.3, y + s * 0.7); ctx.line_to(x + s, y + s); ctx.close_path()
        ctx.set_source_rgba(0.82, 0.80, 0.76, a); ctx.fill()
        for j in range(6):
            ctx.arc(x + ((j * 37 + i * 11) % 80 + 8) * sc, y + ((j * 53 + i * 7) % 80 + 8) * sc, 3 * sc, 0, 6.29)
            ctx.set_source_rgba(0.75, 0.72, 0.68, a); ctx.fill()

def oil(cx, cy, sc, a, tm):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    ctx.new_path(); ctx.move_to(-22, -150); ctx.line_to(22, -150); ctx.line_to(22, -90)
    ctx.curve_to(80, -60, 80, 120, 60, 130); ctx.line_to(-60, 130); ctx.curve_to(-80, 120, -80, -60, -22, -90); ctx.close_path()
    g = cairo.LinearGradient(0, -40, 0, 130); g.add_color_stop_rgba(0, 0.85, 0.80, 0.30, a); g.add_color_stop_rgba(1, 0.60, 0.55, 0.12, a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*CREAM, a); ctx.set_line_width(5); ctx.stroke()
    rrect(-28, -180, 56, 32, 8); ctx.set_source_rgba(*TERRA, a); ctx.fill()
    ctx.move_to(40, -60); ctx.curve_to(70, -40, 50, 0, 30, -10); ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.set_line_width(6); ctx.stroke()
    # rama de olivo
    ctx.move_to(70, 140); ctx.curve_to(120, 100, 150, 60, 190, 20); ctx.set_source_rgba(*OLIVE, a); ctx.set_line_width(5); ctx.stroke()
    for k in range(5):
        px = lerp(80, 185, k / 4); py = lerp(132, 26, k / 4); an = -0.8 + (k % 2) * 1.6 + 0.08 * math.sin(tm * 2 + k)
        ctx.save(); ctx.translate(px, py); ctx.rotate(an); ctx.scale(1, 0.38)
        ctx.arc(22, 0, 24, 0, 6.29); ctx.restore(); ctx.set_source_rgba(*OLIVE, a); ctx.fill()
    ctx.arc(150, 95, 13, 0, 6.29); ctx.set_source_rgba(0.25, 0.30, 0.10, a); ctx.fill()
    ctx.restore()

def card(letter, label, cx, cy, w, h, a, state=0.0, wrong=0.0):
    if a <= 0: return
    col = tuple(lerp(c1, c2, state) for c1, c2 in zip((0.07, 0.30, 0.33), GOLD))
    rrect(cx - w / 2 + 6, cy - h / 2 + 8, w, h, 26); ctx.set_source_rgba(0, 0, 0, 0.3 * a); ctx.fill()
    rrect(cx - w / 2, cy - h / 2, w, h, 26); ctx.set_source_rgba(*col, a * (1 - 0.6 * wrong)); ctx.fill_preserve()
    ctx.set_source_rgba(*(INK if state > 0.5 else TURQ), a * (1 - 0.5 * wrong)); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(cx - w / 2 + 75, cy, 48, 0, 6.29); ctx.set_source_rgba(*(TERRA if state > 0.5 else TURQ), a * (1 - 0.5 * wrong)); ctx.fill()
    text(letter, cx - w / 2 + 75, cy + 26, 70, col=CREAM if state > 0.5 else BG1, a=a * (1 - 0.5 * wrong), shadow=False)
    text(label, cx + 50, cy + 32, 92, col=INK if state > 0.5 else CREAM, a=a * (1 - 0.6 * wrong), maxw=w - 200, shadow=False)
    if wrong > 0:
        ctx.set_source_rgba(*RED, wrong * a); ctx.set_line_width(9)
        ctx.move_to(cx - w / 2 + 160, cy); ctx.line_to(cx - w / 2 + 160 + (w - 220) * wrong, cy); ctx.stroke()

TILES_RAIN = np.random.default_rng(3).uniform(0, 1, (60, 3))
ABC = "ABCDEFGHIJLMNOPRSTUZ"

def frame(tm):
    si = next((i for i, (a, b) in enumerate(ESC) if a <= tm < b), len(ESC) - 1)
    a0, b0 = ESC[si]; lt = tm - a0; last = si == len(ESC) - 1
    fo = 1 if last else 1 - smooth((tm - (b0 - 0.3)) / 0.3)
    fa = (1 if si == 0 else ease(lt / 0.4)) * fo

    if si == 0:  # gancho: ya legible desde el primer fotograma
        background(tm)
        text("ESTAS 3 PALABRAS VIENEN", 540, 300, 80, a=fo)
        text("DEL MISMO IDIOMA", 540, 395, 80, col=GOLD, a=fo)
        for k, (wd, y) in enumerate([("ALMOHADA", 640), ("AZÚCAR", 840), ("ACEITE", 1040)]):
            word(wd, 540, y + 6 * math.sin(tm * 2.2 + k), 104, fo, 1.0, tm)
        text("¿SABES CUÁL?", 540, 1320, 140, col=TERRA, a=fo * (0.85 + 0.15 * math.sin(tm * 4)))
    elif si == 1:  # quiz: tres opciones + cuenta atrás
        background(tm)
        text("¿DE QUÉ IDIOMA VIENEN?", 540, 290, 90, a=fa)
        # palabras pequeñas con dibujos
        objs = [(pillow, 210, 520, 0.72), (sugar, 520, 520, 0.85), (oil, 830, 520, 0.72)]
        for k, (fn, x, y, sc) in enumerate(objs):
            g = back((lt - 0.2 - k * 0.3) / 0.5) * fo
            if g <= 0: continue
            if fn is oil: oil(x - 20, y - 10, sc * g, fo, tm)
            elif fn is sugar: sugar(x - 60 * g, y - 30, sc * g, fo)
            else: pillow(x, y, sc * g, fo)
        for k, wd in enumerate(["ALMOHADA", "AZÚCAR", "ACEITE"]):
            text(wd, [210, 520, 830][k], 690, 50, "DM Sans", GOLD, ease((lt - 0.5 - k * 0.3) / 0.4) * fo, True, 290)
        opts = [("A", "LATÍN"), ("B", "GRIEGO"), ("C", "ÁRABE")]
        for k, (l, lab) in enumerate(opts):
            g = ease((lt - 1.2 - k * 0.25) / 0.45)
            card(l, lab, 540 + (1 - g) * 700, 860 + k * 170, 760, 140, g * fo)
        # reloj de cuenta atrás (5 s)
        rem = clamp(1 - (lt - 1.0) / 4.8); secs = int(math.ceil(rem * 5))
        cx, cy, R = 540, 1400, 80
        ctx.arc(cx, cy, R, 0, 6.29); ctx.set_source_rgba(0, 0, 0, 0.3 * fa); ctx.fill()
        ctx.new_path(); ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rem)
        ctx.set_source_rgba(*GOLD, fa); ctx.set_line_width(14); ctx.set_line_cap(1); ctx.stroke()
        text(str(max(secs, 0)), cx, cy + 34, 96, a=fa, shadow=False)
    elif si == 2:  # respuesta
        background(tm, 0.25 * ease(lt / 0.8))
        text("RESPUESTA", 540, 330, 80, col=TURQ, a=fa)
        card("A", "LATÍN", 540, 760, 760, 140, fo, 0, ease((lt - 0.1) / 0.4))
        card("B", "GRIEGO", 540, 930, 760, 140, fo, 0, ease((lt - 0.25) / 0.4))
        sc = 1 + 0.08 * back((lt - 0.3) / 0.5)
        ctx.save(); ctx.translate(540, 1100); ctx.scale(sc, sc)
        card("C", "ÁRABE", 0, 0, 760, 140, fo, ease((lt - 0.2) / 0.4)); ctx.restore()
        text("todas vienen del árabe hispánico", 540, 1340, 54, "DM Sans", CREAM, fo * ease((lt - 0.9) / 0.5), True)
        # estrellas que se abren suave
        for k in range(8):
            an = k * math.pi / 4 + tm * 0.3; r = 470 * ease((lt - 0.3) / 1.2)
            star8(540 + r * math.cos(an), 1100 + r * 0.55 * math.sin(an), 22)
            ctx.set_source_rgba(*GOLD, 0.7 * fo * (1 - ease((lt - 1.5) / 1.5))); ctx.fill()
    elif si == 3:  # la pista escondida: el artículo AL-
        background(tm)
        text("LA PISTA ESTÁ AL PRINCIPIO", 540, 280, 76, col=GOLD, a=fa)
        text("«al-» significa «el» en árabe", 540, 355, 52, "DM Sans", CREAM, fa, True)
        sp = 60 * ease((lt - 0.8) / 0.6)
        word("ALMOHADA", 540, 560, 96, fa, ease(lt / 0.8), tm, 2, TERRA, split=sp)
        text("al-mujádda  →  «la almohadilla»", 540, 700, 50, "DM Sans", TURQ, fa * ease((lt - 1.3) / 0.5), True)
        # aceite y azúcar: el artículo va disfrazado
        g2 = ease((lt - 1.8) / 0.5)
        text("A VECES SE DISFRAZA", 540, 860, 80, col=CREAM, a=fa * g2)
        sp2 = 40 * ease((lt - 2.6) / 0.6)
        word("AZÚCAR", 400, 1030, 86, fa * g2, ease((lt - 2.0) / 0.8), tm, 2, TERRA, split=sp2)
        text("as-súkkar", 400, 1150, 54, "DM Sans", TURQ, fa * ease((lt - 3.0) / 0.5), True)
        sugar(820, 990, 0.6, fa * ease((lt - 2.4) / 0.5))
        word("ACEITE", 400, 1290, 86, fa * ease((lt - 3.2) / 0.5), ease((lt - 3.2) / 0.8), tm, 2, TERRA, split=40 * ease((lt - 3.8) / 0.6))
        text("az-záyt", 400, 1410, 54, "DM Sans", TURQ, fa * ease((lt - 4.2) / 0.5), True)
        oil(850, 1300, 0.55, fa * ease((lt - 3.6) / 0.5), tm)
    elif si == 4:  # por qué: ocho siglos + tarro de fichas
        background(tm, 0.15)
        text("¿POR QUÉ TANTAS?", 540, 280, 104, col=CREAM, a=fa)
        x0, x1, y = 130, 950, 520
        prog = ease((lt - 0.4) / 1.8)
        ctx.set_source_rgba(*CREAM, 0.3 * fa); ctx.set_line_width(8); ctx.set_line_cap(1)
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
        ctx.set_source_rgba(*GOLD, fa); ctx.move_to(x0, y); ctx.line_to(lerp(x0, x1, prog), y); ctx.stroke()
        for xx, lab in ((x0, "711"), (x1, "1492")):
            vis = fa if xx == x0 else fa * ease((lt - 2.0) / 0.4)
            ctx.arc(xx, y, 16, 0, 6.29); ctx.set_source_rgba(*TERRA, vis); ctx.fill()
            text(lab, xx, y + 90, 70, col=GOLD, a=vis)
        text("unos 8 SIGLOS de al-Ándalus", 540, 450, 54, "DM Sans", CREAM, fa * ease((lt - 1.0) / 0.5), True)
        # tarro que se llena de fichas
        jx, jtop, jbot, jw = 540, 820, 1330, 420
        fill = ease((lt - 1.6) / 3.2)
        ctx.save(); rrect(jx - jw / 2, jtop, jw, jbot - jtop, 50); ctx.clip()
        for i, (u, v, r) in enumerate(TILES_RAIN):
            row = i // 6; col = i % 6
            tx = jx - jw / 2 + 45 + col * 66 + (row % 2) * 20
            ty_final = jbot - 40 - row * 62
            start = 1.6 + i * 0.05
            k = ease((lt - start) / 0.6)
            if k <= 0: continue
            tile(ABC[(i * 7) % len(ABC)], tx, lerp(jtop - 120, ty_final, k), 58, fa, None, (r - 0.5) * 0.6)
        ctx.restore()
        rrect(jx - jw / 2, jtop, jw, jbot - jtop, 50); ctx.set_source_rgba(*TURQ, 0.8 * fa); ctx.set_line_width(7); ctx.stroke()
        rrect(jx - jw / 2 - 20, jtop - 40, jw + 40, 44, 14); ctx.set_source_rgba(*TERRA, fa); ctx.fill()
        cnt = int(lerp(0, 4000, fill) / 100) * 100
        text("ENTRE 2.000 Y 4.000", 540, 1450, 92, col=GOLD, a=fa * ease((lt - 3.6) / 0.5))
        text("palabras, según los estudios", 540, 1515, 46, "DM Sans", CREAM, fa * ease((lt - 3.9) / 0.5), True)
    elif si == 5:  # trampa: ALTO
        background(tm)
        text("¡CUIDADO CON LA TRAMPA!", 540, 290, 84, col=TERRA, a=fa)
        text("no todo lo que empieza por «al-» es árabe", 540, 365, 46, "DM Sans", CREAM, fa, True)
        shake = 6 * math.sin(tm * 20) * (1 - ease((lt - 1.3) / 0.4)) * ease((lt - 0.9) / 0.2)
        word("ALTO", 540 + shake, 640, 140, fa, ease(lt / 0.7), tm, 2, (0.75, 0.75, 0.75))
        g = ease((lt - 1.4) / 0.5)
        card("A", "ÁRABE", 540, 900, 700, 130, fa * g, 0, ease((lt - 2.0) / 0.4))
        card("B", "LATÍN: ALTUS", 540, 1070, 700, 130, fa * ease((lt - 2.4) / 0.5), ease((lt - 2.6) / 0.4))
        text("ALTO viene del latín «altus»", 540, 1300, 62, col=CREAM, a=fa * ease((lt - 3.0) / 0.5))
    else:  # cierre: reto para comentar
        background(tm, 0.1)
        text("TU TURNO", 540, 360, 160, col=GOLD, a=fa * back(lt / 0.6))
        word("AL", 540, 620, 150, fa, ease((lt - 0.2) / 0.6), tm, 2, TERRA)
        for k in range(4):
            tile("?", 330 + k * 140, 820, 110, fa * ease((lt - 0.6 - k * 0.15) / 0.4),
                 None, 0.08 * math.sin(tm * 3 + k))
        text("Escribe otra palabra árabe", 540, 1060, 70, col=CREAM, a=fa * ease((lt - 1.2) / 0.5))
        text("que empiece por AL-", 540, 1150, 70, col=CREAM, a=fa * ease((lt - 1.4) / 0.5))
        text("y comprobamos si es verdad", 540, 1240, 50, "DM Sans", TURQ, fa * ease((lt - 1.8) / 0.5), True)

    # marca: fila de fichas que se van girando como barra de progreso
    p = tm / DUR; N = 12
    for i in range(N):
        x = 155 + i * 70; on = p * N > i
        rrect(x - 26, 1730, 52, 52, 8)
        ctx.set_source_rgba(*(GOLD if on else TURQ), 0.9 if on else 0.25); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1850, 34, "DM Sans", CREAM, 0.85, True, shadow=False)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--frames":
        import os; d = os.environ.get("FDIR", ".")
        for s in sys.argv[2:]:
            frame(float(s)); surf.flush(); surf.write_to_png(f"{d}/f_{s}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(i / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
