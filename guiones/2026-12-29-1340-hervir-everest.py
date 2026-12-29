"""¿Dónde hierve antes el agua: en la playa o en el Everest?
Short «En 30 Segundos» · ciencia/cocina · comparación A vs B con pausa + mecanismo + giro «hierve antes, cocina peor».
Estructura: gancho con dos ollas (PLAYA 0 m / EVEREST 8.849 m) → pausa «¿tú qué dices?» con los termómetros subiendo
a la vez → la del Everest rompe a hervir a ≈70 °C y la de la playa sigue hasta 100 °C → la olla sube por el perfil de
la montaña y el punto de ebullición baja (100 · 90 · 80 · ≈70) → por qué: columnas de aire (arriba, 1/3 del aire) que
aprietan menos la superficie → giro: hierve antes pero a menos grados, así que cocina peor (arroz 15 → 29 min a
4.000 m); la olla exprés hace lo contrario (≈120 °C) → CTA: «resta ≈1 °C cada 300 m: ¿a qué altura vives tú?».
Diseño propio: noche alpina verde pizarra con nieve lenta, ollas de acero sobre hornillos de llama azul, termómetros
de tubo, perfil de montaña con cotas, columnas de «moléculas» de aire, relojes de cocina. Paleta pizarra + nieve +
naranja llama + azul hielo. Música original: kalimba (Karplus-Strong) en la menor a 96 ppm, contrabajo suave,
burbujeo y un silbido corto de tetera al hervir.
Datos verificados:
- Nivel del mar (1013 hPa): 100 °C; 3.000 m ≈ 90 °C (89,9); 6.000 m ≈ 80 °C; cima del Everest (8.849 m): algo menos
  de 70 °C (Meteored, «¿Por qué el agua hierve antes en la montaña?»; J. M. Viñas, divulgameteo.es, «Punto de
  ebullición y altitud»). De ahí sale la regla aproximada de ≈1 °C menos cada 300 m.
- Arroz: unos 15 min a nivel del mar y unos 29 min a 4.000 m (Meteored).
- Presión en la cima del Everest ≈ 1/3 de la del nivel del mar (≈337 frente a 1013 hPa, atmósfera estándar).
- Olla a presión: el agua llega a ≈120 °C (Billiken, «¿Por qué una olla a presión cocina más rápido?»).
Uso: python3 este.py salida.mp4   |   python3 este.py prefijo t1 t2 ...  (fotogramas PNG)
"""
import sys, math, subprocess, wave, random
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "hervir.mp4"
WAV = OUT + ".wav"
CX = 540

SLATE = (0.07, 0.17, 0.19); SLATE2 = (0.10, 0.25, 0.27); SNOW = (0.95, 0.97, 0.98)
FLAME = (1.00, 0.48, 0.10); FLAME2 = (1.00, 0.78, 0.25); ICE = (0.55, 0.85, 0.98)
STEEL = (0.70, 0.75, 0.78); STEEL_D = (0.42, 0.47, 0.50); WATER = (0.35, 0.68, 0.90)
RED = (0.93, 0.25, 0.22); MINT = (0.45, 0.90, 0.70); ROCK = (0.30, 0.38, 0.40); ROCK_D = (0.20, 0.27, 0.29)

# escenas (inicio, fin)
ESC = [(0.0, 3.4), (3.4, 6.6), (6.6, 12.0), (12.0, 18.2), (18.2, 24.0), (24.0, 29.6), (29.6, 34.0)]
DUR = ESC[-1][1]
T_BOIL_EV = 8.4      # el Everest rompe a hervir
T_BOIL_PL = 10.4     # la playa llega a 100

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def scene_alpha(t, i, fade=0.35):
    a, b = ESC[i]
    if t < a - 0.01 or t > b + fade: return 0.0
    fi = 1.0 if i == 0 else clamp((t - a) / fade)
    fo = 1.0 if i == len(ESC) - 1 else clamp((b + fade - t) / fade)
    return min(fi, fo)

# ---------------------------------------------------------------- audio
SR = 44100
tt = np.arange(int(SR * DUR)) / SR
au = np.zeros_like(tt)
rng = np.random.default_rng(7)

