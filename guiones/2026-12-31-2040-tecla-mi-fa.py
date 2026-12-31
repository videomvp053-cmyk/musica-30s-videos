"""¿Por qué no hay tecla negra entre MI y FA?  — En 30 Segundos
Diseño: «piano roll». Un teclado de una octava (DO a DO) sube de golpe y las notas
caen sobre él como barras de luz; lo que se ve es lo que suena.
Escenas: pregunta A/B con cuenta atrás mientras suena una melodía · respuesta
(entre MI y FA no hay nota) · escalera de 12 semitonos (tono = 2 pasos, semitono = 1)
· escala de DO = T T S T T T S, 7 blancas + 5 negras = 12 · giro: solo las negras =
pentatónica · segundo giro: en tiempos de Mozart muchos teclados iban al revés
(teclas que giran, timbre de clave) · CTA de una palabra · el teclado cae (bucle).
Uso: python3 guiones/2026-12-31-2040-tecla-mi-fa.py videos/2026-12-31-tecla-mi-fa.mp4
"""
import sys, math, subprocess, wave, os
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 32.0
OUT = sys.argv[1]
WAV = OUT + ".wav"

# ---------- paleta: grafito, lima y rosa ----------
BG = (0.075, 0.075, 0.085)
BG2 = (0.13, 0.12, 0.15)
LIME = (0.78, 0.96, 0.20)
PINK = (1.00, 0.31, 0.60)
CYAN = (0.36, 0.86, 0.95)
IVORY = (0.97, 0.95, 0.90)
EBONY = (0.10, 0.09, 0.10)
GREY = (0.55, 0.55, 0.60)
WOOD = (0.42, 0.26, 0.16)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def win(t, a, b, fi=0.35, fo=0.35):
    if t < a or t > b: return 0.0
    return clamp((t - a) / fi) * clamp((b - t) / fo)
def mix(c1, c2, k): return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))

# ---------- teclado (zona segura x 75-900) ----------
KX, KW = 80, 102          # x inicial y ancho de tecla blanca
KY, KH = 1065, 400        # arriba y alto de las blancas
LANE = 700                # donde empiezan los carriles
BW, BH = 64, 250          # teclas negras
WHITE_S = [0, 2, 4, 5, 7, 9, 11, 12]
BLACK_S = {1: 0, 3: 1, 6: 3, 8: 4, 10: 5}   # semitono -> índice de la blanca de su izquierda
NAMES = ["DO", "RE", "MI", "FA", "SOL", "LA", "SI", "DO"]
CX = KX + 4 * KW          # centro del teclado (488)

def key_x(s):
    """Centro x y si es negra, para un semitono 0..12."""
    if s in WHITE_S:
        i = WHITE_S.index(s); return KX + i * KW + KW / 2, False
    i = BLACK_S[s]; return KX + (i + 1) * KW, True

# ---------- notas (lo que suena = lo que cae) ----------
EV = []   # (inicio, semitono, duración, timbre)
mel1 = [0, 4, 7, 12, 11, 7, 4, 2, 5, 9, 7, 4, 2, 4, 0, 0]
for k, s in enumerate(mel1):
    EV.append((0.15 + k * 0.375, s, 0.33, "p"))
for k in range(13):                                   # escalera cromática
    EV.append((7.7 + k * 0.42, k, 0.38, "p"))
for k, s in enumerate([0, 2, 4, 5, 7, 9, 11, 12]):     # escala de DO
    EV.append((13.9 + k * 0.55, s, 0.5, "p"))
pent = [6, 8, 10, 8, 6, 3, 1, 3, 6, 10, 8]            # solo negras
for k, s in enumerate(pent):
    EV.append((19.7 + k * 0.4, s, 0.36, "p"))
for k, s in enumerate([0, 4, 7, 12, 7, 4, 0]):         # clave, teclado al revés
    EV.append((25.0 + k * 0.42, s, 0.38, "h"))
for k, s in enumerate([0, 4, 7, 12]):
    EV.append((29.2 + k * 0.375, s, 0.33, "p"))

# ---------- audio ----------
SR = 44100
n = int(SR * DUR); tt = np.arange(n) / SR
audio = np.zeros(n)
def freq(s): return 261.63 * 2 ** (s / 12)

