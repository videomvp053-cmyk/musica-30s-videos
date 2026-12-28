"""¿Por qué las abejas hacen hexágonos y no círculos?
Short «En 30 Segundos» · animales/geometría · «¿por qué tiene esta forma?»: prueba con círculos (huecos) →
solo 3 polígonos regulares teselan (el pentágono no) → pausa-quiz «¿cuál gasta menos cera?» → barras de
perímetro a igual superficie → por qué importa (miel → cera) → giro histórico (36 a. C. → 1999) → CTA de una palabra.
Diseño propio: fondo ámbar a sangre con panal tenue, celdas que se rellenan de miel, abeja geométrica genérica,
teselas que se montan pieza a pieza, cinta de pared que se «desenrolla» en barras, tarros que se vacían en un bloque.
Datos verificados:
- Solo triángulo, cuadrado y hexágono regulares cubren el plano sin huecos (geometría elemental).
- Igual área A=1: perímetro triángulo 4,559; cuadrado 4,000; hexágono 3,722 (≈7 % menos que el cuadrado).
- Círculos en su mejor empaquetado cubren π/(2√3) ≈ 90,7 % → ≈ 9 % de huecos.
- Teorema del panal: la malla hexagonal regular es la división del plano en regiones de igual área con menor
  perímetro total; primera mención en 36 a. C. (Varrón), demostrado en 1999 (Wikipedia, «Honeycomb theorem»; arXiv math/9906042).
- Cera: 6,66–8,80 kg de miel por 1 kg de cera (Wikipedia, «Beeswax», experimento de 1946) → «unos 7 kg».
Uso: python3 guiones/2026-12-28-1340-hexagonos-abejas.py videos/2026-12-28-hexagonos-abejas.mp4 [t1 t2 … para PNG]
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 32.0
OUT = sys.argv[1]
WAV = "/tmp/_hexagonos.wav"
CX = 500                      # eje de composición (la interfaz de Shorts tapa la derecha)

# ---------- paleta: ámbar a sangre + marrón cera + crema + baya
AMB0 = (0.99, 0.74, 0.10); AMB1 = (0.93, 0.52, 0.02)
HONEY = (1.0, 0.62, 0.05); HONEY_D = (0.80, 0.40, 0.0)
INK = (0.17, 0.09, 0.02); CREAM = (1.0, 0.97, 0.87); WAX = (0.99, 0.90, 0.60)
BERRY = (0.78, 0.10, 0.32); LEAF = (0.10, 0.45, 0.38)

# ---------- línea de tiempo
S1, S2, S3, S4, S5, S6, S7 = 3.6, 8.4, 13.2, 16.4, 21.6, 25.8, 29.2

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def pop(x):
    x = cl(x); return 1 + 0.12 * math.sin(math.pi * x) if x < 1 else 1.0
def fade(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))

# ---------- música original: bajo «zumbido» + staccato dórico a 120 ppm + tics de cuenta atrás
SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; au = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def blip(t0, m, amp=0.12, dec=9.0, ln=0.4, bright=0.5):
    a = int(t0 * SR); b = min(n, a + int(ln * SR))
    if a >= n: return
    x = tt[a:b] - t0; f = nota(m)
    sq = np.sign(np.sin(2 * np.pi * f * x)) * 0.25 * bright + np.sin(2 * np.pi * f * x)
    au[a:b] += amp * np.exp(-dec * x) * sq * np.minimum(1, x * 400)
def hat(t0, amp=0.035):
    a = int(t0 * SR); b = min(n, a + int(0.05 * SR)); r = np.random.default_rng(int(t0 * 1000))
    au[a:b] += amp * r.standard_normal(b - a) * np.exp(-90 * (tt[a:b] - t0))
beat = 0.5
dor = [62, 64, 65, 67, 69, 71, 72, 74]                        # re dórico
bass = [38, 38, 41, 43, 36, 36, 43, 41]
mel = [4, 2, 0, 2, 4, 4, 5, 4, 7, 5, 4, 2, 3, 1, 0, 1]
tb = 0.0; k = 0
while tb < DUR - 0.8:
    quiet = S3 + 0.2 < tb < S4 - 0.1
    bar = int(tb / 2)
    if k % 2 == 0: blip(tb, bass[bar % 8], 0.20 if not quiet else 0.08, 3.0, 0.9, 0.9)
    if not quiet:
        blip(tb + 0.25, dor[mel[k % 16]] + 12, 0.075, 12, 0.3)
        if k % 4 == 3: blip(tb + 0.375, dor[(mel[k % 16] + 2) % 8] + 12, 0.05, 14, 0.25)
        hat(tb + 0.25)
    k += 1; tb += beat
for i in range(3): blip(S3 + 0.4 + i * 0.95, 88, 0.10, 20, 0.2, 0)       # tic-tic-tic
for j, m in enumerate([74, 77, 81, 86]): blip(S4 + j * 0.08, m, 0.12, 4, 1.0, 0.2)   # acorde de la respuesta
# zumbido de abeja suave al principio y en el bucle final
buzz_env = np.clip(1 - np.abs(tt - 1.6) / 1.8, 0, 1) + np.clip(1 - np.abs(tt - 30.6) / 1.6, 0, 1)
f_b = 210 + 12 * np.sin(2 * np.pi * 7 * tt)
au += 0.035 * buzz_env * np.sin(2 * np.pi * np.cumsum(f_b) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt))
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

def poly(ctx, cx, cy, r, nside, rot=0.0):
    for i in range(nside):
        ang = rot + 2 * math.pi * i / nside
        (ctx.move_to if i == 0 else ctx.line_to)(cx + r * math.cos(ang), cy + r * math.sin(ang))
    ctx.close_path()

def tag(ctx, s, x, y, size, bg, fg, a=1.0, pad=26):
    if a <= 0: return
    ctx.select_font_face("Anton"); ctx.set_font_size(size); ex = ctx.text_extents(s)
    w = ex[4] + 2 * pad; h = size * 1.35
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2); ctx.set_source_rgba(*bg, a); ctx.fill()
    text(ctx, s, x, y + size * 0.36, size, "Anton", fg, a, maxw=2000)

def background(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *AMB0); g.add_color_stop_rgb(1, *AMB1); ctx.set_source(g); ctx.paint()
    r = 70; dx = r * math.sqrt(3); off = (t * 6) % (r * 3)
    ctx.set_line_width(3); ctx.set_source_rgba(*INK, 0.06)
    for row in range(-1, 20):
        for col in range(-1, 8):
            x = col * dx + (dx / 2 if row % 2 else 0); y = row * r * 1.5 + off - r * 3
            poly(ctx, x, y, r, 6, math.pi / 6); ctx.stroke()

def bee(ctx, x, y, s, t, ang=0.0, a=1.0):
    """Abeja geométrica genérica: cuerpo elíptico a rayas, dos alas translúcidas que baten."""
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    flap = 0.55 + 0.45 * math.sin(t * 60)
    for sx in (-1, 1):
        ctx.save(); ctx.translate(-6, -22); ctx.rotate(sx * 0.35 - 0.2); ctx.scale(1, flap)
        ctx.arc(0, -26, 26, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.75 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.5 * a); ctx.set_line_width(2.5); ctx.stroke(); ctx.restore()
    ctx.save(); ctx.scale(1.55, 1.0); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*HONEY, a); ctx.fill_preserve(); ctx.save(); ctx.clip()
    for sx in (-18, 2, 22):
        ctx.rectangle(sx, -40, 11, 80); ctx.set_source_rgba(*INK, a); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.scale(1.55, 1.0); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*INK, a); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(52, -2, 15, 0, 2 * math.pi); ctx.set_source_rgba(*INK, a); ctx.fill()                     # cabeza
    ctx.move_to(-46, 0); ctx.line_to(-60, 4); ctx.line_to(-46, 8); ctx.close_path(); ctx.fill()       # aguijón
    ctx.set_line_width(3)
    for sy in (-1, 1):
        ctx.move_to(60, -8); ctx.curve_to(70, -20 * sy - 6, 76, -22 * sy - 8, 82, -18 * sy - 10); ctx.stroke()
    ctx.restore()

def honeycomb(ctx, cx, cy, r, rows, cols, t, fill_t0, a=1.0):
    dx = r * math.sqrt(3); cells = []
    for row in range(rows):
        for col in range(cols):
            x = cx + (col - (cols - 1) / 2) * dx + (dx / 2 if row % 2 else 0) - dx / 4
            y = cy + (row - (rows - 1) / 2) * r * 1.5
            cells.append((x, y))
    for i, (x, y) in enumerate(cells):
        poly(ctx, x, y, r * 0.97, 6, math.pi / 6); ctx.set_source_rgba(*WAX, a); ctx.fill_preserve()
        ctx.set_source_rgba(*HONEY_D, a); ctx.set_line_width(6); ctx.stroke()
        lev = ease((t - fill_t0 - ((i * 7) % len(cells)) * 0.09) / 0.8)
        if lev > 0:
            ctx.save(); poly(ctx, x, y, r * 0.82, 6, math.pi / 6); ctx.clip()
            top = y + r - 2 * r * lev
            ctx.rectangle(x - r, top, 2 * r, 2 * r); ctx.set_source_rgba(*HONEY, a); ctx.fill()
            ctx.arc(x - r * 0.3, y - r * 0.3, r * 0.14, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.35 * a * lev); ctx.fill()
            ctx.restore()


# ---------- escenas
def sc_hook(ctx, t):
    a = 1 - ease((t - (S1 - 0.3)) / 0.3)
    text(ctx, "¿POR QUÉ LAS ABEJAS", CX, 300, 96, "Anton", INK, a)
    s = pop((t - 0.0) / 0.5)
    ctx.save(); ctx.translate(CX, 420); ctx.scale(s, s)
    text(ctx, "HACEN HEXÁGONOS?", 0, 0, 120, "Anton", CREAM, a)
    ctx.restore()
    honeycomb(ctx, CX, 860, 86, 4, 5, t, 0.3, a)
    tag(ctx, "Y NO CÍRCULOS", CX, 1310, 64, INK, CREAM, a * ease((t - 1.2) / 0.4))
    # abeja que recorre el panal en un ocho
    u = t * 1.4
    bx = CX + 300 * math.sin(u); by = 860 + 150 * math.sin(2 * u)
    ang = math.atan2(300 * math.cos(2 * u) * 2 * 0.5, 300 * math.cos(u)) * 0.4
    bee(ctx, bx, by, 1.15, t, ang, a)

def circle_centers(cx, cy, r, rows, cols):
    dx = 2 * r; out = []
    for row in range(rows):
        for col in range(cols):
            x = cx + (col - (cols - 1) / 2) * dx + (r if row % 2 else 0) - r / 2
            y = cy + (row - (rows - 1) / 2) * r * math.sqrt(3)
            out.append((x, y))
    return out

def sc_circles(ctx, t):
    lt = t - S1; a = ease(lt / 0.3) * (1 - ease((t - (S2 - 0.3)) / 0.3))
    text(ctx, "PRUEBA CON CÍRCULOS…", CX, 300, 92, "Anton", INK, a)
    r = 72; cx, cy = CX, 820
    box = (cx - 400, cy - 330, 800, 660)
    ctx.save(); rrect(ctx, *box, 30); ctx.set_source_rgba(*CREAM, 0.9 * a); ctx.fill(); ctx.restore()
    ctx.save(); rrect(ctx, *box, 30); ctx.clip()
    gaps = ease((lt - 2.4) / 0.6)
    if gaps > 0:   # los huecos se tiñen de baya (relleno suave, sin parpadeos)
        rrect(ctx, *box, 30); ctx.set_source_rgba(*BERRY, 0.85 * gaps * a); ctx.fill()
    cs = circle_centers(cx, cy, r, 5, 6)
    for i, (x, y) in enumerate(cs):
        d = ease((lt - 0.25 - i * 0.045) / 0.35)
        if d <= 0: continue
        yy = y - (1 - d) * 260
        ctx.arc(x, yy, r - 3, 0, 2 * math.pi); ctx.set_source_rgba(*WAX, a); ctx.fill_preserve()
        ctx.set_source_rgba(*HONEY_D, a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()
    text(ctx, "QUEDAN HUECOS", CX, 1260, 92, "Anton", BERRY if gaps < 0.5 else CREAM, a * ease((lt - 2.6) / 0.4))
    text(ctx, "≈ 9 % del espacio, desperdiciado", CX, 1345, 50, "DM Sans", INK, a * ease((lt - 3.0) / 0.4), bold=True)

def tiling(ctx, kind, cx, cy, sz, prog, a, bad=False):
    """Monta una tesela pieza a pieza (prog 0→1)."""
    pieces = []
    if kind == 3:
        h = sz * math.sqrt(3) / 2
        for row in range(-1, 2):
            for col in range(-2, 3):
                x0 = cx + col * sz / 2 + (sz / 2 if row % 2 else 0) * 0; y0 = cy + row * h
                up = (col + row) % 2 == 0
                pts = [(x0 - sz / 2, y0 + h / 2), (x0 + sz / 2, y0 + h / 2), (x0, y0 - h / 2)] if up else \
                      [(x0 - sz / 2, y0 - h / 2), (x0 + sz / 2, y0 - h / 2), (x0, y0 + h / 2)]
                pieces.append(pts)
    elif kind == 4:
        for row in range(-1, 2):
            for col in range(-1, 2):
                x0 = cx + col * sz; y0 = cy + row * sz
                pieces.append([(x0 - sz / 2, y0 - sz / 2), (x0 + sz / 2, y0 - sz / 2), (x0 + sz / 2, y0 + sz / 2), (x0 - sz / 2, y0 + sz / 2)])
    elif kind == 6:
        r = sz / math.sqrt(3); dx = sz
        for row in range(-1, 2):
            for col in range(-1, 2):
                x0 = cx + col * dx + (dx / 2 if row % 2 else 0) - (dx / 4 if row % 2 else 0) * 0
                if row % 2 and col == 1: continue
                y0 = cy + row * r * 1.5
                pieces.append([(x0 + r * math.cos(math.pi / 6 + i * math.pi / 3), y0 + r * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)])
    elif kind == 5:   # tres pentágonos alrededor de un vértice: sobra una cuña
        r = sz * 0.62
        for k in range(3):
            ang = -math.pi / 2 + k * 2 * math.pi * 108 / 360
            vx, vy = cx, cy
            # pentágono con un vértice en (cx,cy), girado ang
            c = (vx + r * math.cos(ang + math.radians(54)), vy + r * math.sin(ang + math.radians(54)))
            base = math.atan2(vy - c[1], vx - c[0])
            pieces.append([(c[0] + r * math.cos(base + i * 2 * math.pi / 5), c[1] + r * math.sin(base + i * 2 * math.pi / 5)) for i in range(5)])
    N = len(pieces)
    for i, pts in enumerate(pieces):
        d = ease(prog * N - i)
        if d <= 0: continue
        ox = sum(p[0] for p in pts) / len(pts); oy = sum(p[1] for p in pts) / len(pts)
        ctx.save(); ctx.translate(ox, oy); ctx.scale(d, d); ctx.translate(-ox, -oy)
        for j, (x, y) in enumerate(pts): (ctx.move_to if j == 0 else ctx.line_to)(x, y)
        ctx.close_path(); ctx.set_source_rgba(*(WAX if not bad else CREAM), a); ctx.fill_preserve()
        ctx.set_source_rgba(*(HONEY_D if not bad else INK), a); ctx.set_line_width(4); ctx.stroke(); ctx.restore()

def sc_tilings(ctx, t):
    lt = t - S2; a = ease(lt / 0.3) * (1 - ease((t - (S3 - 0.3)) / 0.3))
    text(ctx, "SOLO 3 FORMAS REGULARES", CX, 290, 86, "Anton", INK, a)
    text(ctx, "ENCAJAN SIN DEJAR HUECOS", CX, 385, 86, "Anton", CREAM, a)
    slots = [(3, 300, 630, "TRIÁNGULO"), (4, 700, 630, "CUADRADO"), (6, 300, 1110, "HEXÁGONO"), (5, 700, 1110, "PENTÁGONO")]
    for i, (kind, x, y, name) in enumerate(slots):
        st = 0.3 + i * 0.85
        pa = a * ease((lt - st) / 0.3)
        if pa <= 0: continue
        ctx.save(); rrect(ctx, x - 175, y - 175, 350, 350, 28); ctx.set_source_rgba(*INK, 0.85 * pa); ctx.fill_preserve(); ctx.clip()
        sz = {3: 120, 4: 105, 6: 110, 5: 135}[kind]
        tiling(ctx, kind, x, y - 15, sz, ease((lt - st) / 0.9), pa, bad=(kind == 5))
        if kind == 5:
            w = ease((lt - st - 0.75) / 0.35)
            if w > 0:   # cuña vacía de 36° marcada en baya
                ctx.new_path(); ctx.move_to(x, y - 15); r = 110
                a0 = -math.pi / 2 + 3 * 2 * math.pi * 108 / 360
                ctx.arc(x, y - 15, r * 0.9, a0, a0 + math.radians(36)); ctx.close_path()
                ctx.set_source_rgba(*BERRY, w * pa); ctx.fill()
        ctx.restore()
        ok = kind != 5
        text(ctx, name, x, y + 220, 44, "Anton", INK, pa)
        tag(ctx, "SÍ" if ok else "NO: SOBRA HUECO", x, y + 270, 34, LEAF if ok else BERRY, CREAM, pa * ease((lt - st - 0.8) / 0.3), pad=20)

def shape_area1(ctx, kind, cx, cy, A, a, col_fill, col_line):
    if kind == 3: s = math.sqrt(4 * A / math.sqrt(3)); r = s / math.sqrt(3); poly(ctx, cx, cy + r * 0.25, r, 3, -math.pi / 2)
    elif kind == 4: s = math.sqrt(A); ctx.rectangle(cx - s / 2, cy - s / 2, s, s)
    else: s = math.sqrt(2 * A / (3 * math.sqrt(3))); poly(ctx, cx, cy, s, 6, math.pi / 6)
    ctx.set_source_rgba(*col_fill, a); ctx.fill_preserve(); ctx.set_source_rgba(*col_line, a); ctx.set_line_width(8); ctx.stroke()

def sc_quiz(ctx, t):
    lt = t - S3; a = ease(lt / 0.3) * (1 - ease((t - (S4 - 0.2)) / 0.2))
    text(ctx, "MISMA SUPERFICIE.", CX, 300, 92, "Anton", INK, a)
    text(ctx, "¿CUÁL GASTA MENOS", CX, 410, 92, "Anton", CREAM, a)
    text(ctx, "CERA EN PAREDES?", CX, 515, 92, "Anton", CREAM, a)
    A = 50000
    for i, (kind, x) in enumerate([(3, 210), (4, 500), (6, 790)]):
        shape_area1(ctx, kind, x, 800, A, a * ease((lt - 0.2 - i * 0.15) / 0.3), WAX, HONEY_D)
        tag(ctx, "ABC"[i], x, 1000, 54, INK, CREAM, a * ease((lt - 0.4 - i * 0.15) / 0.3), pad=24)
    # anillo de cuenta atrás
    p = cl((lt - 0.4) / 2.85); num = max(1, 3 - int((lt - 0.4) / 0.95))
    ctx.set_line_width(14); ctx.set_source_rgba(*INK, 0.2 * a); ctx.arc(CX, 1200, 70, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*INK, a); ctx.arc(CX, 1200, 70, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - p)); ctx.stroke()
    text(ctx, str(num), CX, 1232, 88, "Anton", INK, a)
    text(ctx, "¿TÚ QUÉ DICES?", CX, 1370, 70, "Anton", INK, a)

def sc_reveal(ctx, t):
    lt = t - S4; a = ease(lt / 0.25) * (1 - ease((t - (S5 - 0.3)) / 0.3))
    text(ctx, "MIDE LAS PAREDES", CX, 290, 92, "Anton", INK, a)
    text(ctx, "Perímetro de cada forma con 1 m² de superficie", CX, 360, 38, "DM Sans", INK, a, bold=True)
    vals = [(3, "TRIÁNGULO", 4.559), (4, "CUADRADO", 4.000), (6, "HEXÁGONO", 3.722)]
    x0 = 300; full = 560
    for i, (kind, name, v) in enumerate(vals):
        y = 560 + i * 250
        st = 0.3 + i * 0.7
        pa = a * ease((lt - st) / 0.3)
        hexw = kind == 6
        shape_area1(ctx, kind, 175, y, 9000, pa, WAX if not hexw else HONEY, HONEY_D if not hexw else INK)
        g = ease((lt - st - 0.1) / 0.8)
        w = full * v / 4.6 * g
        rrect(ctx, x0, y - 38, max(1, w), 76, 38)
        ctx.set_source_rgba(*(INK if hexw else CREAM), pa); ctx.fill()
        text(ctx, name, x0, y - 58, 40, "Anton", INK, pa, align="l")
        val = f"{v * g:.2f} m".replace(".", ",")
        text(ctx, val, x0 + w - 18, y + 16, 46, "Anton", CREAM if hexw else INK, pa * g, align="r")
    win = ease((lt - 3.0) / 0.4)
    tag(ctx, "GANA EL HEXÁGONO", CX, 1330, 76, LEAF, CREAM, a * win)
    text(ctx, "≈ 7 % menos pared que el cuadrado, y sin huecos", CX, 1435, 40, "DM Sans", INK, a * ease((lt - 3.5) / 0.4), bold=True)

def jar(ctx, x, y, lev, a):
    rrect(ctx, x - 42, y - 60, 84, 120, 18); ctx.set_source_rgba(*CREAM, 0.9 * a); ctx.fill()
    if lev > 0:
        ctx.save(); rrect(ctx, x - 36, y - 54, 72, 108, 14); ctx.clip()
        ctx.rectangle(x - 40, y + 54 - 108 * lev, 80, 108); ctx.set_source_rgba(*HONEY, a); ctx.fill(); ctx.restore()
    rrect(ctx, x - 42, y - 60, 84, 120, 18); ctx.set_source_rgba(*INK, a); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, x - 48, y - 78, 96, 22, 8); ctx.set_source_rgba(*INK, a); ctx.fill()

def sc_wax(ctx, t):
    lt = t - S5; a = ease(lt / 0.3) * (1 - ease((t - (S6 - 0.3)) / 0.3))
    text(ctx, "¿Y POR QUÉ AHORRAR?", CX, 300, 92, "Anton", INK, a)
    text(ctx, "Porque la cera les sale carísima", CX, 375, 44, "DM Sans", INK, a, bold=True)
    for i in range(7):
        x = 170 + (i % 4) * 170 + (85 if i >= 4 else 0); y = 560 + (i // 4) * 190
        drain = ease((lt - 1.0 - i * 0.18) / 0.6)
        jar(ctx, x, y, 1 - drain, a * ease((lt - 0.1 - i * 0.06) / 0.25))
    # flecha
    fa = a * ease((lt - 0.9) / 0.3)
    ctx.set_source_rgba(*INK, fa); ctx.set_line_width(10)
    ctx.move_to(CX, 860); ctx.line_to(CX, 960); ctx.stroke()
    ctx.move_to(CX - 30, 940); ctx.line_to(CX, 985); ctx.line_to(CX + 30, 940); ctx.close_path(); ctx.fill()
    # bloque de cera que crece
    g = ease((lt - 1.4) / 1.6)
    if g > 0:
        bw, bh = 260 * g + 20, 150 * g + 10
        rrect(ctx, CX - bw / 2, 1110 - bh / 2, bw, bh, 18); ctx.set_source_rgba(*WAX, a); ctx.fill_preserve()
        ctx.set_source_rgba(*HONEY_D, a); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "1 kg DE CERA", CX, 1128, 52, "Anton", INK, a * ease((lt - 2.6) / 0.3), maxw=bw - 20)
    text(ctx, "≈ 7 kg DE MIEL", CX, 1290, 96, "Anton", CREAM, a * ease((lt - 2.8) / 0.3))
    text(ctx, "para fabricar 1 kg de cera", CX, 1360, 46, "DM Sans", INK, a * ease((lt - 3.0) / 0.3), bold=True)

def sc_history(ctx, t):
    lt = t - S6; a = ease(lt / 0.3) * (1 - ease((t - (S7 - 0.3)) / 0.3))
    text(ctx, "EL GIRO", CX, 290, 70, "Anton", CREAM, a)
    text(ctx, "Que el hexágono es la forma", CX, 370, 46, "DM Sans", INK, a, bold=True)
    text(ctx, "con menos borde para trozos iguales…", CX, 430, 46, "DM Sans", INK, a, bold=True)
    # línea del tiempo vertical con dos hitos
    ya, yb = 620, 1180
    g = ease((lt - 0.6) / 1.4)
    ctx.set_source_rgba(*INK, a); ctx.set_line_width(10)
    ctx.move_to(260, ya); ctx.line_to(260, ya + (yb - ya) * g); ctx.stroke()
    for (yy, big, small, st) in [(ya, "36 a. C.", "ya se sospechaba", 0.4), (yb, "1999", "por fin se demostró", 1.9)]:
        pa = a * ease((lt - st) / 0.3)
        ctx.arc(260, yy, 34, 0, 2 * math.pi); ctx.set_source_rgba(*(CREAM if st < 1 else LEAF), pa); ctx.fill_preserve()
        ctx.set_source_rgba(*INK, pa); ctx.set_line_width(8); ctx.stroke()
        text(ctx, big, 330, yy + 30, 110, "Anton", INK if st < 1 else CREAM, pa, align="l")
        text(ctx, small, 336, yy + 90, 44, "DM Sans", INK, pa, align="l", bold=True)
    mid = ease((lt - 1.0) / 0.5)
    text(ctx, "más de 2.000 años", 330, 915, 52, "Anton", INK, a * mid * 0.75, align="l")
    text(ctx, "Las abejas lo «sabían» mucho antes", CX, 1400, 42, "DM Sans", INK, a * ease((lt - 2.6) / 0.3), bold=True)
    bee(ctx, 780 + 20 * math.sin(t * 3), 640 + 14 * math.sin(t * 5), 0.8, t, 0.1, a)

def sc_cta(ctx, t):
    lt = t - S7; a = ease(lt / 0.3)
    text(ctx, "Y TÚ, ¿QUÉ HABÍAS DICHO?", CX, 330, 84, "Anton", INK, a)
    for i, (name, col, fg) in enumerate([("TRIÁNGULO", CREAM, INK), ("CUADRADO", CREAM, INK), ("HEXÁGONO", INK, CREAM)]):
        tag(ctx, name, CX, 560 + i * 150, 74, col, fg, a * ease((lt - 0.2 - i * 0.2) / 0.3))
    text(ctx, "Escríbelo en una palabra", CX, 1060, 54, "DM Sans", INK, a * ease((lt - 0.9) / 0.3), bold=True)
    honeycomb(ctx, CX, 1300, 60, 2, 7, t, S7 + 0.6, a * 0.95)
    bee(ctx, CX - 340 + lt * 220, 1180 - 30 * math.sin(lt * 4), 0.9, t, 0.0, a)


def frame(ctx, t):
    background(ctx, t)
    if t < S1: sc_hook(ctx, t)
    if S1 - 0.05 <= t < S2: sc_circles(ctx, t)
    if S2 - 0.05 <= t < S3: sc_tilings(ctx, t)
    if S3 - 0.05 <= t < S4: sc_quiz(ctx, t)
    if S4 - 0.05 <= t < S5: sc_reveal(ctx, t)
    if S5 - 0.05 <= t < S6: sc_wax(ctx, t)
    if S6 - 0.05 <= t < S7: sc_history(ctx, t)
    if t >= S7 - 0.05: sc_cta(ctx, t)
    # marca y progreso en celdillas
    text(ctx, "EN 30 SEGUNDOS", CX, 200, 30, "DM Sans", INK, 0.7, bold=True)
    nfill = t / DUR * 16
    for i in range(16):
        x = 140 + i * 48; y = 1530
        poly(ctx, x, y, 18, 6, math.pi / 6)
        f = cl(nfill - i)
        ctx.set_source_rgba(*INK, 0.18 + 0.72 * f); ctx.fill()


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