def ks(t0, midi, dur=1.2, amp=0.22, bright=0.5):
    """kalimba / cuerda pulsada Karplus-Strong"""
    f = 440 * 2 ** ((midi - 69) / 12); n = int(SR / f)
    buf = rng.uniform(-1, 1, n) * amp
    N = int(dur * SR); out = np.zeros(N)
    for i in range(N):
        v = buf[i % n]; out[i] = v
        buf[i % n] = (v + buf[(i + 1) % n]) * 0.5 * (0.996 if bright > 0.4 else 0.99)
    i0 = int(t0 * SR); i1 = min(len(au), i0 + N)
    if i0 < len(au): au[i0:i1] += out[:i1 - i0]

def tone(t0, midi, dur, amp, kind="sine"):
    f = 440 * 2 ** ((midi - 69) / 12); i0 = int(t0 * SR); n = int(dur * SR)
    i1 = min(len(au), i0 + n); x = np.arange(i1 - i0) / SR
    env = np.minimum(1, x / 0.02) * np.exp(-x * 3.0)
    w = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)
    au[i0:i1] += amp * env * w

def bubble(t0, amp=0.05):
    i0 = int(t0 * SR); n = int(0.06 * SR); i1 = min(len(au), i0 + n); x = np.arange(i1 - i0) / SR
    f = 500 + 900 * x / 0.06 + rng.uniform(-100, 200)
    au[i0:i1] += amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 60)

def whistle(t0, dur=1.0, amp=0.06):
    i0 = int(t0 * SR); n = int(dur * SR); i1 = min(len(au), i0 + n); x = np.arange(i1 - i0) / SR
    f = 1500 + 500 * np.minimum(1, x / 0.4)
    env = np.minimum(1, x / 0.15) * np.minimum(1, (dur - x) / 0.3)
    au[i0:i1] += amp * env * np.sin(2 * np.pi * np.cumsum(f) / SR)

BPM = 96; beat = 60 / BPM
prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]   # Am F C G
b = 0; tb = 0.0
while tb < DUR - 0.5:
    root, ch = prog[(b // 8) % 4]
    step = b % 8
    pat = [0, 1, 2, 1, 0, 2, 1, 2]
    ks(tb, ch[pat[step]] + (12 if step == 6 else 0), 1.0, 0.16)
    if step in (0, 4): tone(tb, root - 12, beat * 2, 0.12)
    if step in (3, 7) and b > 16: ks(tb + beat / 2, ch[2] + 12, 0.6, 0.07)
    b += 1; tb += beat / 2 * 1.0 if False else beat / 2
# burbujeo: el Everest antes, la playa después
for k in range(26): bubble(T_BOIL_EV - 0.6 + k * 0.13, 0.04)
for k in range(14): bubble(T_BOIL_PL - 0.3 + k * 0.11, 0.04)
whistle(T_BOIL_EV, 0.9)
for i in range(3): tone(ESC[1][0] + 0.5 + i * 0.8, 88, 0.15, 0.06)      # tic tic tic de la pausa
for j, m in enumerate([76, 79, 83, 88]): ks(ESC[5][0] + 0.1 + j * 0.08, m, 0.8, 0.12)   # giro
au *= np.minimum(1, (DUR - tt) / 0.8); au = au / np.max(np.abs(au)) * 0.85
wv = wave.open(WAV, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((au * 32767).astype('<i2').tobytes()); wv.close()

# ---------------------------------------------------------------- dibujo
def text(ctx, s, x, y, size, font="Anton", col=SNOW, a=1.0, align="c", bold=False, maxw=820):
    if a <= 0: return
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size); ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 18:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    x0 = x - ex[4] / 2 - ex[0] if align == "c" else (x - ex[0] if align == "l" else x - ex[4] - ex[0])
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def pill(ctx, s, x, y, size, bg, fg, a=1.0, sc=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    ctx.select_font_face("Anton"); ctx.set_font_size(size); ex = ctx.text_extents(s)
    w = ex[4] + 52; h = size * 1.4
    rrect(ctx, -w / 2, -h / 2, w, h, 14); ctx.set_source_rgba(*bg, a); ctx.fill()
    text(ctx, s, 0, size * 0.36, size, "Anton", fg, a, maxw=2000)
    ctx.restore()

random.seed(3)
FLAKES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.5, 4), random.uniform(20, 55)) for _ in range(70)]

