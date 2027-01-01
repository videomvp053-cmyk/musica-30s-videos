"""¿Puede una tapa cuadrada caerse por su agujero?  — En 30 Segundos
Diseño: la calle vista desde arriba. Asfalto, marco de acero, tapa de hierro fundido
y amarillo de obra. La tapa CAE al empezar y luego «tantea» el agujero.
Escenas: quiz SÍ/NO con cuenta atrás en un cono mientras la tapa gira sobre el hueco ·
respuesta a los 6,2 s: la tapa se pone de canto, se alinea con la diagonal y cae ·
por qué: diagonal = 1,41 × lado · la redonda: una barra de canto gira 360° y choca
siempre (mismo ancho) · además: rueda, encaja en cualquier posición, menos hierro ·
giro: el triángulo de Reuleaux también, girando entre dos placas · CTA de una palabra ·
vuelve a caer la tapa cuadrada (bucle).
Uso: python3 guiones/2027-01-01-1340-tapa-alcantarilla.py videos/2027-01-01-tapa-alcantarilla.mp4
"""
import sys, math, subprocess, wave, os
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.0
OUT = sys.argv[1]
WAV = OUT + ".wav"
rng = np.random.default_rng(7)

# ---------- paleta: asfalto, hierro y amarillo de obra ----------
ASPH = (0.17, 0.175, 0.19)
ASPH2 = (0.11, 0.115, 0.13)
IRON = (0.30, 0.28, 0.27)
IRON_HI = (0.46, 0.43, 0.40)
IRON_LO = (0.16, 0.15, 0.15)
RUST = (0.62, 0.33, 0.16)
STEEL = (0.62, 0.65, 0.68)
YEL = (1.00, 0.78, 0.16)
ORANGE = (1.00, 0.42, 0.10)
WHITE = (0.97, 0.96, 0.92)
INK = (0.07, 0.07, 0.08)
RED = (0.95, 0.22, 0.20)
GREEN = (0.35, 0.86, 0.45)
GREY = (0.60, 0.61, 0.64)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def win(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0.0
    return clamp((t - a) / fi) * clamp((b - t) / fo)
def mix(c1, c2, k): return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))

CX, CY = 488, 880          # centro de la escena (zona segura x 75-900)
HOLE = 340                 # lado / diámetro del agujero
LID = 360                  # lado / diámetro de la tapa (apoya en el reborde)
RIM = 420                  # marco de acero

# ---------- audio ----------
SR = 44100
n = int(SR * DUR); tt = np.arange(n) / SR
audio = np.zeros(n)
BEAT = 60 / 108

def put(t0, sig, vol):
    i0 = int(t0 * SR)
    if i0 >= n: return
    m = min(len(sig), n - i0)
    audio[i0:i0 + m] += sig[:m] * vol

def marimba(t0, f, vol=0.20):
    d = 0.6; x = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 22)
    s *= np.minimum(1, x / 0.003)
    put(t0, s, vol)

def bass(t0, f, d, vol=0.30):
    x = np.arange(int(d * SR)) / SR
    ph = (f * x) % 1.0
    s = (2 * np.abs(2 * ph - 1) - 1) * np.exp(-x * 3) * np.minimum(1, x / 0.01) * np.minimum(1, (d - x) / 0.03)
    put(t0, s, vol)

def kick(t0, vol=0.55):
    x = np.arange(int(0.3 * SR)) / SR
    f = 45 + 80 * np.exp(-x * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 11)
    put(t0, s, vol)

def rim_click(t0, vol=0.16):
    x = np.arange(int(0.05 * SR)) / SR
    s = rng.standard_normal(len(x)) * np.exp(-x * 90)
    s = np.diff(np.concatenate([[0], s]))
    put(t0, s, vol)

def woodblock(t0, f=1400, vol=0.30):
    x = np.arange(int(0.12 * SR)) / SR
    s = np.sin(2 * np.pi * f * x) * np.exp(-x * 45)
    put(t0, s, vol)

def clang(t0, f=180, vol=0.55, dec=3.0):
    d = 2.2; x = np.arange(int(d * SR)) / SR
    s = np.zeros(len(x))
    for k, (r, a) in enumerate([(1, 1.0), (2.76, 0.6), (5.40, 0.45), (8.93, 0.3), (13.3, 0.18)]):
        s += a * np.sin(2 * np.pi * f * r * x + k) * np.exp(-x * dec * (1 + 0.5 * k))
    s += rng.standard_normal(len(x)) * np.exp(-x * 60) * 0.6
    put(t0, s, vol)

