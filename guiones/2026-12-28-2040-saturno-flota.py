"""¿Saturno flotaría en el agua?
Short «En 30 Segundos» · espacio · experimento en una bañera: caen los demás planetas (Tierra, Júpiter, Urano) y se
hunden más o menos deprisa según su densidad → pausa «¿y Saturno? FLOTA o SE HUNDE» → flota → por qué: ocupa como
764 Tierras pero pesa como 95 (matriz de puntos dentro de su silueta) → trampa: 0,69 es una media, sin superficie se
desharía y el núcleo denso se hundiría → final que vuelve al principio.
Diseño propio: cuarto de baño con azulejos rosa, bañera blanca en corte con agua turquesa, planetas dibujados (no a
escala), salpicaduras y burbujas; vals de marimba en fa mayor a 144 ppm con «plof» y burbujas sintetizadas.
Datos verificados (NASA NSSDC Planetary Fact Sheet, densidad media en kg/m³): Tierra 5514, Júpiter 1326, Urano 1270,
Saturno 687; Saturno/Tierra: volumen 763,59, masa 95,16 (Saturn Fact Sheet). Agua ≈ 1000 kg/m³.
Salvedad (IFLScience, «Is NASA's claim that Saturn could float on water really true?»): es una media; Saturno no tiene
superficie sólida, el hidrógeno y el helio subirían y su núcleo, más denso que el agua, se hundiría.
Flotación de una esfera con densidad 0,687: queda sumergida una altura de 1,255 radios.
Uso: python3 guiones/2026-12-28-2040-saturno-flota.py videos/2026-12-28-saturno-flota.mp4 [t1 t2 … para PNG]
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 30.4
OUT = sys.argv[1]
WAV = "/tmp/_saturno.wav"
CX = 490

# ---------- paleta: azulejo rosa, porcelana, turquesa, ciruela
TILE_A = (0.97, 0.74, 0.72); TILE_B = (0.95, 0.68, 0.67); GROUT = (0.99, 0.88, 0.86)
PLUM = (0.25, 0.10, 0.22); PORC = (0.99, 0.98, 0.95); PORC_S = (0.86, 0.84, 0.82)
WATER = (0.16, 0.74, 0.78); WATER_D = (0.05, 0.50, 0.58); FOAM = (0.90, 1.0, 1.0)
GOLD = (0.96, 0.80, 0.45); MINT = (0.62, 0.92, 0.78); CORAL = (0.96, 0.36, 0.32); WHITE = (1, 1, 1)

# ---------- bañera
TX0, TX1, TRIM, TBOT = 120, 860, 870, 1440
SURF = 940
FLOOR_Y = TBOT - 16  # fondo interior

# ---------- línea de tiempo
T_INTRO = 3.0
DROPS = [  # nombre, densidad, t de caída, x de reposo, radio, duración del hundimiento
    ("TIERRA", "5,51", 0.5, 245, 58, 0.7),
    ("JÚPITER", "1,33", 4.0, 455, 92, 1.9),
    ("URANO", "1,27", 6.8, 690, 72, 2.6),
]
T_ASK, T_SDROP, T_WHY, T_MASS, T_GAS, T_TRAP, T_END = 10.3, 13.4, 17.0, 19.3, 20.8, 22.4, 27.0  # arranque acortado 2,6 s (29 dic)
FALL = 0.55
SAT_R = 84

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def fade(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))
def pop(x):
    x = cl(x); return 1 + 0.15 * math.sin(math.pi * x) if x < 1 else 1.0

# ---------- música original: vals de marimba (fa mayor, 144 ppm) + plof, salpicadura, burbujas
SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; au = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def mar(t0, m, amp=0.12, dec=7.0, ln=0.7):
    a = int(t0 * SR); b = min(n, a + int(ln * SR))
    if a >= n or t0 < 0: return
    x = tt[a:b] - t0; f = nota(m)
    au[a:b] += amp * np.exp(-dec * x) * (np.sin(2 * np.pi * f * x) + 0.28 * np.sin(2 * np.pi * 4 * f * x) * np.exp(-20 * x)) * np.minimum(1, x * 600)
def plof(t0, amp=0.25):
    a = int(t0 * SR); b = min(n, a + int(0.5 * SR)); x = tt[a:b] - t0
    f = 900 * np.exp(-5 * x) + 160
    au[a:b] += amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-4 * x) * 0.5
def splash(t0, amp=0.16):
    a = int(t0 * SR); b = min(n, a + int(0.6 * SR)); x = tt[a:b] - t0
    r = np.random.default_rng(int(t0 * 100)).standard_normal(b - a)
    r = np.convolve(r, np.ones(6) / 6, "same")
    au[a:b] += amp * r * np.exp(-7 * x)
def bubble(t0, amp=0.06):
    a = int(t0 * SR); b = min(n, a + int(0.09 * SR)); x = tt[a:b] - t0
    f = 500 + 5000 * x
    au[a:b] += amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-30 * x)

beat = 60 / 144
prog = [(53, [65, 69, 72]), (52, [64, 67, 72]), (50, [62, 65, 69]), (46, [62, 65, 70]),
        (53, [65, 69, 72]), (48, [64, 67, 70]), (46, [62, 65, 70]), (48, [64, 67, 72])]
melody = [72, 74, 76, 77, 76, 74, 72, 69, 70, 72, 74, 72, 77, 76, 74, 76, 77, 79, 81, 79, 77, 76, 74, 72]
tb = 0.0; k = 0
while tb < DUR - 1.0:
    bar = k // 3; beat_in = k % 3
    quiet = T_ASK + 0.3 < tb < T_SDROP + 0.4
    bass, ch = prog[bar % 8]
    if not quiet:
        if beat_in == 0: mar(tb, bass - 12, 0.22, 3.0, 1.2)
        else:
            for m in ch: mar(tb, m, 0.045, 9, 0.35)
        if bar % 2 == 1 or tb > T_WHY:
            mar(tb + beat / 2 if beat_in == 2 else tb, melody[k % len(melody)] + 12, 0.07, 6, 0.5)
    k += 1; tb += beat
for name, dens, td, xr, rr, sk in DROPS:
    plof(td); splash(td + FALL)
    for j in range(5): bubble(td + FALL + 0.2 + j * sk / 5)
for i in range(3): mar(T_ASK + 0.6 + i * 0.85, 96, 0.08, 25, 0.15)        # tic-tic-tic
plof(T_SDROP); splash(T_SDROP + FALL)
for j, m in enumerate([77, 81, 84, 89]): mar(T_SDROP + 1.1 + j * 0.09, m, 0.12, 3.5, 1.2)
for j in range(10): bubble(T_GAS + 2.2 + j * 0.12, 0.05)
au *= np.minimum(1, (DUR - tt) / 1.0); au = au / np.max(np.abs(au)) * 0.85
wv = wave.open(WAV, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((au * 32767).astype('<i2').tobytes()); wv.close()


# ---------- utilidades de dibujo
def text(ctx, s, x, y, size, font, col, a=1.0, align="c", bold=False, maxw=820):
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

def tag(ctx, s, x, y, size, bg, fg, a=1.0, pad=26, sc=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    ctx.select_font_face("Anton"); ctx.set_font_size(size); ex = ctx.text_extents(s)
    w = ex[4] + 2 * pad; h = size * 1.35
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.set_source_rgba(*bg, a); ctx.fill()
    text(ctx, s, 0, size * 0.36, size, "Anton", fg, a, maxw=2000)
    ctx.restore()

def background(ctx, t):
    s = 96
    for r in range(0, H // s + 1):
        for c in range(0, W // s + 1):
            ctx.rectangle(c * s, r * s, s, s); ctx.set_source_rgb(*(TILE_A if (r + c) % 2 else TILE_B)); ctx.fill()
    ctx.set_source_rgb(*GROUT); ctx.set_line_width(5)
    for r in range(0, H // s + 1): ctx.move_to(0, r * s); ctx.line_to(W, r * s)
    for c in range(0, W // s + 1): ctx.move_to(c * s, 0); ctx.line_to(c * s, H)
    ctx.stroke()
    ctx.rectangle(0, 1470, W, H - 1470); ctx.set_source_rgb(*PLUM); ctx.fill()     # suelo
    ctx.rectangle(0, 1462, W, 12); ctx.set_source_rgb(0.42, 0.20, 0.36); ctx.fill()
    text(ctx, "EN 30 SEGUNDOS", CX, 205, 30, "DM Sans", PLUM, 0.65, bold=True)

# ---------- planetas
def earth(ctx, x, y, r, rot=0.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(0.18, 0.45, 0.85); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.set_source_rgb(0.30, 0.70, 0.36)
    for (dx, dy, a, b) in [(-0.35, -0.25, 0.42, 0.30), (0.30, 0.10, 0.35, 0.45), (-0.10, 0.55, 0.30, 0.18)]:
        ctx.save(); ctx.translate(x + (dx + rot) * r, y + dy * r); ctx.scale(a * r, b * r); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8)
    ctx.save(); ctx.translate(x, y - r * 0.95); ctx.scale(r * 0.5, r * 0.15); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore(); shade(ctx, x, y, r)

def jupiter(ctx, x, y, r, rot=0.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(0.90, 0.78, 0.62); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for i, (yy, hh, col) in enumerate([(-0.62, 0.14, (0.72, 0.52, 0.38)), (-0.30, 0.18, (0.80, 0.58, 0.42)),
                                        (0.05, 0.12, (0.94, 0.88, 0.76)), (0.28, 0.20, (0.74, 0.50, 0.36)), (0.62, 0.12, (0.82, 0.66, 0.50))]):
        ctx.rectangle(x - r, y + yy * r, 2 * r, hh * r); ctx.set_source_rgb(*col); ctx.fill()
    ctx.save(); ctx.translate(x + r * (0.35 - 0.8 * (rot % 2.5)), y + r * 0.40); ctx.scale(r * 0.22, r * 0.12)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgb(0.78, 0.32, 0.22); ctx.fill()
    ctx.restore(); shade(ctx, x, y, r)

def uranus(ctx, x, y, r, rot=0.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(0.62, 0.88, 0.90); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ctx.set_source_rgba(1, 1, 1, 0.18)
    ctx.save(); ctx.translate(x, y); ctx.rotate(1.35)
    for i in (-0.4, 0.0, 0.4): ctx.rectangle(-r, i * r - 0.06 * r, 2 * r, 0.12 * r); ctx.fill()
    ctx.restore(); ctx.restore(); shade(ctx, x, y, r)

def shade(ctx, x, y, r):
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r * 1.05)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.25); g.add_color_stop_rgba(0.6, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

def saturn(ctx, x, y, r, tilt=-0.18, core=0.0, gas=1.0):
    """Saturno achatado con anillos; core>0 muestra el núcleo; gas<1 lo vuelve transparente."""
    def ring(half):
        ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(1, 0.26)
        for rr, col, lw in [(2.05, (0.86, 0.76, 0.56), 0.22), (1.62, (0.95, 0.88, 0.70), 0.34)]:
            ctx.set_line_width(lw * r)
            if half == 0: ctx.arc_negative(0, 0, rr * r, 0, math.pi)  # mitad trasera (arriba)
            else: ctx.arc(0, 0, rr * r, 0, math.pi)                  # mitad delantera (abajo)
            ctx.set_source_rgba(*col, gas); ctx.stroke()
        ctx.restore()
    ring(0)
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(1, 0.90)
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*GOLD, gas); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.translate(x, y); ctx.rotate(tilt)
    for yy, hh, col in [(-0.55, 0.16, (0.86, 0.66, 0.36)), (-0.15, 0.14, (0.99, 0.88, 0.60)), (0.20, 0.18, (0.88, 0.70, 0.40)), (0.58, 0.10, (0.80, 0.62, 0.36))]:
        ctx.rectangle(-r, yy * r, 2 * r, hh * r); ctx.set_source_rgba(*col, gas); ctx.fill()
    ctx.restore()
    if gas > 0.5: shade(ctx, x, y, r * 0.95)
    if core > 0:
        ctx.arc(x, y, r * 0.28, 0, 2 * math.pi); ctx.set_source_rgba(0.45, 0.28, 0.20, core); ctx.fill()
        ctx.arc(x, y, r * 0.28, 0, 2 * math.pi); ctx.set_source_rgba(*PLUM, core); ctx.set_line_width(4); ctx.stroke()
    ring(1)

PLANET = {"TIERRA": earth, "JÚPITER": jupiter, "URANO": uranus}

# ---------- bañera
def tub_back(ctx, a=1.0):
    # patas
    for fx in (TX0 + 90, TX1 - 90):
        rrect(ctx, fx - 32, TBOT - 10, 64, 46, 16); ctx.set_source_rgba(0.85, 0.66, 0.30, a); ctx.fill()
    # cuerpo (porcelana) e interior vacío
    ctx.move_to(TX0 - 26, TRIM); ctx.line_to(TX1 + 26, TRIM); ctx.line_to(TX1, TBOT - 120)
    ctx.arc(TX1 - 120, TBOT - 120, 120, 0, math.pi / 2); ctx.line_to(TX0 + 120, TBOT)
    ctx.arc(TX0 + 120, TBOT - 120, 120, math.pi / 2, math.pi); ctx.close_path()
    ctx.set_source_rgba(*PORC, a); ctx.fill()
    inner(ctx); ctx.set_source_rgba(0.93, 0.97, 0.98, a); ctx.fill()

def inner(ctx):
    i = 18
    ctx.move_to(TX0 - 26 + i, TRIM + 14); ctx.line_to(TX1 + 26 - i, TRIM + 14); ctx.line_to(TX1 - i, TBOT - 120)
    ctx.arc(TX1 - 120, TBOT - 120, 120 - i, 0, math.pi / 2); ctx.line_to(TX0 + 120, TBOT - i)
    ctx.arc(TX0 + 120, TBOT - 120, 120 - i, math.pi / 2, math.pi); ctx.close_path()

def water(ctx, t, a=1.0, wob=0.0):
    ctx.save(); inner(ctx); ctx.clip()
    ctx.move_to(0, SURF)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, SURF + 5 * math.sin(x / 55 + t * 2.4) + wob * math.sin(x / 30 - t * 14) * math.exp(-abs(x - CX) / 300))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, SURF, 0, TBOT); g.add_color_stop_rgba(0, *WATER, 0.55 * a); g.add_color_stop_rgba(1, *WATER_D, 0.72 * a)
    ctx.set_source(g); ctx.fill(); ctx.restore()
    ctx.save(); inner(ctx); ctx.clip()
    ctx.move_to(0, SURF)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, SURF + 5 * math.sin(x / 55 + t * 2.4) + wob * math.sin(x / 30 - t * 14) * math.exp(-abs(x - CX) / 300))
    ctx.set_source_rgba(*FOAM, 0.9 * a); ctx.set_line_width(6); ctx.stroke(); ctx.restore()

def tub_front(ctx, a=1.0):
    # borde del canto y contorno
    rrect(ctx, TX0 - 44, TRIM - 16, TX1 - TX0 + 88, 34, 17); ctx.set_source_rgba(*PORC, a); ctx.fill_preserve()
    ctx.set_source_rgba(*PORC_S, a); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(TX0 - 26, TRIM + 18); ctx.line_to(TX0, TBOT - 120); ctx.arc_negative(TX0 + 120, TBOT - 120, 120, math.pi, math.pi / 2)
    ctx.line_to(TX1 - 120, TBOT); ctx.arc_negative(TX1 - 120, TBOT - 120, 120, math.pi / 2, 0); ctx.line_to(TX1 + 26, TRIM + 18)
    ctx.set_source_rgba(*PORC_S, a); ctx.set_line_width(5); ctx.stroke()
    # grifo
    ctx.set_source_rgba(0.80, 0.82, 0.86, a)
    rrect(ctx, TX1 - 40, TRIM - 120, 26, 110, 10); ctx.fill()
    ctx.move_to(TX1 - 27, TRIM - 110); ctx.arc_negative(TX1 - 80, TRIM - 110, 53, 0, math.pi); ctx.set_line_width(22); ctx.stroke()
    ctx.arc(TX1 - 133, TRIM - 102, 13, 0, 2 * math.pi); ctx.fill()
    # rótulo del agua
    tag(ctx, "AGUA = 1 g/cm³", TX0 + 95, SURF + 48, 30, PLUM, WHITE, a * 0.92, pad=20)

def drop_y(t, td, r, sink):
    """Posición vertical del planeta: cae, choca y se hunde en 'sink' segundos."""
    y0 = 620; ysurf = SURF; yb = FLOOR_Y - r
    if t < td: return None
    u = (t - td) / FALL
    if u < 1: return y0 + (ysurf - y0) * u * u
    s = (t - td - FALL) / sink
    return ysurf + (yb - ysurf) * eio(s ** 0.8) if s < 1 else yb

def splash_fx(ctx, t, ti, x, a=1.0):
    u = (t - ti) / 0.7
    if not 0 <= u <= 1: return
    for i in range(12):
        ang = math.pi * (0.12 + 0.76 * i / 11); v = 300 + 120 * ((i * 37) % 5) / 5
        px = x + math.cos(ang) * v * u * 0.9; py = SURF - math.sin(ang) * v * u + 520 * u * u
        ctx.arc(px, py, 10 * (1 - u) + 3, 0, 2 * math.pi); ctx.set_source_rgba(*FOAM, (1 - u) * a); ctx.fill()

def bubbles(ctx, t, ti, x, ybot, dur=1.8):
    for i in range(7):
        u = ((t - ti) - i * 0.18) / dur
        if not 0 <= u <= 1: continue
        by = ybot - (ybot - SURF - 6) * u; bx = x + 24 * math.sin(u * 7 + i) + (i - 3) * 9
        ctx.arc(bx, by, 6 + i % 3 * 2, 0, 2 * math.pi); ctx.set_source_rgba(*FOAM, 0.9 * (1 - u)); ctx.set_line_width(3); ctx.stroke()

def sat_float_y(t):
    rest = SURF + 1.255 * SAT_R * 0.9 - SAT_R * 0.9   # centro con 1,255 radios sumergidos
    if t < T_SDROP: return None
    u = (t - T_SDROP) / FALL
    if u < 1: return 560 + (SURF - 560) * u * u
    s = t - T_SDROP - FALL
    return rest + 70 * math.exp(-2.6 * s) * math.sin(s * 6.0 + 0.0) * (1 if s > 0 else 0) + 2.5 * math.sin(t * 2.4)

# ---------- matriz de puntos (764 Tierras de volumen, 95 de masa)
DOTC = (CX, 1010); DOTR = 300
_pts = []
_s = 18.6
for iy in range(-20, 21):
    for ix in range(-20, 21):
        px, py = ix * _s + (_s / 2 if iy % 2 else 0), iy * _s * 0.94
        if (px / 1.0) ** 2 + (py / 0.90) ** 2 <= (DOTR - 8) ** 2: _pts.append((px, py))
_pts.sort(key=lambda p: math.hypot(p[0], p[1] / 0.9))
_pts = _pts[:764]
_pts.sort(key=lambda p: (p[1], p[0]))
_rng = np.random.default_rng(7)
HEAVY = set(_rng.choice(len(_pts), 95, replace=False).tolist())

def dots_panel(ctx, t, a):
    if a <= 0: return
    rrect(ctx, 80, 470, 820, 1000, 50); ctx.set_source_rgba(*PLUM, a); ctx.fill()
    # silueta de Saturno
    ctx.save(); ctx.translate(*DOTC); ctx.scale(1, 0.90); ctx.arc(0, 0, DOTR, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*GOLD, 0.16 * a); ctx.fill_preserve(); ctx.set_source_rgba(*GOLD, 0.8 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(*DOTC); ctx.rotate(-0.18); ctx.scale(1, 0.24)
    ctx.arc(0, 0, DOTR * 1.42, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*GOLD, 0.45 * a); ctx.set_line_width(6); ctx.stroke()
    shown = int(764 * ease((t - T_WHY - 0.3) / 1.7))
    hv = ease((t - T_MASS) / 0.8)
    for i, (px, py) in enumerate(_pts[:shown]):
        x, y = DOTC[0] + px, DOTC[1] + py
        heavy = i in HEAVY
        if heavy or hv == 0:
            ctx.arc(x, y, 6.5, 0, 2 * math.pi)
            ctx.set_source_rgba(*((0.30, 0.62, 1.0) if not heavy else (0.30 + 0.66 * hv, 0.62 + 0.18 * hv, 1.0 - 0.6 * hv)), a); ctx.fill()
        else:
            ctx.arc(x, y, 6.5 - 2 * hv, 0, 2 * math.pi); ctx.set_source_rgba(0.30, 0.62, 1.0, a * (1 - 0.75 * hv)); ctx.set_line_width(2); ctx.stroke()
    # cifras
    c1 = int(764 * ease((t - T_WHY - 0.3) / 1.7))
    text(ctx, "OCUPA COMO", CX, 560, 50, "Anton", WHITE, a)
    text(ctx, f"{c1} TIERRAS", CX, 645, 84, "Anton", (0.45, 0.72, 1.0), a)
    if t > T_MASS:
        b = a * ease((t - T_MASS) / 0.4)
        c2 = int(95 * ease((t - T_MASS) / 0.9))
        text(ctx, f"PERO PESA COMO {c2}", CX, 1365, 66, "Anton", GOLD, b)
    if t > T_GAS:
        b = a * ease((t - T_GAS) / 0.4)
        rrect(ctx, 110, 1395, 760, 56, 28); ctx.set_source_rgba(1, 1, 1, 0.12 * b); ctx.fill()
        text(ctx, "Casi todo hidrógeno y helio: los gases más ligeros", CX, 1434, 32, "DM Sans", WHITE, b, bold=True, maxw=720)


# ---------- fotograma
CORE_TAG = []
def frame(ctx, t):
    CORE_TAG.clear()
    background(ctx, t)
    panel = fade(t, T_WHY, T_TRAP + 0.1, 0.4)
    scene = 1 - 0.0 * panel

    # ---------- títulos superiores
    if t < T_INTRO:
        a = 1.0 if t < T_INTRO - 0.3 else 1 - ease((t - (T_INTRO - 0.3)) / 0.3)
        text(ctx, "¿SATURNO FLOTARÍA", CX, 300, 96, "Anton", PLUM, a)
        text(ctx, "EN EL AGUA?", CX, 410, 112, "Anton", CORAL, a)
    elif t < T_ASK:
        a = fade(t, T_INTRO, T_ASK, 0.3)
        text(ctx, "PRIMERO, LOS DEMÁS", CX, 300, 84, "Anton", PLUM, a)
        text(ctx, "Más denso que el agua (más de 1) → se hunde", CX, 370, 34, "DM Sans", PLUM, a, bold=True)
        if t > 6.8: text(ctx, "Cuanto más se acerca a 1, más despacio baja", CX, 425, 34, "DM Sans", CORAL, a * ease((t - 7.0) / 0.4), bold=True)
    elif t < T_SDROP:
        a = fade(t, T_ASK, T_SDROP, 0.25)
        sc = pop((t - T_ASK) / 0.5)
        ctx.save(); ctx.translate(CX, 320); ctx.scale(sc, sc); text(ctx, "¿Y SATURNO?", 0, 0, 120, "Anton", PLUM, a); ctx.restore()
        text(ctx, "¿Tú qué dices?", CX, 400, 44, "DM Sans", CORAL, a, bold=True)
    elif t < T_WHY:
        a = fade(t, T_SDROP + 0.6, T_WHY + 0.2, 0.3)
        sc = pop((t - T_SDROP - 0.6) / 0.5)
        ctx.save(); ctx.translate(CX, 350); ctx.scale(sc, sc); text(ctx, "¡FLOTA!", 0, 0, 132, "Anton", CORAL, a); ctx.restore()
        text(ctx, "Densidad media: 0,69 g/cm³", CX, 420, 44, "DM Sans", PLUM, a, bold=True)
    elif t < T_TRAP:
        a = fade(t, T_WHY, T_TRAP, 0.3)
        text(ctx, "¿POR QUÉ ES TAN LIGERO?", CX, 330, 78, "Anton", PLUM, a)
    elif t < T_END:
        a = fade(t, T_TRAP, T_END, 0.3)
        text(ctx, "TRAMPA: 0,69 ES UNA MEDIA", CX, 290, 74, "Anton", CORAL, a)
        text(ctx, "No tiene superficie: en la bañera se desharía.", CX, 360, 34, "DM Sans", PLUM, a, bold=True)
        if t > T_TRAP + 1.6:
            b = a * ease((t - T_TRAP - 1.6) / 0.4)
            text(ctx, "El gas subiría y su núcleo, más denso,", CX, 412, 34, "DM Sans", PLUM, b, bold=True)
            text(ctx, "se iría al fondo.", CX, 458, 34, "DM Sans", PLUM, b, bold=True)
    else:
        a = ease((t - T_END) / 0.4)
        text(ctx, "¿QUÉ HABÍAS DICHO?", CX, 300, 100, "Anton", PLUM, a)
        text(ctx, "Escríbelo en comentarios", CX, 375, 40, "DM Sans", CORAL, a, bold=True)

    # ---------- escena de la bañera
    tub_back(ctx)
    drain = ease((t - T_END) / 0.8)          # al final, los planetas se van por el desagüe

    # planetas hundidos
    for name, dens, td, xr, r, sk in DROPS:
        y = drop_y(t, td, r, sk)
        if y is None or drain >= 1: continue
        rr = r * (1 - drain)
        if rr < 2: continue
        x = xr if y > SURF or name == "TIERRA" else CX + (xr - CX) * cl((y - 620) / (SURF - 620))
        PLANET[name](ctx, x, y + drain * 40, rr, t * 0.05)
    # Saturno
    sy = sat_float_y(t)
    if t < T_INTRO:   # flotando sobre la bañera (gancho)
        saturn(ctx, CX, 690 + 10 * math.sin(t * 2.2), SAT_R)
    elif t < T_ASK:   # espera en la balda, arriba a la derecha
        u = ease((t - T_INTRO) / 0.6)
        saturn(ctx, CX + (760 - CX) * u, 690 + (560 - 690) * u + 8 * math.sin(t * 2.2), SAT_R * (1 - 0.45 * u), )
    elif t < T_SDROP:
        u = ease((t - T_ASK) / 0.7)
        saturn(ctx, 760 + (CX - 760) * u, 560 + (705 - 560) * u + 6 * math.sin(t * 3), SAT_R * (0.55 + 0.45 * u))
    elif t < T_TRAP:
        saturn(ctx, CX, sy, SAT_R)
    elif t < T_END:
        u = ease((t - T_TRAP - 1.6) / 2.2)
        rest = sat_float_y(t)
        # el gas se dispersa hacia arriba y el núcleo cae
        for i in range(26):
            ang = i * 2.39; rad = SAT_R * (0.4 + 0.6 * ((i * 7) % 10) / 10)
            px = CX + math.cos(ang) * rad * (1 + 1.2 * u); py = rest + math.sin(ang) * rad * 0.8 - 260 * u * (0.5 + (i % 5) / 5)
            ctx.arc(px, py, 14 * (1 - 0.5 * u), 0, 2 * math.pi); ctx.set_source_rgba(*GOLD, 0.55 * u * (1 - 0.6 * u)); ctx.fill()
        saturn(ctx, CX, rest, SAT_R, core=ease((t - T_TRAP - 0.6) / 0.6), gas=1 - 0.85 * u)
        if u > 0:
            cy = rest + (FLOOR_Y - SAT_R * 0.28 - rest) * eio(u)
            cx_ = CX + (582 - CX) * eio(u)
            ctx.arc(cx_, cy, SAT_R * 0.28, 0, 2 * math.pi); ctx.set_source_rgb(0.45, 0.28, 0.20); ctx.fill()
            ctx.arc(cx_, cy, SAT_R * 0.28, 0, 2 * math.pi); ctx.set_source_rgb(*PLUM); ctx.set_line_width(4); ctx.stroke()
            if u > 0.3: CORE_TAG[:] = [cy, ease((u - 0.3) / 0.2)]
    else:   # bucle: vuelve a flotar sobre la bañera como al principio
        u = ease((t - T_END) / 1.0)
        saturn(ctx, CX, 690 + 14 * math.sin(t * 2.2) + (1 - u) * 300, SAT_R * u + 0.01)

    wob = 0.0
    for name, dens, td, xr, r, sk in DROPS:
        if 0 < t - td - FALL < 1.2: wob = max(wob, 14 * (1 - (t - td - FALL) / 1.2))
    if 0 < t - T_SDROP - FALL < 1.6: wob = max(wob, 16 * (1 - (t - T_SDROP - FALL) / 1.6))
    water(ctx, t, 1.0, wob)
    tub_front(ctx)
    if CORE_TAG and T_TRAP < t < T_END:
        tag(ctx, "NÚCLEO", 582, CORE_TAG[0] - 52, 30, CORAL, WHITE, CORE_TAG[1], pad=14)

    for name, dens, td, xr, r, sk in DROPS:
        splash_fx(ctx, t, td + FALL, CX + (xr - CX))
        bubbles(ctx, t, td + FALL + 0.1, xr, FLOOR_Y - r, sk + 0.6)
        y = drop_y(t, td, r, sk)
        if y is not None and y > SURF and drain < 0.5:
            la = ease((t - td - FALL - 0.2) / 0.3) * (1 - drain * 2)
            yt = min(y, FLOOR_Y - r) - r - 34
            tag(ctx, f"{name} {dens}", xr, max(SURF + 40, yt) if t < T_SDROP else yt, 30, PLUM, WHITE, la, pad=14)
    splash_fx(ctx, t, T_SDROP + FALL, CX)
    if T_SDROP + 1.0 < t < T_TRAP:
        tag(ctx, "SATURNO 0,69", CX + 250, SURF - 70, 34, CORAL, WHITE, ease((t - T_SDROP - 1.0) / 0.3), pad=16)

    # botones FLOTA / SE HUNDE (inicio, pregunta y final)
    for t0, t1 in ((0, T_INTRO), (T_ASK + 0.3, T_SDROP), (T_END + 0.3, DUR + 1)):
        if t0 <= t < t1:
            a = (1 - ease((t - (t1 - 0.25)) / 0.25)) if t0 == 0 else (fade(t, t0, t1, 0.25) if t1 < DUR else ease((t - t0) / 0.3))
            pul = 1 + 0.06 * math.sin(t * 7) if t0 > 0 and t1 < DUR else 1.0
            tag(ctx, "FLOTA", CX - 170, 520, 62, MINT, PLUM, a, sc=pul)
            tag(ctx, "SE HUNDE", CX + 150, 520, 62, CORAL, WHITE, a, sc=pul)
    if T_ASK + 0.3 < t < T_SDROP:   # cuenta atrás de 3 puntos
        for i in range(3):
            on = t > T_ASK + 0.6 + i * 0.85
            ctx.arc(CX - 50 + i * 50, 900, 14, 0, 2 * math.pi); ctx.set_source_rgba(*(CORAL if on else PORC_S), 1); ctx.fill()
    text(ctx, "Planetas no a escala", 860, 1455, 22, "DM Sans", PLUM, 0.55 * (1 - panel), align="r")

    dots_panel(ctx, t, panel)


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