def background(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *SLATE); g.add_color_stop_rgb(1, *SLATE2)
    ctx.set_source(g); ctx.paint()
    for x, y, r, v in FLAKES:
        yy = (y + v * t) % H; xx = x + 12 * math.sin(t * 0.6 + y)
        ctx.arc(xx, yy, r, 0, 2 * math.pi); ctx.set_source_rgba(*SNOW, 0.10); ctx.fill()

def flame(ctx, cx, y, w, t, a, seed=0):
    for i in range(7):
        x = cx - w / 2 + (i + 0.5) * w / 7
        h = 34 + 10 * math.sin(t * 9 + i * 1.3 + seed)
        ctx.move_to(x - 12, y); ctx.curve_to(x - 10, y - h * 0.6, x - 2, y - h, x, y - h)
        ctx.curve_to(x + 2, y - h, x + 10, y - h * 0.6, x + 12, y); ctx.close_path()
        ctx.set_source_rgba(0.35, 0.65, 1.0, 0.85 * a); ctx.fill()
        ctx.move_to(x - 6, y); ctx.curve_to(x - 5, y - h * 0.3, x, y - h * 0.55, x, y - h * 0.55)
        ctx.curve_to(x, y - h * 0.55, x + 5, y - h * 0.3, x + 6, y); ctx.close_path()
        ctx.set_source_rgba(*FLAME2, 0.9 * a); ctx.fill()