def thud(t0, vol=0.5):
    x = np.arange(int(0.25 * SR)) / SR
    s = np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 25)) * x) * np.exp(-x * 14)
    put(t0, s, vol)

def whoosh(t0, d, vol=0.25, up=False):
    x = np.arange(int(d * SR)) / SR
    nz = rng.standard_normal(len(x))
    k = 12 if not up else 4
    nz = np.convolve(nz, np.ones(k) / k, mode="same")
    env = np.sin(np.pi * x / d) ** 2
    put(t0, nz * env, vol)

def bell(t0, vol=0.22):
    x = np.arange(int(1.5 * SR)) / SR
    s = np.sin(2 * np.pi * 1318.5 * x) * np.exp(-x * 3) + 0.5 * np.sin(2 * np.pi * 1975.5 * x) * np.exp(-x * 4)
    put(t0, s, vol)

def tick_metal(t0, vol=0.12):
    x = np.arange(int(0.08 * SR)) / SR
    s = np.sin(2 * np.pi * 3100 * x) * np.exp(-x * 60)
    put(t0, s, vol)

# progresión Am - F - G - E (compás = 4 tiempos)
CH = [(110.0, [440.0, 523.25, 659.26]), (87.31, [349.23, 440.0, 523.25]),
      (98.0, [392.0, 493.88, 587.33]), (82.41, [329.63, 415.30, 493.88])]
bar = 4 * BEAT
nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar
    root, tones = CH[b % 4]
    tense = 4.3 < t0 + 1 and t0 < 6.0
    bass(t0, root, BEAT * 1.4); bass(t0 + 2 * BEAT, root, BEAT * 0.9); bass(t0 + 3.5 * BEAT, root * 1.5, BEAT * 0.45, 0.2)
    pat = [0, 1, 2, 1, 0, 2, 1, 2]
    for k in range(8):
        tk = t0 + k * BEAT / 2
        if tk > DUR - 0.4: break
        if 4.6 < tk < 6.15: continue             # pausa de tensión antes de la respuesta
        marimba(tk, tones[pat[k]] * (2 if (k == 7 and b % 2) else 1), 0.16)
    for k in range(4):
        tk = t0 + k * BEAT
        if 4.6 < tk < 6.15 or tk > DUR - 0.3: continue
        if k in (0, 2): kick(tk, 0.45)
        else: rim_click(tk)

clang(0.34, 190, 0.6)                          # la tapa aterriza
thud(0.34, 0.6)
for k in range(5): woodblock(1.0 + k, 1500 if k < 4 else 1900, 0.28)   # cuenta atrás
whoosh(6.0, 0.35, 0.18, up=True)               # se pone de canto
bell(6.2)
whoosh(6.35, 0.9, 0.28)                        # cae
for k in range(4): clang(7.35 + k * 0.28, 150, 0.35 * (0.55 ** k), 5)   # golpe en el fondo con eco
for k in range(8): tick_metal(13.0 + k * 0.4, 0.13)   # la barra choca con el borde redondo
clang(16.3, 170, 0.45)
thud(16.3, 0.45)
whoosh(18.2, 1.3, 0.12)                        # rueda
bell(22.6, 0.16)
for k in range(10): tick_metal(23.0 + k * 0.42, 0.07)
whoosh(30.3, 0.7, 0.2)                         # vuelve a caer (bucle)

fade = np.minimum(1, tt / 0.02) * np.minimum(1, (DUR - tt) / 0.4)
audio = audio * fade
audio = audio / np.max(np.abs(audio)) * 0.88
wf = wave.open(WAV, "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
wf.writeframes((audio * 32767).astype("<i2").tobytes()); wf.close()

# ---------- dibujo ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)

# asfalto pre-dibujado (granos)
asph = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ac = cairo.Context(asph)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, *ASPH2); g.add_color_stop_rgb(0.45, *ASPH); g.add_color_stop_rgb(1, *ASPH2)
ac.set_source(g); ac.paint()
for _ in range(9000):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    v = rng.uniform(0.05, 0.38); r = rng.uniform(0.8, 2.6)
    ac.arc(x, y, r, 0, 2 * math.pi); ac.set_source_rgba(v, v, v + 0.02, rng.uniform(0.25, 0.7)); ac.fill()
