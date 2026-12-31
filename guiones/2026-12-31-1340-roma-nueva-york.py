"""¿Qué está más al norte: Roma o Nueva York?  — En 30 Segundos
Diseño: vestíbulo art déco. Cada ciudad es un ascensor que sube por un edificio
cuyos pisos son grados de latitud. Indicador de aguja semicircular arriba.
Uso: python3 guiones/2026-12-31-1340-roma-nueva-york.py videos/2026-12-31-roma-nueva-york.mp4
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.0
OUT = sys.argv[1]
WAV = OUT + ".wav"

# ---------- paleta art déco ----------
BG = (0.055, 0.17, 0.17)      # verde petróleo
BG2 = (0.03, 0.10, 0.11)
BRASS = (0.86, 0.68, 0.33)
BRASS_D = (0.55, 0.40, 0.17)
CREAM = (0.98, 0.94, 0.84)
ROMA = (0.85, 0.30, 0.24)     # terracota
NY = (0.30, 0.62, 0.86)       # azul acero
INK = (0.08, 0.09, 0.10)
DIM = (0.62, 0.72, 0.68)
GREEN = (0.45, 0.85, 0.55)
RED = (0.95, 0.30, 0.30)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def win(t, a, b, fi=0.35, fo=0.35):
    return clamp((t - a) / fi) * clamp((b - t) / fo)

# ---------- escena: latitud -> y ----------
# cámara: grados por pantalla. y = Y0 - (lat - cam) * PX
PX = 150.0           # px por grado
YREF = 1160          # y de pantalla de la latitud 'cam'

def cam_at(t):
    # cámara centrada en 41 durante la pregunta; sube a ~47.5 para Londres; vuelve
    c = 41.0
    c += (48.5 - 41.0) * eio((t - 14.2) / 1.6)
    c -= (48.5 - 41.0) * eio((t - 27.6) / 1.4)
    return c

def ly(lat, cam): return YREF - (lat - cam) * PX

# coches: posiciones en latitud a lo largo del tiempo
def roma_lat(t):
    if t < 0.0: return 36
    if t < 1.2:  # sube disparado desde abajo
        return 38.6 + (41.3 - 38.6) * back(t / 1.2)
    if t < 6.1:  # titubea, cruzándose con NY, sin revelar
        return 41.3 + 0.9 * math.sin((t - 1.2) * 2.1)
    if t < 27.6:
        return 41.3 + 0.9 * math.sin(4.9 * 2.1) * (1 - ease((t - 6.1) / 0.5)) + (41.9 - 41.3) * ease((t - 6.1) / 0.5)
    return 41.9 - (41.9 - 35.0) * ease((t - 29.6) / 1.2)

def ny_lat(t):
    if t < 1.3:
        return 38.6 + (41.1 - 38.6) * back((t - 0.1) / 1.2)
    if t < 6.1:
        return 41.1 - 0.9 * math.sin((t - 1.3) * 2.1 + 0.4)
    if t < 27.6:
        s = 41.1 - 0.9 * math.sin(4.8 * 2.1 + 0.4)
        return s + (40.7 - s) * ease((t - 6.1) / 0.5)
    return 40.7 - (40.7 - 35.0) * ease((t - 29.5) / 1.2)

# ---------- música: swing de vibráfono en si bemol, 132 bpm ----------
SR = 44100
n = int(SR * DUR); tt = np.arange(n) / SR
audio = np.zeros(n)
BPM = 132; beat = 60 / BPM
nota = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(sig, start):
    s = int(start * SR)
    if s >= n: return
    e = min(n, s + len(sig)); audio[s:e] += sig[:e - s]

def vib(m, d, a=0.16):
    k = int(d * SR); x = np.arange(k) / SR; f = nota(m)
    trem = 1 + 0.25 * np.sin(2 * np.pi * 5.5 * x)
    env = np.exp(-x * 2.2) * np.minimum(1, x / 0.004)
    return a * env * trem * (np.sin(2 * np.pi * f * x) + 0.18 * np.sin(2 * np.pi * 4 * f * x) * np.exp(-x * 9))

def bass(m, d, a=0.22):
    k = int(d * SR); x = np.arange(k) / SR; f = nota(m)
    env = np.exp(-x * 4) * np.minimum(1, x / 0.01)
    return a * env * (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x))

def brush(a=0.05, d=0.12, seed=0):
    k = int(d * SR); r = np.random.default_rng(seed).standard_normal(k)
    x = np.arange(k) / SR
    return a * r * np.exp(-x * 25)

def ding(t0, hi=88, a=0.22):
    for i, m in enumerate([hi, hi - 4]):
        k = int(1.4 * SR); x = np.arange(k) / SR; f = nota(m)
        sig = a * np.exp(-x * 3) * (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x * 6))
        add(sig, t0 + i * 0.28)

def whoosh(t0, d=1.0, up=True, a=0.10):
    k = int(d * SR); x = np.arange(k) / SR
    r = np.random.default_rng(int(t0 * 10)).standard_normal(k)
    # filtrado sencillo (media móvil) con barrido
    env = np.sin(np.pi * x / d) ** 2
    f0 = np.linspace(200, 900, k) if up else np.linspace(900, 200, k)
    sig = a * env * r * 0.5 + a * env * np.sin(2 * np.pi * np.cumsum(f0) / SR) * 0.4
    add(sig, t0)

# progresión ii-V-I-vi en Bb: Cm7 F7 Bbmaj7 Gm7
chords = [[60, 63, 67, 70], [57, 60, 63, 65], [62, 65, 69, 70], [62, 65, 67, 70]]
roots = [48, 41, 46, 43]
walk = [[48, 51, 55, 53], [41, 45, 48, 47], [46, 50, 53, 52], [43, 47, 50, 49]]
mel = [74, 72, 70, 67, 69, 70, 72, 74, 77, 75, 74, 72, 70, 69, 67, 65]
bar = 4 * beat
nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar
    ci = b % 4
    for k in range(4):   # bajo andante
        add(bass(walk[ci][k], beat * 0.95), t0 + k * beat)
    for k in range(4):   # escobillas con swing
        add(brush(0.04, 0.10, b * 10 + k), t0 + k * beat)
        add(brush(0.025, 0.06, b * 10 + k + 5), t0 + k * beat + beat * 0.66)
    # acordes de vibráfono en el 2 y el 4 (comping)
    for k in (1, 3):
        for m in chords[ci]:
            add(vib(m, 0.9, 0.045), t0 + k * beat + (0.66 * beat if k == 3 else 0))
    # melodía: cuatro notas por compás con swing
    for k in range(4):
        m = mel[(b * 4 + k) % len(mel)]
        if (b * 4 + k) % 7 == 6: continue
        add(vib(m, 1.0, 0.11), t0 + k * beat + (0.08 if k % 2 else 0))

# efectos
whoosh(0.0, 1.2, True, 0.14)
for tk in [1.6, 2.6, 3.6, 4.6, 5.6]:   # cuenta atrás: tic de relé
    k = int(0.05 * SR); x = np.arange(k) / SR
    add(0.25 * np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 90), tk)
ding(6.2)
add(vib(82, 1.2, 0.12), 9.6); add(vib(82, 1.2, 0.12), 11.6)
whoosh(14.2, 1.6, True, 0.12)
ding(16.4, 91, 0.18)
add(vib(77, 1.0, 0.12), 18.4)
whoosh(21.0, 1.6, False, 0.08)
ding(25.0, 86, 0.15)
whoosh(29.5, 1.3, False, 0.14)

fade = np.minimum(1, tt / 0.05) * np.minimum(1, (DUR - tt) / 0.6)
audio *= fade
audio = np.tanh(audio * 1.3)
audio = audio / np.max(np.abs(audio)) * 0.85
wf = wave.open(WAV, "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
wf.writeframes((audio * 32767).astype("<i2").tobytes()); wf.close()

# ---------- dibujo ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)

def font(name, size, bold=False):
    ctx.select_font_face(name, 0, 1 if bold else 0); ctx.set_font_size(size)

def text(s, x, y, size, col, a=1.0, fnt="Anton", bold=False, align="c", maxw=None):
    font(fnt, size, bold)
    ex = ctx.text_extents(s)
    if maxw:
        while ex[4] > maxw and size > 16:
            size -= 2; font(fnt, size, bold); ex = ctx.text_extents(s)
    if align == "c": x0 = x - ex[4] / 2 - ex[0]
    elif align == "r": x0 = x - ex[4] - ex[0]
    else: x0 = x - ex[0]
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()
    return ex[4]

def rrect(x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def pill(s, x, y, size, fg, bgc, a=1.0, fnt="DM Sans", bold=True, pad=22):
    font(fnt, size, bold); ex = ctx.text_extents(s)
    w = ex[4] + 2 * pad; h = size * 1.55
    rrect(x - w / 2, y - h / 2, w, h, h / 2); ctx.set_source_rgba(*bgc, a); ctx.fill()
    text(s, x, y + size * 0.36, size, fg, a, fnt, bold)

SHAFT_X = [300, 660]   # centro de cada hueco de ascensor
SHAFT_W = 250

def background(t, cam):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *BG); g.add_color_stop_rgb(1, *BG2)
    ctx.set_source(g); ctx.paint()
    # rayos art déco desde arriba
    ctx.save()
    for i in range(-9, 10):
        ang = math.pi / 2 + i * 0.09
        ctx.move_to(W / 2, -200)
        ctx.line_to(W / 2 + math.cos(ang) * 2600, -200 + math.sin(ang) * 2600)
    ctx.set_source_rgba(*BRASS, 0.035); ctx.set_line_width(26); ctx.stroke()
    ctx.restore()

def building(t, cam, a=1.0):
    # paredes del edificio y pisos (grados)
    left, right = 120, 840
    ctx.set_source_rgba(0.02, 0.07, 0.08, 0.55 * a); ctx.rectangle(left, 0, right - left, H); ctx.fill()
    ctx.set_source_rgba(*BRASS, 0.9 * a); ctx.set_line_width(5)
    ctx.move_to(left, 0); ctx.line_to(left, H); ctx.move_to(right, 0); ctx.line_to(right, H); ctx.stroke()
    lo = int(cam - 9); hi = int(cam + 9)
    for d in range(lo, hi + 1):
        y = ly(d, cam)
        if y < -40 or y > H + 40: continue
        ctx.set_source_rgba(*BRASS, 0.35 * a); ctx.set_line_width(2)
        ctx.move_to(left, y); ctx.line_to(right, y); ctx.stroke()
        # placa con el número de piso (grado) a la derecha
        rrect(right + 14, y - 26, 132, 52, 10); ctx.set_source_rgba(*BRASS_D, 0.9 * a); ctx.fill()
        text(f"{d}°", right + 80, y + 15, 40, CREAM, a, "Anton")
        # medios grados
        y2 = ly(d + 0.5, cam)
        ctx.set_source_rgba(*BRASS, 0.12 * a); ctx.set_line_width(1)
        ctx.move_to(left, y2); ctx.line_to(right, y2); ctx.stroke()
    # rieles de los huecos
    for cx in SHAFT_X:
        ctx.set_source_rgba(*BRASS, 0.5 * a); ctx.set_line_width(3)
        for dx in (-SHAFT_W / 2 - 8, SHAFT_W / 2 + 8):
            ctx.move_to(cx + dx, 0); ctx.line_to(cx + dx, H); ctx.stroke()

def car(cx, lat, cam, col, name, sub, a=1.0, w=SHAFT_W, show_lat=None, door=0.0):
    y = ly(lat, cam)  # el suelo del coche marca la latitud (línea dorada)
    h = 230
    top = y - h
    # cable
    ctx.set_source_rgba(*DIM, 0.6 * a); ctx.set_line_width(3)
    ctx.move_to(cx, -10); ctx.line_to(cx, top); ctx.stroke()
    # cabina
    rrect(cx - w / 2, top, w, h, 16); ctx.set_source_rgba(*col, a); ctx.fill()
    rrect(cx - w / 2, top, w, h, 16); ctx.set_source_rgba(*BRASS, a); ctx.set_line_width(6); ctx.stroke()
    # abanico art déco en la parte alta
    ctx.save(); ctx.rectangle(cx - w / 2 + 6, top + 6, w - 12, 60); ctx.clip()
    for i in range(7):
        ang = math.pi + (i + 0.5) * math.pi / 7
        ctx.move_to(cx, top + 66); ctx.line_to(cx + math.cos(ang) * 200, top + 66 + math.sin(ang) * 200)
    ctx.set_source_rgba(*CREAM, 0.35 * a); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
    ctx.set_source_rgba(*BRASS, a); ctx.set_line_width(3)
    ctx.move_to(cx - w / 2 + 6, top + 66); ctx.line_to(cx + w / 2 - 6, top + 66); ctx.stroke()
    # nombre
    text(name, cx, top + 140, 58 if len(name) < 8 else 46, CREAM, a, "Anton", maxw=w - 24)
    if sub: text(sub, cx, top + 186, 26, CREAM, 0.85 * a, "DM Sans", True, maxw=w - 20)
    # suelo dorado = marca de latitud
    ctx.set_source_rgba(*BRASS, a); ctx.rectangle(cx - w / 2 - 14, y - 4, w + 28, 10); ctx.fill()
    if show_lat:
        pill(f"{show_lat}", cx, y + 52, 36, INK, CREAM, a * show_lat_alpha.get(name, 1.0), "Anton", False, 18)

show_lat_alpha = {}

def indicator(t, val, a=1.0, label="", count=None):
    # indicador semicircular de aguja, como los de los ascensores antiguos
    cx, cy, r = W / 2, 640, 150
    ctx.save(); ctx.new_path()
    ctx.arc(cx, cy, r + 26, math.pi, 2 * math.pi); ctx.close_path()
    ctx.set_source_rgba(*INK, 0.92 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*BRASS, a); ctx.set_line_width(6); ctx.stroke()
    for i in range(11):
        ang = math.pi + i * math.pi / 10
        ctx.move_to(cx + math.cos(ang) * (r - 6), cy + math.sin(ang) * (r - 6))
        ctx.line_to(cx + math.cos(ang) * (r + 12), cy + math.sin(ang) * (r + 12))
    ctx.set_source_rgba(*BRASS, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    ang = math.pi + clamp(val) * math.pi
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ang) * (r - 8), cy + math.sin(ang) * (r - 8))
    ctx.set_source_rgba(*CREAM, a)
    ctx.set_line_width(7); ctx.stroke()
    ctx.arc(cx, cy, 16, 0, 2 * math.pi); ctx.set_source_rgba(*BRASS, a); ctx.fill()
    if count is not None:
        text(str(count), cx, cy - 52, 64, BRASS, a, "Anton")
    ctx.restore()

def caption_box(lines, y, a, size=58, cols=None, box=True, w=900):
    if a <= 0: return
    hgt = len(lines) * (size * 1.18) + 40
    if box:
        rrect(W / 2 - w / 2, y - size - 10, w, hgt, 22)
        ctx.set_source_rgba(*INK, 0.86 * a); ctx.fill()
        rrect(W / 2 - w / 2, y - size - 10, w, hgt, 22)
        ctx.set_source_rgba(*BRASS, a); ctx.set_line_width(3); ctx.stroke()
    for i, l in enumerate(lines):
        c = cols[i] if cols else CREAM
        text(l, W / 2, y + i * size * 1.18 + 6, size, c, a, "Anton", maxw=w - 50)

def frame(t):
    cam = cam_at(t)
    background(t, cam)
    building(t, cam)

    rl, nl = roma_lat(t), ny_lat(t)
    revealed = t >= 6.1

    # --- marcas de latitud de vecinos (Madrid, Chicago) 9-14 s ---
    a_nb = win(t, 9.0, 14.3, 0.4, 0.4)
    labs = []
    if a_nb > 0:
        # Chicago al nivel de Roma, Madrid al de Nueva York
        for lat, name, col, cx in [(41.9, "= CHICAGO 41,9°", ROMA, SHAFT_X[0]), (40.4, "MADRID 40,4°", NY, SHAFT_X[1])]:
            y = ly(lat, cam)
            ctx.set_source_rgba(*col, 0.9 * a_nb); ctx.set_line_width(4); ctx.set_dash([18, 12])
            ctx.move_to(130, y); ctx.line_to(830, y); ctx.stroke(); ctx.set_dash([])
            labs.append((name, col, cx, y + (118 if cx == SHAFT_X[0] else 82)))
    # --- frontera EE.UU.-Canadá (49°) 15.5-28 s ---
    a_b = win(t, 15.2, 21.4, 0.5, 0.4)
    if a_b > 0:
        y = ly(49.0, cam)
        ctx.set_source_rgba(*RED, a_b); ctx.set_line_width(6); ctx.set_dash([24, 14])
        ctx.move_to(60, y); ctx.line_to(1020, y); ctx.stroke(); ctx.set_dash([])
        pill("FRONTERA EE.UU.–CANADÁ · 49°", W / 2 - 60, y + 40, 30, CREAM, RED, a_b)

    # --- coches principales ---
    show_lat_alpha["ROMA"] = clamp((t - 6.3) / 0.4)
    show_lat_alpha["NUEVA YORK"] = clamp((t - 6.5) / 0.4)
    a_main = 1 - win(t, 14.4, 27.7, 0.4, 0.4)
    car(SHAFT_X[0], rl, cam, ROMA, "ROMA", "ITALIA", a_main, show_lat="41,9°" if revealed else None)
    car(SHAFT_X[1], nl, cam, NY, "NUEVA YORK", "EE.UU.", a_main, show_lat="40,7°" if revealed else None)

    for name, col, cx, yy in labs:
        pill(name, cx, yy, 30, CREAM, col, a_nb)
    # --- Londres y Calgary 15-27.6 s: suben por los mismos huecos, más arriba ---
    a_lc = win(t, 14.6, 27.9, 0.3, 0.5)
    if a_lc > 0:
        lond = 38 + (51.5 - 38) * back((t - 14.8) / 1.6)
        calg = 38 + (51.0 - 38) * back((t - 15.4) / 1.6)
        show_lat_alpha["LONDRES"] = clamp((t - 16.5) / 0.4)
        show_lat_alpha["CALGARY"] = clamp((t - 17.2) / 0.4)
        car(SHAFT_X[0], lond, cam, (0.55, 0.30, 0.55), "LONDRES", "REINO UNIDO", a_lc, show_lat="51,5°" if t > 16.4 else None)
        car(SHAFT_X[1], calg, cam, (0.25, 0.48, 0.42), "CALGARY", "CANADÁ", a_lc, show_lat="51,0°" if t > 17.1 else None)

    # ---------- capa de textos ----------
    # cabecera (pregunta) 0-6.1 s
    a_q = 1.0 - clamp((t - 6.0) / 0.3)
    if a_q > 0:
        rrect(60, 120, W - 120, 170, 24); ctx.set_source_rgba(*INK, 0.9 * a_q); ctx.fill()
        rrect(60, 120, W - 120, 170, 24); ctx.set_source_rgba(*BRASS, a_q); ctx.set_line_width(4); ctx.stroke()
        text("¿QUÉ ESTÁ MÁS AL NORTE?", W / 2, 205, 74, CREAM, a_q, maxw=900)
        font("Anton", 50)
        text("ROMA", W / 2 - 70, 268, 50, ROMA, a_q, align="r")
        text("o", W / 2, 266, 40, DIM, a_q, "DM Sans", True)
        text("NUEVA YORK", W / 2 + 70, 268, 50, NY, a_q, align="l")
    # indicador con cuenta atrás 1.5-6 s
    if 1.0 <= t < 6.2:
        ai = clamp((t - 1.0) / 0.3) * (1 - clamp((t - 6.0) / 0.2))
        cnt = max(1, 5 - int(t - 1.5)) if t >= 1.5 else 5
        val = 0.5 + 0.42 * math.sin(t * 3.3)
        indicator(t, val, ai, count=cnt)
        pill("¿TÚ QUÉ DICES?", W / 2, 1450, 40, INK, BRASS, ai * (0.6 + 0.4 * math.sin(t * 6) ** 2))

    # respuesta 6.1-9 s
    a_r = win(t, 6.2, 9.0, 0.25, 0.35)
    if a_r > 0:
        s = back((t - 6.2) / 0.5)
        ctx.save(); ctx.translate(W / 2, 250); ctx.scale(0.6 + 0.4 * s, 0.6 + 0.4 * s); ctx.translate(-W / 2, -250)
        caption_box(["¡ROMA!", "UNOS 130 KM MÁS AL NORTE"], 250, a_r, 70, [ROMA, CREAM])
        ctx.restore()
    # vecinos 9-14 s
    if a_nb > 0:
        caption_box(["ROMA ESTÁ A LA ALTURA DE CHICAGO", "Y NUEVA YORK, A LA DE MADRID"], 220, a_nb, 50, [ROMA, NY])
    # Londres 15.8-21 s
    a_l = win(t, 16.8, 21.2, 0.4, 0.4)
    if a_l > 0:
        caption_box(["Y LONDRES SUPERA LA FRONTERA:", "MÁS AL NORTE QUE TODO EE.UU.", "(SIN CONTAR ALASKA)"], 210, a_l, 48, [CREAM, BRASS, DIM])
    # por qué 21.2-27.4 s
    a_w = win(t, 21.4, 27.5, 0.4, 0.4)
    if a_w > 0:
        caption_box(["ENTONCES, ¿POR QUÉ EUROPA", "TIENE INVIERNOS MÁS SUAVES?"], 210, a_w, 52)
        # olas del Atlántico y flechas de viento del oeste, en la parte baja
        base = 1280
        rrect(90, base - 150, 900, 310, 26); ctx.set_source_rgba(*INK, 0.85 * a_w); ctx.fill()
        rrect(90, base - 150, 900, 310, 26); ctx.set_source_rgba(*BRASS, a_w); ctx.set_line_width(3); ctx.stroke()
        for k in range(3):
            ctx.set_source_rgba(*NY, (0.9 - 0.25 * k) * a_w); ctx.set_line_width(7)
            for x in range(120, 961, 6):
                yy = base + 80 + k * 24 + 12 * math.sin(x / 38 - t * 3 + k)
                (ctx.move_to if x == 120 else ctx.line_to)(x, yy)
            ctx.stroke()
        for k in range(4):
            ph = ((t * 0.6 + k * 0.25) % 1.0)
            x0 = 130 + ph * 760; y0 = base - 112 + (k % 2) * 36
            ctx.set_source_rgba(*CREAM, a_w * math.sin(math.pi * ph)); ctx.set_line_width(6)
            ctx.move_to(x0, y0); ctx.line_to(x0 + 110, y0); ctx.stroke()
            ctx.move_to(x0 + 110, y0); ctx.line_to(x0 + 88, y0 - 16); ctx.move_to(x0 + 110, y0); ctx.line_to(x0 + 88, y0 + 16); ctx.stroke()
        text("EL ATLÁNTICO GUARDA CALOR", W / 2, base + 2, 40, CREAM, a_w * clamp((t - 22.2) / 0.4), "Anton")
        text("Y EL VIENTO DEL OESTE LO LLEVA A EUROPA", W / 2, base + 52, 32, BRASS, a_w * clamp((t - 23.2) / 0.4), "DM Sans", True, maxw=860)
        # termómetros de enero: Roma 13 °C de día / Chicago 0 °C (worldatlas)
        a_th = a_w * clamp((t - 24.4) / 0.4)
        if a_th > 0:
            pill("ENERO, DE DÍA:  ROMA ≈ 13 °C  ·  CHICAGO ≈ 0 °C", W / 2, 1050, 32, INK, CREAM, a_th)
    # CTA 27.4-31
    a_c = win(t, 27.6, 31.5, 0.35, 0.2)
    if a_c > 0:
        caption_box(["¿QUÉ HABÍAS DICHO?", "ESCRIBE ROMA O NUEVA YORK"], 240, a_c, 60, [CREAM, BRASS])
        pill("UNA SOLA PALABRA", W / 2, 440, 38, INK, BRASS, a_c)

    # marca
    text("EN 30 SEGUNDOS", W / 2, 1515 if False else 1720, 30, DIM, 0.75, "DM Sans", True)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    frame(i / FPS)
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
import os; os.remove(WAV)