def add_note(t0, f, dur, kind, vol=0.32):
    L = int(SR * (dur + 1.4)); i0 = int(t0 * SR)
    if i0 >= n: return
    L = min(L, n - i0); t = np.arange(L) / SR
    y = np.zeros(L)
    if kind == "p":   # piano: armónicos que se apagan antes cuanto más agudos
        for k in range(1, 8):
            y += np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * (1 / k ** 1.4) * np.exp(-t * (1.2 + 0.9 * k))
        rel = np.where(t > dur, np.exp(-(t - dur) * 6), 1.0)
    else:             # clave: punteado brillante y seco
        for k in range(1, 14):
            y += np.sin(2 * np.pi * f * k * t) * (1 / k ** 0.9) * np.exp(-t * (3.0 + 0.6 * k))
        rel = np.where(t > dur, np.exp(-(t - dur) * 9), 1.0)
    y *= np.minimum(1, t / 0.004) * rel
    audio[i0:i0 + L] += y * vol

for (t0, s, d, kind) in EV:
    add_note(t0, freq(s), d, kind)

# bajo suave por secciones (raíz)
def pad(a, b, s, vol=0.10):
    i0, i1 = int(a * SR), min(n, int(b * SR)); t = np.arange(i1 - i0) / SR
    f = freq(s) / 4
    y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t)) * vol
    env = np.minimum(1, t / 0.3) * np.minimum(1, (b - a - t) / 0.4)
    audio[i0:i1] += y * env
pad(0, 3.1, 0); pad(3.1, 6.2, 5); pad(7.6, 13.3, 0, 0.07); pad(13.8, 19.2, 0)
pad(19.5, 24.4, 6); pad(24.8, 28.2, 0, 0.06); pad(28.6, 32, 0)

def golpe(t0, vol=0.7):   # el teclado aterriza
    i0 = int(t0 * SR); L = min(int(0.35 * SR), n - i0); t = np.arange(L) / SR
    f = 110 * np.exp(-t * 9) + 38
    audio[i0:i0 + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * vol
golpe(0.42); golpe(31.75, 0.5)
for k in range(5):        # tics de la cuenta atrás
    i0 = int((1.2 + k) * SR); L = int(0.03 * SR); t = np.arange(L) / SR
    audio[i0:i0 + L] += np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 160) * 0.25
def campana(t0):
    i0 = int(t0 * SR); L = int(1.5 * SR); t = np.arange(L) / SR
    audio[i0:i0 + L] += (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 3.5) * 0.22
campana(6.3)
# barrido suave al girar las teclas
i0 = int(24.5 * SR); L = int(0.6 * SR); t = np.arange(L) / SR
audio[i0:i0 + L] += np.random.default_rng(3).normal(0, 1, L) * np.sin(np.pi * t / 0.6) * 0.05