def pot(ctx, cx, cy, s, t, boil, a, seed=0):
    """olla de acero en corte; cy = base. boil 0..1 intensidad de burbujas"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # hornillo
    rrect(ctx, -150, 40, 300, 40, 10); ctx.set_source_rgba(*STEEL_D, a); ctx.fill()
    for dx in (-120, 120):
        ctx.rectangle(dx - 8, 80, 16, 50); ctx.set_source_rgba(*STEEL_D, a); ctx.fill()
    flame(ctx, 0, 40, 200, t, a, seed)
    # cuerpo
    ctx.move_to(-140, -200); ctx.line_to(140, -200); ctx.line_to(130, 0); ctx.line_to(-130, 0); ctx.close_path()
    ctx.set_source_rgba(*STEEL, a); ctx.fill()
    # agua (corte)
    ctx.move_to(-122, -150);
    for i in range(21):
        x = -122 + i * 244 / 20; ctx.line_to(x, -150 + boil * 6 * math.sin(t * 12 + i + seed))
    ctx.line_to(118, -12); ctx.line_to(-118, -12); ctx.close_path()
    ctx.set_source_rgba(*WATER, a); ctx.fill()
    # burbujas
    rnd = random.Random(seed)
    nb = int(4 + 22 * boil)
    for k in range(nb):
        bx = rnd.uniform(-100, 100); sp = rnd.uniform(70, 160) * (0.4 + boil); ph = rnd.uniform(0, 1)
        yy = -20 - ((t * sp / 130 + ph) % 1.0) * 125
        r = (3 + 9 * boil) * rnd.uniform(0.5, 1.0)
        ctx.arc(bx + 4 * math.sin(t * 5 + k), yy, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*SNOW, (0.35 + 0.5 * boil) * a); ctx.set_line_width(3); ctx.stroke()
    # asas y borde
    ctx.set_source_rgba(*STEEL_D, a)
    rrect(ctx, -175, -190, 40, 22, 8); ctx.fill(); rrect(ctx, 135, -190, 40, 22, 8); ctx.fill()
    rrect(ctx, -150, -212, 300, 18, 8); ctx.fill()
    # vapor
    if boil > 0.3:
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1.0
            x0 = -60 + k * 60; y0 = -230 - ph * 160
            ctx.move_to(x0, y0)
            ctx.curve_to(x0 + 25, y0 - 30, x0 - 25, y0 - 60, x0, y0 - 90)
            ctx.set_line_width(10); ctx.set_line_cap(1)
            ctx.set_source_rgba(*SNOW, (boil - 0.3) * 0.6 * (1 - ph) * a); ctx.stroke()
    ctx.restore()

def thermo(ctx, x, ytop, h, val, a, side=1):
    """termómetro de tubo; val en °C (escala 20-110)"""
    if a <= 0: return
    rrect(ctx, x - 22, ytop, 44, h, 22); ctx.set_source_rgba(*SNOW, 0.92 * a); ctx.fill()
    ctx.arc(x, ytop + h + 22, 36, 0, 2 * math.pi); ctx.set_source_rgba(*SNOW, 0.92 * a); ctx.fill()
    ctx.arc(x, ytop + h + 22, 26, 0, 2 * math.pi); ctx.set_source_rgba(*RED, a); ctx.fill()
    fr = clamp((val - 20) / 90)
    top = ytop + h - fr * (h - 20)
    ctx.rectangle(x - 10, top, 20, ytop + h + 10 - top); ctx.set_source_rgba(*RED, a); ctx.fill()
    for v in (70, 100):
        yy = ytop + h - (v - 20) / 90 * (h - 20)
        ctx.move_to(x + 24 * side, yy); ctx.line_to(x + 40 * side, yy); ctx.set_line_width(4); ctx.set_source_rgba(*SNOW, 0.7 * a); ctx.stroke()
        text(ctx, f"{v}", x + 46 * side, yy + 10, 30, "DM Sans", SNOW, 0.7 * a, align="l" if side > 0 else "r", bold=True)

def mountain_icon(ctx, x, y, s, a):
    ctx.move_to(x - 40 * s, y); ctx.line_to(x, y - 50 * s); ctx.line_to(x + 40 * s, y); ctx.close_path()
    ctx.set_source_rgba(*ROCK, a); ctx.fill()
    ctx.move_to(x - 14 * s, y - 32 * s); ctx.line_to(x, y - 50 * s); ctx.line_to(x + 14 * s, y - 32 * s); ctx.close_path()
    ctx.set_source_rgba(*SNOW, a); ctx.fill()

def wave_icon(ctx, x, y, s, a):
    ctx.set_line_width(6 * s); ctx.set_source_rgba(*ICE, a)
    for k in range(2):
        ctx.move_to(x - 40 * s, y - k * 16 * s)
        for i in range(9):
            xx = x - 40 * s + i * 10 * s; ctx.line_to(xx, y - k * 16 * s - 6 * s * math.sin(i * 1.2))
        ctx.stroke()
    ctx.arc(x + 26 * s, y - 50 * s, 12 * s, 0, 2 * math.pi); ctx.set_source_rgba(*FLAME2, a); ctx.fill()

def temp_curve(alt):
    pts = [(0, 100), (3000, 90), (6000, 80), (8849, 70)]
    for (a0, v0), (a1, v1) in zip(pts, pts[1:]):
        if alt <= a1: return v0 + (v1 - v0) * (alt - a0) / (a1 - a0)
    return 70

# ------------------------- escenas
def duel(ctx, t, a, phase):
    """dos ollas lado a lado (escenas 0-2). phase: 0 gancho, 1 pausa, 2 revelación"""
    lx, rx, by = 300, 740, 1190
    # temperaturas
    if phase == 0:
        tl = tr = 22 + 6 * clamp(t / 3)
    else:
        k = t - ESC[1][0]
        tl = min(100, 28 + 72 * clamp(k / (T_BOIL_PL - ESC[1][0])))
        tr = min(70, 28 + 72 * clamp(k / (T_BOIL_PL - ESC[1][0])))
    bl = clamp((t - T_BOIL_PL + 0.4) / 0.8) if phase == 2 else 0.05
    br = clamp((t - T_BOIL_EV + 0.4) / 0.8) if phase == 2 else 0.05
    pot(ctx, lx, by, 0.74, t, bl, a, seed=1)
    pot(ctx, rx, by, 0.74, t, br, a, seed=2)
    thermo(ctx, 110, 720, 300, tl, a, 1)
    thermo(ctx, 880, 720, 300, tr, a, -1)
    wave_icon(ctx, lx, 1330, 0.9, a); mountain_icon(ctx, rx, 1345, 1.0, a)
    text(ctx, "PLAYA", lx, 1425, 66, col=ICE, a=a)
    text(ctx, "EVEREST", rx, 1425, 66, col=SNOW, a=a)
    text(ctx, "0 m", lx, 1478, 36, "DM Sans", ICE, 0.85 * a, bold=True)
    text(ctx, "8.849 m", rx, 1478, 36, "DM Sans", SNOW, 0.85 * a, bold=True)
    # lecturas de temperatura sobre cada olla
    if phase == 2:
        text(ctx, f"{tl:.0f} °C", lx, 720, 64, col=FLAME if tl >= 99.5 else SNOW, a=a)
        text(ctx, f"{tr:.0f} °C", rx, 720, 64, col=FLAME if tr >= 69.5 else SNOW, a=a)

def frame(ctx, t):
    background(ctx, t)
    # ---- 0 gancho
    a = scene_alpha(t, 0)
    if a > 0:
        text(ctx, "¿DÓNDE HIERVE", CX, 330, 118, a=a)
        text(ctx, "ANTES EL AGUA?", CX, 460, 118, col=FLAME, a=a)
        pill(ctx, "MISMO FUEGO · MISMA OLLA", CX, 590, 44, SNOW, SLATE, a)
        duel(ctx, t, a, 0)
    # ---- 1 pausa
    a = scene_alpha(t, 1)
    if a > 0:
        k = t - ESC[1][0]
        sc = back(k / 0.5)
        ctx.save(); ctx.translate(CX, 360); ctx.scale(sc, sc)
        text(ctx, "¿TÚ QUÉ DICES?", 0, 0, 120, col=FLAME, a=a); ctx.restore()
        text(ctx, "PLAYA  o  EVEREST", CX, 480, 60, "DM Sans", SNOW, a, bold=True)
        for i in range(3):
            on = k > 0.5 + i * 0.8
            ctx.arc(CX - 60 + i * 60, 580, 16, 0, 2 * math.pi)
            ctx.set_source_rgba(*(FLAME if on else STEEL_D), a); ctx.fill()
        if ESC[2][0] - 0.01 > t: duel(ctx, t, a, 1)
    # ---- 2 revelación
    a = scene_alpha(t, 2)
    if a > 0:
        duel(ctx, t, a if t < ESC[2][1] else a, 2)
        k = t - T_BOIL_EV
        if k > 0:
            sc = back(k / 0.5)
            ctx.save(); ctx.translate(CX, 330); ctx.scale(sc, sc)
            text(ctx, "¡EN EL EVEREST!", 0, 0, 112, col=FLAME, a=a); ctx.restore()
            text(ctx, "Arriba hierve a unos 70 °C", CX, 430, 50, "DM Sans", SNOW, a * clamp(k / 0.5), bold=True)
        if t > T_BOIL_PL:
            text(ctx, "Abajo tiene que llegar a 100 °C", CX, 500, 46, "DM Sans", ICE, a * clamp((t - T_BOIL_PL) / 0.5), bold=True)
        if k < 0:
            text(ctx, "MIRA LOS TERMÓMETROS", CX, 380, 84, a=a)
    # ---- 3 perfil de montaña
    a = scene_alpha(t, 3)
    if a > 0:
        k = t - ESC[3][0]
        base, x0, x1, peak = 1420, 150, 920, (800, 720)
        # cotas
        alts = [0, 3000, 6000, 8849]
        def yalt(al): return base - al / 8849 * (base - peak[1])
        for al in alts:
            yy = yalt(al)
            ctx.move_to(x0 - 10, yy); ctx.line_to(x1, yy); ctx.set_dash([8, 10]); ctx.set_line_width(2)
            ctx.set_source_rgba(*SNOW, 0.25 * a); ctx.stroke(); ctx.set_dash([])
            text(ctx, f"{al:,}".replace(",", ".") + " m", 90, yy - 8, 28, "DM Sans", SNOW, 0.75 * a, align="l", bold=True)
        # montaña
        ctx.move_to(x0, base); ctx.line_to(330, 1230); ctx.line_to(430, 1270); ctx.line_to(600, 970)
        ctx.line_to(680, 1005); ctx.line_to(peak[0], peak[1]); ctx.line_to(x1, 1010); ctx.line_to(x1, base); ctx.close_path()
        ctx.set_source_rgba(*ROCK, a); ctx.fill()
        ctx.move_to(740, 890); ctx.line_to(peak[0], peak[1]); ctx.line_to(862, 890); ctx.line_to(822, 865); ctx.line_to(778, 910); ctx.close_path()
        ctx.set_source_rgba(*SNOW, a); ctx.fill()
        # ruta y olla viajera
        path = [(x0 + 20, base), (330, 1230), (430, 1270), (600, 970), (680, 1005), peak]
        u = ease((k - 0.6) / 4.6)
        segs = [math.dist(p, q) for p, q in zip(path, path[1:])]; L = sum(segs) * u
        px, py = path[0]
        for (p, q), sl in zip(zip(path, path[1:]), segs):
            if L <= sl:
                px = p[0] + (q[0] - p[0]) * L / sl; py = p[1] + (q[1] - p[1]) * L / sl; break
            L -= sl; px, py = q
        alt = (base - py) / (base - peak[1]) * 8849
        temp = temp_curve(max(0, alt))
        pot(ctx, px, py - 30, 0.32, t, 0.9, a, seed=5)
        text(ctx, "SUBE LA OLLA…", CX, 300, 80, a=a)
        text(ctx, f"HIERVE A {temp:.0f} °C", CX, 420, 104, col=FLAME, a=a)
        text(ctx, f"a {alt:,.0f} m".replace(",", "."), CX, 490, 44, "DM Sans", SNOW, 0.85 * a, bold=True)
        if u >= 0.999:
            pill(ctx, "CADA 300 m, 1 °C MENOS", 430, 800, 46, FLAME, SLATE, a, sc=back((k - 5.3) / 0.4))
    # ---- 4 por qué: columnas de aire
    a = scene_alpha(t, 4)
    if a > 0:
        k = t - ESC[4][0]
        text(ctx, "¿POR QUÉ?", CX, 300, 110, col=FLAME, a=a)
        text(ctx, "El aire de encima aprieta el agua", CX, 380, 46, "DM Sans", SNOW, a, bold=True)
        cols = [(300, 90, "PLAYA", ICE), (780, 30, "EVEREST", SNOW)]
        rnd = random.Random(11)
        for cx, n, lab, col in cols:
            ctx.rectangle(cx - 130, 470, 260, 700); ctx.set_source_rgba(*SNOW, 0.06 * a); ctx.fill()
            shown = int(n * clamp((k - 0.3) / 1.6))
            for i in range(n):
                if i >= shown: break
                bx = cx - 115 + rnd.random() * 230
                by = 1160 - (i / n) * 680 * (n / 90) ** 0.0 - rnd.random() * 10
                by = 1160 - rnd.random() ** 1.6 * 680 if n == 90 else 1160 - rnd.random() ** 1.6 * 680
                jit = 3 * math.sin(t * 6 + i)
                ctx.arc(bx + jit, by, 9, 0, 2 * math.pi); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()
            # flechas que aprietan
            na = 4 if n == 90 else 1
            for j in range(na):
                ax = cx - 90 + (j * 60 if na > 1 else 90)
                ay = 1190 + 6 * math.sin(t * 5 + j)
                ctx.move_to(ax, ay - 30); ctx.line_to(ax, ay); ctx.set_line_width(8); ctx.set_source_rgba(*FLAME, a * clamp((k - 1.5) / 0.4)); ctx.stroke()
                ctx.move_to(ax - 14, ay - 10); ctx.line_to(ax, ay + 8); ctx.line_to(ax + 14, ay - 10); ctx.close_path(); ctx.fill()
            rrect(ctx, cx - 130, 1215, 260, 70, 10); ctx.set_source_rgba(*WATER, a); ctx.fill()
            text(ctx, lab, cx, 1360, 54, col=col, a=a)
        text(ctx, "1/3 DEL AIRE", 780, 455, 44, col=FLAME, a=a * clamp((k - 2.0) / 0.4))
        b2 = clamp((k - 3.0) / 0.5)
        if b2 > 0:
            rrect(ctx, 95, 1385, 890, 95, 18); ctx.set_source_rgba(*SNOW, 0.95 * a * b2); ctx.fill()
            text(ctx, "Menos presión: las burbujas salen antes", CX, 1445, 44, "DM Sans", SLATE, a * b2, bold=True, maxw=840)
    # ---- 5 giro: cocina peor
    a = scene_alpha(t, 5)
    if a > 0:
        k = t - ESC[5][0]
        sc = back(k / 0.5)
        ctx.save(); ctx.translate(CX, 320); ctx.scale(sc, sc); text(ctx, "PERO… COCINA PEOR", 0, 0, 100, col=FLAME, a=a); ctx.restore()
        text(ctx, "A menos grados, la comida tarda más", CX, 400, 44, "DM Sans", SNOW, a, bold=True)
        for cx, mins, lab, sub in ((300, 15, "15 MIN", "nivel del mar"), (780, 29, "29 MIN", "a 4.000 m")):
            cy = 720; R = 165
            ctx.arc(cx, cy, R + 14, 0, 2 * math.pi); ctx.set_source_rgba(*STEEL, a); ctx.fill()
            ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.set_source_rgba(*SNOW, a); ctx.fill()
            fr = clamp((k - 0.4) / 2.6) * mins / 60
            ctx.move_to(cx, cy); ctx.arc(cx, cy, R - 12, -math.pi / 2, -math.pi / 2 + fr * 2 * math.pi); ctx.close_path()
            ctx.set_source_rgba(*(ICE if mins == 15 else FLAME), 0.9 * a); ctx.fill()
            for m in range(12):
                ang = m / 12 * 2 * math.pi - math.pi / 2
                ctx.move_to(cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang))
                ctx.line_to(cx + (R - 24) * math.cos(ang), cy + (R - 24) * math.sin(ang))
                ctx.set_line_width(4); ctx.set_source_rgba(*SLATE, 0.6 * a); ctx.stroke()
            text(ctx, lab, cx, cy + R + 95, 70, col=ICE if mins == 15 else FLAME, a=a)
            text(ctx, sub, cx, cy + R + 145, 38, "DM Sans", SNOW, 0.85 * a, bold=True)
        text(ctx, "ARROZ", CX, 735, 44, col=SNOW, a=a * 0.9)
        b2 = clamp((k - 3.2) / 0.5)
        if b2 > 0:
            rrect(ctx, 110, 1180, 860, 210, 22); ctx.set_source_rgba(*FLAME, a * b2); ctx.fill()
            text(ctx, "LA OLLA EXPRÉS HACE LO CONTRARIO:", CX, 1260, 50, col=SLATE, a=a * b2, maxw=800)
            text(ctx, "sube la presión y el agua llega a unos 120 °C", CX, 1335, 40, "DM Sans", SLATE, a * b2, bold=True, maxw=800)
    # ---- 6 CTA
    a = scene_alpha(t, 6)
    if a > 0:
        k = t - ESC[6][0]
        text(ctx, "TU TRUCO:", CX, 330, 80, col=SNOW, a=a)
        pill(ctx, "100 °C − 1 °C CADA 300 m", CX, 450, 60, FLAME, SLATE, a, sc=back(k / 0.5))
        text(ctx, "¿A QUÉ ALTURA", CX, 640, 120, a=a)
        text(ctx, "VIVES TÚ?", CX, 770, 120, col=FLAME, a=a)
        text(ctx, "Escribe tus metros y calcula", CX, 860, 46, "DM Sans", SNOW, a, bold=True)
        text(ctx, "a cuántos grados hierve tu agua", CX, 920, 46, "DM Sans", SNOW, a, bold=True)
        pot(ctx, CX, 1300, 0.8, t, 0.7, a, seed=9)
        # flecha hacia abajo (comentarios)
        ay = 1430 + 10 * math.sin(t * 5)
        ctx.move_to(880, ay - 60); ctx.line_to(880, ay); ctx.set_line_width(10); ctx.set_source_rgba(*FLAME, a); ctx.stroke()
        ctx.move_to(860, ay - 16); ctx.line_to(880, ay + 10); ctx.line_to(900, ay - 16); ctx.close_path(); ctx.fill()
    # marca
    text(ctx, "EN 30 SEGUNDOS", CX, 1505, 26, "DM Sans", SNOW, 0.45, bold=True)

def render(times=None):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if times:
        for tm in times:
            frame(ctx, tm); surf.write_to_png(f"{OUT}_{tm:05.1f}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(ctx, i / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    if len(sys.argv) > 2:
        render([float(x) for x in sys.argv[2:]])
    else:
        render()