# línea amarilla de la calzada, discontinua, a la derecha
for k in range(12):
    ac.rectangle(960, k * 180 + 20, 34, 110); ac.set_source_rgba(*YEL, 0.55); ac.fill()
# grietas
ac.set_line_width(2.2); ac.set_source_rgba(0.05, 0.05, 0.06, 0.6)
for sx, sy in [(120, 1540), (820, 640), (200, 560), (760, 1480)]:
    ac.move_to(sx, sy); x, y = sx, sy
    for _ in range(7):
        x += rng.uniform(-30, 30); y += rng.uniform(-25, 25); ac.line_to(x, y)
    ac.stroke()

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

def stext(s, x, y, size, col, a=1.0, fnt="Anton", bold=False, maxw=800):
    """texto con sombra dura, para que se lea sobre el asfalto"""
    text(s, x + 4, y + 5, size, INK, a * 0.85, fnt, bold, maxw=maxw)
    return text(s, x, y, size, col, a, fnt, bold, maxw=maxw)

def rrect(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def sign(s, x, y, size, fg, bgc, a=1.0, pad=26, fnt="Anton", bold=False, tilt=0.0):
    """cartel rectangular de obra"""
    if a <= 0: return
    font(fnt, size, bold); ex = ctx.text_extents(s)
    w = ex[4] + 2 * pad; h = size * 1.45
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    rrect(-w / 2 + 5, -h / 2 + 7, w, h, 10); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.fill()
    rrect(-w / 2, -h / 2, w, h, 10); ctx.set_source_rgba(*bgc, a); ctx.fill()
    text(s, 0, size * 0.36, size, fg, a, fnt, bold, maxw=None)
    ctx.restore()

def hazard_band(y, h, a, off):
    """franja amarilla y negra"""
    if a <= 0: return
    ctx.save(); ctx.rectangle(0, y, W, h); ctx.clip()
    ctx.set_source_rgba(*YEL, a); ctx.paint_with_alpha(1)
    ctx.set_source_rgba(*INK, a)
    for k in range(-2, 30):
        x = k * 70 + off % 70
        ctx.move_to(x, y + h); ctx.line_to(x + 35, y + h); ctx.line_to(x + 35 + h, y); ctx.line_to(x + h, y); ctx.close_path(); ctx.fill()
    ctx.restore()

# ----- formas -----
def hole_square(a=1.0, glow=0.0):
    s = RIM
    ctx.save(); ctx.translate(CX, CY)
    rrect(-s / 2 + 6, -s / 2 + 10, s, s, 14); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.fill()
    rrect(-s / 2, -s / 2, s, s, 14); ctx.set_source_rgba(*STEEL, a); ctx.fill()
    rrect(-s / 2 + 10, -s / 2 + 10, s - 20, s - 20, 10); ctx.set_source_rgba(0.42, 0.45, 0.48, a); ctx.fill()
    h = HOLE
    gr = cairo.RadialGradient(0, 0, 10, 0, 0, h * 0.75)
    gr.add_color_stop_rgba(0, 0.0, 0.0, 0.0, a); gr.add_color_stop_rgba(1, 0.07, 0.07, 0.08, a)
    ctx.rectangle(-h / 2, -h / 2, h, h); ctx.set_source(gr); ctx.fill()
    if glow > 0:
        ctx.rectangle(-h / 2, -h / 2, h, h); ctx.set_source_rgba(*YEL, glow * a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()

def hole_round(a=1.0):
    ctx.save(); ctx.translate(CX, CY)
    ctx.arc(6, 10, RIM / 2, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.fill()
    ctx.arc(0, 0, RIM / 2, 0, 2 * math.pi); ctx.set_source_rgba(*STEEL, a); ctx.fill()
    ctx.arc(0, 0, RIM / 2 - 10, 0, 2 * math.pi); ctx.set_source_rgba(0.42, 0.45, 0.48, a); ctx.fill()
    gr = cairo.RadialGradient(0, 0, 10, 0, 0, HOLE * 0.6)
    gr.add_color_stop_rgba(0, 0, 0, 0, a); gr.add_color_stop_rgba(1, 0.07, 0.07, 0.08, a)
    ctx.arc(0, 0, HOLE / 2, 0, 2 * math.pi); ctx.set_source(gr); ctx.fill()
    ctx.restore()

def lid_square(x, y, ang, sc=1.0, flat=1.0, a=1.0, lift=0.0):
    """tapa cuadrada vista desde arriba. flat<1 = girándose de canto (se estrecha en y local)."""
    L = LID * sc
    ctx.save(); ctx.translate(x + lift * 18, y + lift * 26)
    ctx.rotate(ang)
    # sombra
    ctx.save(); ctx.scale(1, max(flat, 0.07))
    rrect(-L / 2, -L / 2, L, L, 8 * sc); ctx.set_source_rgba(0, 0, 0, (0.35 + 0.25 * lift) * a); ctx.fill()
    ctx.restore()
    ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(1, max(flat, 0.07))
    rrect(-L / 2, -L / 2, L, L, 8 * sc)
    gr = cairo.LinearGradient(-L / 2, -L / 2, L / 2, L / 2)
    gr.add_color_stop_rgba(0, *IRON_HI, a); gr.add_color_stop_rgba(1, *IRON_LO, a)
    ctx.set_source(gr); ctx.fill()
    if flat > 0.25:
        # dibujo en relieve: rombos
        m = L * 0.08; step = (L - 2 * m) / 7
        for i in range(7):
            for j in range(7):
                cx = -L / 2 + m + step * (i + 0.5); cy = -L / 2 + m + step * (j + 0.5); r = step * 0.33
                ctx.move_to(cx, cy - r); ctx.line_to(cx + r, cy); ctx.line_to(cx, cy + r); ctx.line_to(cx - r, cy); ctx.close_path()
                ctx.set_source_rgba(*IRON_HI, 0.75 * a); ctx.fill_preserve()
                ctx.set_source_rgba(*IRON_LO, 0.7 * a); ctx.set_line_width(2); ctx.stroke()
        rrect(-L / 2 + m * 0.4, -L / 2 + m * 0.4, L - m * 0.8, L - m * 0.8, 6 * sc)
        ctx.set_source_rgba(*IRON_LO, 0.9 * a); ctx.set_line_width(5 * sc); ctx.stroke()
        # óxido
        for (px, py, pr) in [(0.3, -0.35, 0.09), (-0.32, 0.28, 0.07), (0.36, 0.33, 0.05)]:
            ctx.arc(px * L, py * L, pr * L, 0, 2 * math.pi); ctx.set_source_rgba(*RUST, 0.35 * a); ctx.fill()
    else:
        rrect(-L / 2, -L / 2, L, L, 8 * sc); ctx.set_source_rgba(*IRON_HI, a); ctx.fill()
    ctx.restore()

def lid_round(x, y, ang, sc=1.0, a=1.0, lift=0.0):
    R = LID / 2 * sc
    ctx.save(); ctx.translate(x + lift * 18, y + lift * 26)
    ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, (0.35 + 0.25 * lift) * a); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    gr = cairo.LinearGradient(-R, -R, R, R)
    gr.add_color_stop_rgba(0, *IRON_HI, a); gr.add_color_stop_rgba(1, *IRON_LO, a)
    ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.set_source(gr); ctx.fill()
    for k in (0.88, 0.62, 0.36):
        ctx.arc(0, 0, R * k, 0, 2 * math.pi); ctx.set_source_rgba(*IRON_LO, 0.85 * a); ctx.set_line_width(6 * sc); ctx.stroke()
        ctx.arc(-2, -2, R * k, 0, 2 * math.pi); ctx.set_source_rgba(*IRON_HI, 0.5 * a); ctx.set_line_width(2 * sc); ctx.stroke()
    for k in range(12):
        an = k * math.pi / 6
        ctx.move_to(math.cos(an) * R * 0.38, math.sin(an) * R * 0.38); ctx.line_to(math.cos(an) * R * 0.86, math.sin(an) * R * 0.86)
        ctx.set_source_rgba(*IRON_LO, 0.8 * a); ctx.set_line_width(5 * sc); ctx.stroke()
    ctx.arc(0, 0, R * 0.14, 0, 2 * math.pi); ctx.set_source_rgba(*IRON_HI, a); ctx.fill()
    ctx.arc(R * 0.3, -R * 0.45, R * 0.12, 0, 2 * math.pi); ctx.set_source_rgba(*RUST, 0.35 * a); ctx.fill()
    ctx.restore()

def edge_bar(x, y, ang, length, a=1.0, col=IRON_HI, th=26):
    """la tapa de canto vista desde arriba: una barra"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(-length / 2 + 5, -th / 2 + 8, length, th, 6); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.fill()
    rrect(-length / 2, -th / 2, length, th, 6)
    gr = cairo.LinearGradient(0, -th / 2, 0, th / 2)
    gr.add_color_stop_rgba(0, *col, a); gr.add_color_stop_rgba(1, *IRON_LO, a)
    ctx.set_source(gr); ctx.fill()
    ctx.restore()

def reuleaux_pts(w, n=50):
    R = w / math.sqrt(3)
    V = [(R * math.cos(-math.pi / 2 + k * 2 * math.pi / 3), R * math.sin(-math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
    pts = []
    for i in range(3):
        c = V[i]; p1 = V[(i + 1) % 3]; p2 = V[(i + 2) % 3]
        a1 = math.atan2(p1[1] - c[1], p1[0] - c[0]); a2 = math.atan2(p2[1] - c[1], p2[0] - c[0])
        d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n):
            an = a1 + d * k / n
            pts.append((c[0] + w * math.cos(an), c[1] + w * math.sin(an)))
    return np.array(pts), V
RPTS, RV = reuleaux_pts(300)

def countdown_cone(t):
    if not (1.0 <= t < 6.05): return
    k = int(t - 1.0); num = 5 - k; f = (t - 1.0) - k
    x, y = 800, 640
    pop = 1 + 0.18 * (1 - ease(f / 0.25))
    ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop)
    # cono visto de frente
    ctx.move_to(-62, 95); ctx.line_to(62, 95); ctx.line_to(22, -85); ctx.line_to(-22, -85); ctx.close_path()
    ctx.set_source_rgb(*ORANGE); ctx.fill()
    ctx.rectangle(-50, 30, 100, 24); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.rectangle(-80, 92, 160, 20); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()
    stext(str(num), x, y + 12, 86, WHITE, 1.0)

# ----- encabezados -----
def header(lines, y0, a, sizes, cols, lh=1.1, dy=0):
    y = y0 + dy
    for i, (s, sz, c) in enumerate(zip(lines, sizes, cols)):
        stext(s, CX, y, sz, c, a)
        y += (sizes[i + 1] if i + 1 < len(sizes) else sz) * lh

def frame(t):
    # temblor al aterrizar
    shake = 0.0
    for t0, amp in [(0.34, 14), (7.35, 6), (16.3, 10)]:
        if t0 <= t < t0 + 0.35: shake += amp * (1 - (t - t0) / 0.35) * math.sin((t - t0) * 90)
    ctx.identity_matrix()
    ctx.set_source_surface(asph, 0, 0); ctx.paint()
    ctx.translate(shake * 0.6, shake)

    # ======================= 0 - 6.2 : quiz =======================
    if t < 7.6:
        hole_square(1.0)
        if t < 6.0:
            if t < 0.34:                     # cae desde la cámara
                k = t / 0.34; sc = 1.75 - 0.75 * k * k; lift = 1 - k * k
                lid_square(CX, CY - 40 * (1 - k), 0.35 * (1 - k), sc, 1, 1, lift * 2.4)
            elif t < 1.1:                    # rebota y asienta
                b = math.sin((t - 0.34) / 0.76 * math.pi) * math.exp(-(t - 0.34) * 4)
                lid_square(CX, CY, 0.0, 1 + 0.03 * b, 1, 1, 0.2 * b)
            else:                            # la levantan y tantea el agujero girando
                u = t - 1.1
                lift = ease(u / 0.5) * 0.8
                ang = 0.35 * u + 0.25 * math.sin(u * 1.7)
                ox = 60 * math.sin(u * 1.3); oy = -35 * math.sin(u * 0.9)
                lid_square(CX + ox, CY - 30 * lift + oy, ang, 1 + 0.06 * lift, 1, 1, lift)
        else:
            # 6.0-6.3 se pone de canto y se alinea con la diagonal; 6.35-7.3 cae
            u = clamp((t - 6.0) / 0.3)
            ang0 = 0.35 * 4.9 + 0.25 * math.sin(4.9 * 1.7)
            ang = ang0 + (math.pi / 4 - ang0) * ease(u)
            flat = 1 - 0.93 * ease(u)
            fall = clamp((t - 6.35) / 0.95)
            sc = 1 - 0.75 * fall ** 1.6
            if fall < 1:
                ctx.save()
                if fall > 0: ctx.rectangle(CX - HOLE / 2, CY - HOLE / 2, HOLE, HOLE)
                else: ctx.rectangle(0, 0, W, H)
                ctx.clip()
                lid_square(CX, CY, ang, sc, flat, 1 - fall ** 3, 0)
                ctx.restore()
        # cabecera del quiz
        a_q = 1.0 if t < 6.0 else clamp(1 - (t - 6.0) / 0.25)
        if a_q > 0:
            hazard_band(150, 26, a_q, t * 60)
            header(["¿UNA TAPA CUADRADA", "PUEDE CAERSE", "POR SU AGUJERO?"], 265, a_q, [82, 82, 82], [WHITE, YEL, WHITE], lh=1.08)
            sign("SÍ", CX - 150, 1255, 92, INK, YEL, a_q, pad=60, tilt=-0.04)
            sign("NO", CX + 150, 1255, 92, INK, WHITE, a_q, pad=55, tilt=0.04)
            if t > 4.3:
                stext("¿TÚ QUÉ DICES?", CX, 1420, 62, YEL, win(t, 4.3, 6.0, 0.25, 0.2))
        countdown_cone(t)
        # respuesta
        a_r = win(t, 6.2, 7.75, 0.15, 0.3)
        if a_r > 0:
            k = back((t - 6.2) / 0.35)
            ctx.save(); ctx.translate(CX, 360); ctx.scale(k, k); ctx.translate(-CX, -360)
            sign("¡SÍ, SE CAE!", CX, 340, 120, INK, YEL, a_r, pad=40, tilt=-0.03)
            ctx.restore()
            stext("De canto, entra por la diagonal", CX, 1290, 52, WHITE, a_r, "DM Sans", True)

    # ======================= 7.6 - 12.3 : la diagonal =======================
    if 7.4 <= t < 12.6:
        a = win(t, 7.5, 12.6, 0.2, 0.35)
        if t >= 7.6: hole_square(1.0, glow=0.0)
        h = HOLE
        # diagonal que se dibuja
        kd = ease((t - 7.8) / 0.8)
        x0, y0 = CX - h / 2, CY + h / 2
        x1, y1 = x0 + h * kd, y0 - h * kd
        ctx.save(); ctx.set_dash([18, 12]); ctx.set_line_width(7)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.set_source_rgba(*YEL, a); ctx.stroke(); ctx.restore()
        # lado
        ks = ease((t - 8.2) / 0.5)
        ctx.move_to(CX - h / 2, CY + h / 2 + 46); ctx.line_to(CX - h / 2 + h * ks, CY + h / 2 + 46)
        ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(6); ctx.stroke()
        for xx in (CX - h / 2, CX - h / 2 + h * ks):
            ctx.move_to(xx, CY + h / 2 + 30); ctx.line_to(xx, CY + h / 2 + 62); ctx.stroke()
        if t > 8.5:
            sign("LADO = 1", CX, CY + h / 2 + 110, 46, INK, WHITE, a * clamp((t - 8.5) / 0.25))
        if t > 9.0:
            ctx.save(); ctx.translate(CX + 60, CY - 60); ctx.rotate(-math.pi / 4)
            sign("DIAGONAL = 1,41", 0, 0, 44, INK, YEL, a * clamp((t - 9.0) / 0.25))
            ctx.restore()
        # la tapa de canto entra y baila en la diagonal
        kb = ease((t - 9.6) / 0.6)
        if kb > 0:
            bob = 14 * math.sin((t - 9.6) * 5)
            bx = CX - 18 + bob * 0.7; by = CY + 18 + bob * 0.7
            ctx.save(); ctx.translate(0, -260 * (1 - kb)); edge_bar(bx, by, -math.pi / 4, LID, a); ctx.restore()
            if t > 10.2:
                for s in (-1, 1):            # huecos libres en las puntas
                    gx = CX + s * (h * 0.707 - 20); gy = CY - s * (h * 0.707 - 20)
                    ctx.arc(gx, gy, 20 + 6 * math.sin(t * 8), 0, 2 * math.pi)
                    ctx.set_source_rgba(*GREEN, 0.9 * a * clamp((t - 10.2) / 0.3)); ctx.set_line_width(5); ctx.stroke()
        header(["LA DIAGONAL MIDE", "UN 41 % MÁS QUE EL LADO"], 270, a, [84, 64], [WHITE, YEL])
        if t > 10.4:
            stext("La tapa de canto cabe de sobra", CX, 1440, 48, WHITE, a * clamp((t - 10.4) / 0.3), "DM Sans", True)

    # ======================= 12.3 - 18 : la redonda =======================
    if 12.3 <= t < 18.3:
        a = win(t, 12.3, 18.3, 0.35, 0.3)
        slide = (1 - ease((t - 12.3) / 0.5)) * 700
        ctx.save(); ctx.translate(slide, 0)
        hole_round(a)
        if t < 16.0:
            # la tapa redonda de canto: una barra que gira y siempre choca con el borde
            u = clamp((t - 12.8) / 3.2)
            ang = -math.pi / 4 + 2 * math.pi * eio(u)
            lift = 0.3
            edge_bar(CX, CY, ang, LID, a, col=IRON_HI)
            for s in (-1, 1):
                ex = CX + s * math.cos(ang) * HOLE / 2; ey = CY + s * math.sin(ang) * HOLE / 2
                pulse = 0.6 + 0.4 * math.sin(t * 20)
                for k in range(5):
                    sa = ang + k * 1.25 + t * 6
                    ctx.move_to(ex, ey); ctx.line_to(ex + math.cos(sa) * 26 * pulse, ey + math.sin(sa) * 26 * pulse)
                    ctx.set_source_rgba(*ORANGE, a * 0.9); ctx.set_line_width(4); ctx.stroke()
                ctx.arc(ex, ey, 9, 0, 2 * math.pi); ctx.set_source_rgba(*RED, a); ctx.fill()
            # regla del ancho
            ctx.save(); ctx.translate(CX, CY); ctx.rotate(ang)
            ctx.set_dash([10, 8]); ctx.move_to(-HOLE / 2, -40); ctx.line_to(HOLE / 2, -40)
            ctx.set_source_rgba(*YEL, a); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
        else:
            k = clamp((t - 16.0) / 0.3)
            lid_round(CX, CY, t * 0.2, 1.5 - 0.5 * k * k, a, (1 - k * k) * 2)
        ctx.restore()
        if t < 16.2:
            header(["¿Y SI ES REDONDA?"], 280, a, [92], [WHITE])
            if t > 13.2:
                stext("MIDE LO MISMO", CX, 400, 74, YEL, a * clamp((t - 13.2) / 0.3))
                stext("EN TODAS DIRECCIONES", CX, 480, 64, YEL, a * clamp((t - 13.4) / 0.3))
            if t > 14.0:
                sign("¡NUNCA CABE!", CX, 1300, 76, WHITE, RED, a * clamp((t - 14.0) / 0.25), tilt=0.03)
        else:
            header(["Y PESAN DE", "45 A 135 KG"], 280, a, [80, 110], [WHITE, YEL])
            stext("Mejor que no caigan al agujero", CX, 1300, 48, WHITE, a * clamp((t - 16.5) / 0.3), "DM Sans", True)

    # ======================= 18 - 22.3 : además =======================
    if 18.0 <= t < 22.6:
        a = win(t, 18.0, 22.6, 0.3, 0.3)
        header(["Y ADEMÁS…"], 280, a, [96], [WHITE])
        # 1) rueda: la tapa de canto vista de lado rodando por una franja
        ky = 560
        u = clamp((t - 18.2) / 1.6)
        rx = 150 + 650 * eio(u)
        ctx.rectangle(80, ky + 95, 820, 10); ctx.set_source_rgba(*STEEL, a * 0.7); ctx.fill()
        rot = (rx - 150) / 90
        ctx.save(); ctx.translate(rx, ky); ctx.rotate(rot)
        ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.set_source_rgba(*IRON, a); ctx.fill()
        ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.set_source_rgba(*IRON_LO, a); ctx.set_line_width(10); ctx.stroke()
        for k in range(6):
            an = k * math.pi / 3
            ctx.move_to(0, 0); ctx.line_to(math.cos(an) * 80, math.sin(an) * 80); ctx.set_source_rgba(*IRON_HI, a); ctx.set_line_width(7); ctx.stroke()
        ctx.restore()
        sign("1 · SE PUEDE HACER RODAR", CX, ky + 170, 46, INK, YEL, a * clamp((t - 18.4) / 0.25))
        # 2) encaja en cualquier posición
        if t > 19.6:
            a2 = a * clamp((t - 19.6) / 0.25)
            ctx.save(); ctx.translate(CX - 230, 1000); ctx.scale(0.42, 0.42); ctx.translate(-CX, -CY)
            hole_round(a2); lid_round(CX, CY, (t - 19.6) * 2.4, 1, a2, 0.3)
            ctx.restore()
            sign("2 · ENCAJA GIRADA COMO SEA", CX + 90, 1000, 38, INK, WHITE, a2, pad=18)
        # 3) menos hierro
        if t > 20.7:
            a3 = a * clamp((t - 20.7) / 0.25)
            bx, by, s = CX - 230, 1270, 150
            ctx.rectangle(bx - s / 2, by - s / 2, s, s); ctx.set_source_rgba(*RED, 0.5 * a3); ctx.fill()
            ctx.arc(bx, by, s / 2, 0, 2 * math.pi); ctx.set_source_rgba(*IRON_HI, a3); ctx.fill()
            sign("3 · GASTA MENOS HIERRO", CX + 90, 1270, 40, INK, WHITE, a3, pad=18)

    # ======================= 22.3 - 27.8 : giro Reuleaux =======================
    if 22.3 <= t < 28.0:
        a = win(t, 22.4, 28.0, 0.3, 0.3)
        if t < 23.6:
            header(["¿SOLO SIRVE", "EL CÍRCULO?"], 290, a, [92, 92], [WHITE, YEL])
        else:
            header(["¡NO! ESTE TRIÁNGULO", "TAMPOCO SE CAE"], 280, a, [80, 80], [WHITE, YEL])
        phi = (t - 22.4) * 1.1
        c, s = math.cos(phi), math.sin(phi)
        P = RPTS @ np.array([[c, s], [-s, c]])
        wy = P[:, 1].max() - P[:, 1].min()
        top = CY - 150
        dy = top - P[:, 1].min()
        dx = CX
        # placas del calibre
        for yy in (top, top + wy):
            ctx.rectangle(CX - 260, yy - (22 if yy == top else 0), 520, 22); ctx.set_source_rgba(*YEL, a); ctx.fill()
        ctx.rectangle(CX + 250, top - 22, 22, wy + 44); ctx.set_source_rgba(*YEL, a * 0.85); ctx.fill()
        ctx.move_to(P[0, 0] + dx, P[0, 1] + dy)
        for p in P[1:]: ctx.line_to(p[0] + dx, p[1] + dy)
        ctx.close_path()
        gr = cairo.LinearGradient(CX - 150, top, CX + 150, top + 300)
        gr.add_color_stop_rgba(0, *IRON_HI, a); gr.add_color_stop_rgba(1, *IRON_LO, a)
        ctx.set_source(gr); ctx.fill_preserve()
        ctx.set_source_rgba(*IRON_LO, a); ctx.set_line_width(6); ctx.stroke()
        # punto que marca el giro
        vx = RV[0][0] * c - RV[0][1] * s + dx; vy = RV[0][0] * s + RV[0][1] * c + dy
        ctx.arc(vx, vy, 10, 0, 2 * math.pi); ctx.set_source_rgba(*ORANGE, a); ctx.fill()
        if t > 23.6:
            sign("MISMO ANCHO AL GIRAR", CX, top + wy + 90, 46, INK, YEL, a * clamp((t - 23.6) / 0.25))
        if t > 24.6:
            stext("Triángulo de Reuleaux", CX, top + wy + 190, 54, WHITE, a * clamp((t - 24.6) / 0.3), "DM Sans", True)
        if t > 25.6:
            stext("Hay monedas y lápices con esta forma", CX, top + wy + 260, 40, GREY, a * clamp((t - 25.6) / 0.3), "DM Sans", True)

    # ======================= 27.8 - 31 : CTA y bucle =======================
    if t >= 27.8:
        a = clamp((t - 27.8) / 0.3)
        hole_square(a)
        if t < 30.3:
            u = t - 27.8
            lid_square(CX + 50 * math.sin(u * 1.4), CY - 30, 0.3 * math.sin(u), 1.05, 1, a, 0.8)
        else:
            k = clamp((t - 30.3) / 0.7)
            lid_square(CX, CY - 40 * k, 0.35 * k, 1.05 + 0.7 * k * k, 1, a, 0.8 + 1.6 * k)
        hazard_band(150, 26, a, t * 60)
        header(["¿QUÉ HABÍAS DICHO?"], 280, a, [84], [WHITE])
        stext("Escribe SÍ o NO", CX, 390, 70, YEL, a)
        sign("UNA SOLA PALABRA", CX, 1290, 48, INK, YEL, a)

    text("EN 30 SEGUNDOS", CX, 1700, 30, GREY, 0.75, "DM Sans", True)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    frame(i / FPS)
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
os.remove(WAV)