fade = np.minimum(1, tt / 0.03) * np.minimum(1, (DUR - tt) / 0.5)
audio = audio * fade
audio = audio / np.max(np.abs(audio)) * 0.88
wf = wave.open(WAV, "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
wf.writeframes((audio * 32767).astype("<i2").tobytes()); wf.close()

# ---------- dibujo ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)

def font(name, size, bold=False):
    ctx.select_font_face(name, 0, 1 if bold else 0); ctx.set_font_size(size)

def text(s, x, y, size, col, a=1.0, fnt="Anton", bold=False, align="c", maxw=800):
    font(fnt, size, bold); ex = ctx.text_extents(s)
    while maxw and ex[4] > maxw and size > 16:
        size -= 2; font(fnt, size, bold); ex = ctx.text_extents(s)
    if align == "c": x0 = x - ex[4] / 2 - ex[0]
    elif align == "r": x0 = x - ex[4] - ex[0]
    else: x0 = x - ex[0]
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()
    return ex[4]

def rrect(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def pill(s, x, y, size, fg, bgc, a=1.0, fnt="DM Sans", bold=True, pad=24, outline=None):
    font(fnt, size, bold); ex = ctx.text_extents(s)
    w = ex[4] + 2 * pad; h = size * 1.6
    rrect(x - w / 2, y - h / 2, w, h, h / 2)
    if outline:
        ctx.set_source_rgba(*outline, a); ctx.set_line_width(4); ctx.stroke()
    else:
        ctx.set_source_rgba(*bgc, a); ctx.fill()
    text(s, x, y + size * 0.36, size, fg, a, fnt, bold, maxw=None)
    return w

def background(t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *BG); g.add_color_stop_rgb(1, *BG2)
    ctx.set_source(g); ctx.paint()
    # carriles del piano roll (uno por semitono)
    for s in range(13):
        x, blk = key_x(s)
        ctx.set_source_rgba(1, 1, 1, 0.035 if blk else 0.06)
        ctx.rectangle(x - (BW / 2 if blk else 1), LANE, BW if blk else 2, KY - LANE); ctx.fill()
    # líneas de compás que bajan
    for k in range(8):
        y = LANE + ((t * 160 + k * 70) % (KY - LANE))
        if y < KY:
            ctx.set_source_rgba(1, 1, 1, 0.05); ctx.rectangle(KX, y, 8 * KW, 2); ctx.fill()

FALL = 620.0   # px/s

def note_bars(t, dy, only=None):
    for (t0, s, d, kind) in EV:
        if t < t0 - 0.85 or t > t0 + d: continue
        if only and not only(t0): continue
        x, blk = key_x(s)
        w = BW - 10 if blk else KW - 18
        hgt = d * FALL
        bottom = KY + dy - (t0 - t) * FALL
        top = bottom - hgt
        bottom = min(bottom, KY + dy)
        if bottom - top < 2: continue
        top = max(top, LANE)
        if bottom - top < 2: continue
        col = PINK if blk else LIME
        if kind == "h": col = CYAN
        rrect(x - w / 2, top, w, bottom - top, 10)
        ctx.set_source_rgba(*col, 0.92); ctx.fill()
        # brillo al tocar
        if t >= t0:
            g = cairo.RadialGradient(x, KY + dy, 0, x, KY + dy, 90)
            g.add_color_stop_rgba(0, *col, 0.55); g.add_color_stop_rgba(1, *col, 0)
            ctx.set_source(g); ctx.rectangle(x - 90, KY + dy - 90, 180, 120); ctx.fill()

def pressed(t, s):
    for (t0, ss, d, kind) in EV:
        if ss == s and t0 <= t <= t0 + d: return True
    return False

def keyboard(t, dy, flip=0.0, glow_black=0.0, label_a=0.0):
    # mueble de madera
    rrect(KX - 22, KY + dy - 46, 8 * KW + 44, KH + 76, 18); ctx.set_source_rgb(*WOOD); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.rectangle(KX - 22, KY + dy - 10, 8 * KW + 44, 10); ctx.fill()
    # blancas
    for i, s in enumerate(WHITE_S):
        p = clamp(flip * 1.6 - i * 0.075) if flip > 0 else 0.0
        sx = abs(math.cos(math.pi * p))
        colw = IVORY if p < 0.5 else EBONY
        x0 = KX + i * KW
        dep = 8 if pressed(t, s) else 0
        if pressed(t, s): colw = mix(colw, LIME if p < 0.5 else CYAN, 0.45)
        w = (KW - 6) * max(sx, 0.04)
        rrect(x0 + KW / 2 - w / 2, KY + dy + dep, w, KH - dep, 10)
        ctx.set_source_rgb(*colw); ctx.fill()
        if label_a > 0 and sx > 0.6:
            text(NAMES[i], x0 + KW / 2, KY + dy + KH - 34, 34, EBONY if p < 0.5 else IVORY, label_a, "DM Sans", True, maxw=90)
    # negras
    for s, i in BLACK_S.items():
        p = clamp(flip * 1.6 - (i + 0.5) * 0.075) if flip > 0 else 0.0
        sx = abs(math.cos(math.pi * p))
        colb = EBONY if p < 0.5 else IVORY
        x = KX + (i + 1) * KW
        if pressed(t, s): colb = mix(colb, PINK, 0.6)
        w = BW * max(sx, 0.04)
        dep = 6 if pressed(t, s) else 0
        rrect(x - w / 2, KY + dy - 4 + dep, w, BH - dep, 8)
        ctx.set_source_rgb(*colb); ctx.fill()
        if glow_black > 0:
            rrect(x - w / 2 - 6, KY + dy - 10, w + 12, BH + 12, 12)
            ctx.set_source_rgba(*PINK, glow_black); ctx.set_line_width(5); ctx.stroke()

def countdown(t):
    if not (1.0 <= t < 6.3): return
    k = 5 - int(t - 1.2) if t >= 1.2 else 5
    k = max(1, min(5, k))
    frac = (t - 1.2) % 1.0 if t >= 1.2 else 0
    x, y, r = 800, 615, 52
    ctx.set_source_rgba(1, 1, 1, 0.12); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(9); ctx.set_source_rgba(*LIME, 1)
    ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - frac)); ctx.stroke()
    text(str(k), x, y + 24, 64, IVORY, 1, "Anton", maxw=None)
    text("¿TÚ QUÉ DICES?", 560, 628, 40, IVORY, 0.9, "DM Sans", True, maxw=None)

def gap_mark(t, dy, a):
    """Recuadro con «?» en el hueco entre MI y FA."""
    if a <= 0: return
    x = KX + 3 * KW
    pul = 0.5 + 0.5 * math.sin(t * 6)
    rrect(x - BW / 2 - 6, KY + dy - 10, BW + 12, BH + 12, 12)
    ctx.set_dash([14, 10]); ctx.set_line_width(5)
    ctx.set_source_rgba(*PINK, a * (0.6 + 0.4 * pul)); ctx.stroke(); ctx.set_dash([])
    text("?", x, KY + dy + 150, 92, PINK, a, "Anton", maxw=None)

def header(lines, y0, a, sizes, cols, lh=1.12):
    y = y0
    for ln, sz, c in zip(lines, sizes, cols):
        text(ln, CX, y, sz, c, a); y += sz * lh

def frame(t):
    background(t)
    # entrada y salida del teclado
    dy = (1 - back(t / 0.5)) * 520 if t < 0.5 else 0.0
    if t > 31.4: dy = ease((t - 31.4) / 0.6) ** 2 * 700
    flip = 0.0
    if 24.5 <= t < 28.3: flip = clamp((t - 24.5) / 0.9)
    elif t >= 28.3: flip = 1 - clamp((t - 28.3) / 0.9)
    glow = win(t, 19.3, 24.5, 0.4, 0.4)

    # ---------- escalera cromática ----------
    a_st = win(t, 7.55, 13.5, 0.3, 0.4)
    if a_st > 0:
        for k in range(13):
            t0 = 7.7 + k * 0.42
            g = ease((t - t0) / 0.25)
            if g <= 0: continue
            x, blk = key_x(k)
            h = (k + 1) * 30 * g
            w = BW - 14 if blk else KW - 30
            rrect(x - w / 2, KY - 18 - h, w, h, 8)
            ctx.set_source_rgba(*(PINK if blk else LIME), 0.85 * a_st); ctx.fill()
        # anotaciones
        a1 = win(t, 9.9, 13.5, 0.3, 0.4) * a_st
        if a1 > 0:
            x0, _ = key_x(0); x2, _ = key_x(2)
            ctx.set_source_rgba(*IVORY, a1); ctx.set_line_width(4)
            ctx.move_to(x0, 600); ctx.line_to(x0, 585); ctx.line_to(x2, 585); ctx.line_to(x2, 600); ctx.stroke()
            text("TONO", (x0 + x2) / 2, 560, 44, LIME, a1, maxw=None)
            text("2 pasos", (x0 + x2) / 2, 640, 32, IVORY, a1, "DM Sans", True, maxw=None)
        a2 = win(t, 10.9, 13.5, 0.3, 0.4) * a_st
        if a2 > 0:
            x4, _ = key_x(4); x5, _ = key_x(5)
            ctx.set_source_rgba(*PINK, a2); ctx.set_line_width(4)
            ctx.move_to(x4, 760); ctx.line_to(x4, 745); ctx.line_to(x5, 745); ctx.line_to(x5, 760); ctx.stroke()
            text("SEMITONO", (x4 + x5) / 2, 720, 44, PINK, a2, maxw=None)
            text("1 paso: no cabe nada", (x4 + x5) / 2 + 40, 800, 30, IVORY, a2, "DM Sans", True, maxw=None)

    # ---------- barras que caen ----------
    only = lambda t0: not (7.6 <= t0 < 13.5)
    note_bars(t, dy, only)

    keyboard(t, dy, flip, glow, label_a=win(t, 6.2, 19.3, 0.4, 0.4))
    gap_mark(t, dy, win(t, 0.6, 7.4, 0.3, 0.4))

    # ---------- escala de DO: T T S T T T S ----------
    a_sc = win(t, 13.7, 19.2, 0.3, 0.4)
    if a_sc > 0:
        steps = ["T", "T", "S", "T", "T", "T", "S"]
        for i, st in enumerate(steps):
            g = ease((t - (13.9 + (i + 1) * 0.55)) / 0.25)
            if g <= 0: continue
            x = KX + (i + 1) * KW
            yb = KY - 70 - (1 - g) * 30
            col = PINK if st == "S" else LIME
            rrect(x - 32, yb - 32, 64, 64, 32); ctx.set_source_rgba(*col, a_sc * g); ctx.fill()
            text(st, x, yb + 15, 42, EBONY, a_sc * g, "Anton", maxw=None)
        a_b = win(t, 16.0, 19.2, 0.35, 0.4)
        if a_b > 0:
            rrect(CX - 330, 475, 660, 110, 24); ctx.set_source_rgba(1, 1, 1, 0.10 * a_b); ctx.fill()
            text("7 BLANCAS + 5 NEGRAS = 12", CX, 551, 56, IVORY, a_b, maxw=620)
        a_si = win(t, 17.2, 19.2, 0.35, 0.4)
        if a_si > 0:
            text("Entre SI y DO pasa lo mismo", CX, 650, 36, PINK, a_si, "DM Sans", True)

    # ---------- textos de cabecera por escena ----------
    a_q = 1.0 if t < 6.3 else win(t, 0, 7.4, 0.01, 0.4)
    if a_q > 0:
        header(["¿POR QUÉ NO HAY", "TECLA NEGRA", "ENTRE MI Y FA?"], 250, a_q, [76, 76, 76], [IVORY, IVORY, LIME], 1.08)
        rv = ease((t - 6.3) / 0.4)
        aA = a_q * (1 - 0.7 * rv)
        wA = pill("A  NO CABE", CX - 190, 490, 40, EBONY, PINK, aA)
        if rv > 0:
            ctx.set_source_rgba(*IVORY, aA * rv); ctx.set_line_width(6)
            ctx.move_to(CX - 190 - wA / 2 + 10, 490); ctx.line_to(CX - 190 - wA / 2 + 10 + (wA - 20) * rv, 490); ctx.stroke()
        sB = 1 + 0.12 * math.sin(math.pi * clamp((t - 6.3) / 0.5))
        ctx.save(); ctx.translate(CX + 180, 490); ctx.scale(sB, sB); ctx.translate(-(CX + 180), -490)
        pill("B  NO HAY NOTA", CX + 180, 490, 40, EBONY, LIME, a_q)
        ctx.restore()
    countdown(t)
    a_ans = win(t, 6.3, 7.5, 0.25, 0.3)
    if a_ans > 0:
        rrect(CX - 340, 650, 680, 220, 26); ctx.set_source_rgba(*BG, 0.88 * a_ans); ctx.fill()
        text("ENTRE MI Y FA", CX, 735, 64, IVORY, a_ans)
        text("NO HAY NOTA", CX, 830, 84, LIME, a_ans)

    a_h1 = win(t, 7.5, 13.5, 0.35, 0.4)
    if a_h1 > 0:
        header(["UNA OCTAVA = 12 PASOS"], 270, a_h1, [74], [IVORY])
        text("De DO a DO hay 12 notas, cada una medio tono", CX, 350, 34, GREY, a_h1, "DM Sans", True)
    a_h2 = win(t, 13.7, 19.2, 0.35, 0.4)
    if a_h2 > 0:
        header(["LAS BLANCAS SON", "LA ESCALA DE DO"], 260, a_h2, [70, 70], [IVORY, LIME])
        text("T = tono (hay negra)  ·  S = semitono (no la hay)", CX, 420, 32, GREY, a_h2, "DM Sans", True)
    a_h3 = win(t, 19.3, 24.5, 0.35, 0.4)
    if a_h3 > 0:
        header(["Y SI TOCAS", "SOLO LAS NEGRAS…"], 250, a_h3, [74, 74], [IVORY, PINK])
        a_p = win(t, 21.0, 24.5, 0.35, 0.4)
        if a_p > 0:
            pill("5 NEGRAS = ESCALA PENTATÓNICA", CX, 450, 36, EBONY, PINK, a_p)
            text("Casi cualquier combinación suena bien", CX, 540, 34, IVORY, a_p, "DM Sans", True)
    a_h4 = win(t, 24.5, 28.4, 0.35, 0.4)
    if a_h4 > 0:
        header(["EN TIEMPOS DE MOZART", "IBAN AL REVÉS"], 250, a_h4, [64, 76], [IVORY, CYAN])
        a_m = win(t, 25.6, 28.4, 0.35, 0.4)
        if a_m > 0:
            text("Muchos pianos y claves tenían", CX, 430, 36, IVORY, a_m, "DM Sans", True)
            text("las naturales negras y las alteradas blancas", CX, 478, 34, IVORY, a_m, "DM Sans", True)
    a_c = win(t, 28.4, 31.5, 0.35, 0.3)
    if a_c > 0:
        header(["¿QUÉ HABÍAS DICHO?"], 270, a_c, [76], [IVORY])
        text("Escribe CABE o NOTA", CX, 380, 54, LIME, a_c, "Anton")
        pill("UNA SOLA PALABRA", CX, 470, 36, EBONY, PINK, a_c)

    text("EN 30 SEGUNDOS", CX, 1720, 30, GREY, 0.75, "DM Sans", True)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    frame(i / FPS)
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
os.remove(WAV)
