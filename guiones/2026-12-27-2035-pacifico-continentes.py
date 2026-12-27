"""¿Caben todos los continentes dentro del Pacífico?
Short «En 30 Segundos» · geografía · quiz CABEN / NO CABEN + relleno a escala + giro (otra Antártida).
Diseño propio: cubeta-océano a escala (1 px² = superficie real), bloques-continente que caen y se encajan.
Datos: Pacífico ≈ 165,25 M km²; toda la tierra emergida ≈ 148,94 M km²; sobran ≈ 16,3 M km²;
Antártida ≈ 14,2 M km² (cabe en el hueco y sobran ≈ 2 M); Pacífico ≈ 32 % de la superficie terrestre
(WorldAtlas; NOAA Ocean Explorer: «más grande que todos los continentes juntos», «más del 30 %»).
Uso: python3 guiones/2026-12-27-2035-pacifico-continentes.py videos/2026-12-27-pacifico-continentes.mp4
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.0
OUT = sys.argv[1]
WAV = "/tmp/_pacifico.wav"

# ---------- paleta (mar nocturno + arena + coral)
SEA0 = (0.02, 0.10, 0.20); SEA1 = (0.01, 0.04, 0.10)
WATER = (0.05, 0.36, 0.52); WATER_D = (0.03, 0.22, 0.36)
SAND = (0.99, 0.86, 0.55); CORAL = (1.0, 0.45, 0.42); FOAM = (0.80, 0.96, 1.0)
WHITE = (0.97, 0.98, 1.0); DIM = (0.66, 0.78, 0.86); INK = (0.03, 0.07, 0.13)

# ---------- datos a escala
PAC = 165.25; LAND = 148.94
BX, BY, BW, BH = 90, 560, 900, 740           # cubeta = Pacífico
K = BW * BH / PAC                            # px² por millón de km²
raw = [("ASIA", 44.58), ("ÁFRICA", 30.37), ("AMÉRICA DEL NORTE", 24.71), ("AMÉRICA DEL SUR", 17.84),
       ("ANTÁRTIDA", 14.20), ("EUROPA", 10.18), ("OCEANÍA", 8.53)]
s = sum(a for _, a in raw)
areas = [(n, a * LAND / s) for n, a in raw]  # normalizado al total de tierra (incluye islas)
COLS = [(0.93, 0.66, 0.36), (0.97, 0.79, 0.40), (0.55, 0.78, 0.45), (0.38, 0.70, 0.52),
        (0.90, 0.95, 0.98), (0.80, 0.56, 0.75), (0.98, 0.58, 0.46)]
landW = BW * LAND / PAC
rows = [[0, 1], [2, 3], [4, 5, 6]]
rects = [None] * 7
y = BY
for r in rows:
    tot = sum(areas[i][1] for i in r); h = tot * K / landW; x = BX
    for i in r:
        w = areas[i][1] * K / h; rects[i] = (x, y, w, h); x += w
    y += h
gapX = BX + landW; gapW = BW - landW
antH = 14.2 * K / gapW
ANT2 = (gapX, BY + BH - antH, gapW, antH)

# ---------- línea de tiempo
T_DROP0, T_STEP = 7.2, 1.35
drops = [T_DROP0 + i * T_STEP for i in range(7)]       # 7.2 … 15.3
T_REVEAL = 16.9; T_TWIST = 20.0; T_ANT = 21.6; T_GLOBE = 24.6; T_END = 28.0


def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def bounce(x):
    x = max(0.0, min(1.0, x))
    if x < 0.7: return (x / 0.7) ** 2
    u = (x - 0.7) / 0.3; return 1 - 0.08 * math.sin(math.pi * u)
def fade(t, a, b, d=0.35): return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))


# ---------- música original: marimba pentatónica en compás de 3/4 + golpes graves al caer
SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; au = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(t0, m, amp=0.18, dec=5.0, ln=0.9):
    a = int(t0 * SR); b = min(n, a + int(ln * SR))
    if a >= n: return
    x = tt[a:b] - t0; f = nota(m)
    au[a:b] += amp * np.exp(-dec * x) * (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 4 * f * x) * np.exp(-12 * x))
beat = 60 / 104
pent = [62, 64, 66, 69, 71, 74, 76, 78]
bassline = [50, 50, 47, 45, 43, 43, 45, 47]
pat = [0, 2, 4, 3, 5, 4, 2, 1, 3, 5, 7, 6]
k = 0; tb = 0.0
while tb < DUR - 1:
    bar = int(tb / (3 * beat)); pos = k % 3
    if pos == 0: pluck(tb, bassline[bar % 8] - 12, 0.22, 2.5, 1.6)
    if tb < 4.6 or tb > 6.9:  # silencio parcial durante la pausa «¿tú qué dices?»
        pluck(tb, pent[pat[k % 12]], 0.12 if pos else 0.16)
        if k % 6 == 5: pluck(tb + beat / 2, pent[pat[(k + 3) % 12]], 0.07)
    k += 1; tb += beat
for i in range(3):  # tic de cuenta atrás
    pluck(4.7 + i * 0.75, 81, 0.12, 14, 0.3)
def thump(t0, f0=90, amp=0.45):
    a = int(t0 * SR); b = min(n, a + int(0.35 * SR)); x = tt[a:b] - t0
    au[a:b] += amp * np.exp(-11 * x) * np.sin(2 * np.pi * (f0 * x + 30 * (1 - np.exp(-20 * x))))
for d in drops: thump(d + 0.55)
thump(T_ANT + 0.6, 70, 0.55)
for j, m in enumerate([74, 78, 81, 86]): pluck(T_REVEAL + j * 0.09, m, 0.14, 4, 1.2)
au *= np.minimum(1, (DUR - tt) / 1.2); au = au / np.max(np.abs(au)) * 0.85
wv = wave.open(WAV, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((au * 32767).astype('<i2').tobytes()); wv.close()


# ---------- dibujo
def text(ctx, s, x, y, size, font, col, a=1.0, align="c", bold=False, maxw=900):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size); ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 18:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    x0 = x - ex[4] / 2 - ex[0] if align == "c" else (x - ex[0] if align == "l" else x - ex[4] - ex[0])
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s)


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()


def background(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *SEA0); g.add_color_stop_rgb(1, *SEA1); ctx.set_source(g); ctx.paint()
    for i in range(26):  # plancton lento
        x = (i * 397 + t * (8 + i % 5) * 3) % W; y = (i * 733 - t * (5 + i % 3) * 4) % H
        ctx.set_source_rgba(*FOAM, 0.08); ctx.arc(x, y, 2 + i % 3, 0, 2 * math.pi); ctx.fill()


def basin(ctx, t, a=1.0):
    ctx.save(); rrect(ctx, BX - 14, BY - 14, BW + 28, BH + 28, 26); ctx.set_source_rgba(*SAND, 0.9 * a); ctx.fill(); ctx.restore()
    g = cairo.LinearGradient(0, BY, 0, BY + BH); g.add_color_stop_rgba(0, *WATER, a); g.add_color_stop_rgba(1, *WATER_D, a)
    ctx.rectangle(BX, BY, BW, BH); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.rectangle(BX, BY, BW, BH); ctx.clip()
    ctx.set_line_width(3)
    for j in range(10):
        yy = BY + 40 + j * 74
        ctx.set_source_rgba(*FOAM, 0.16 * a)
        for x in range(BX, BX + BW + 1, 10):
            v = yy + 9 * math.sin(x / 55 + t * 1.6 + j)
            (ctx.move_to if x == BX else ctx.line_to)(x, v)
        ctx.stroke()
    ctx.restore()
    text(ctx, "OCÉANO PACÍFICO", BX + BW / 2, BY - 26, 34, "DM Sans", INK, a, bold=True)


def block(ctx, i, x, y, w, h, a=1.0, label=True):
    c = COLS[i if i < 7 else 4]
    rrect(ctx, x + 3, y + 3, w - 6, h - 6, 14); ctx.set_source_rgba(*c, a); ctx.fill_preserve()
    ctx.set_source_rgba(*INK, 0.55 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.save(); rrect(ctx, x + 3, y + 3, w - 6, h - 6, 14); ctx.clip()  # textura de relieve
    ctx.set_source_rgba(1, 1, 1, 0.18 * a)
    for p in range(0, int(w + h), 26):
        ctx.move_to(x + p, y); ctx.line_to(x + p - h, y + h)
    ctx.set_line_width(5); ctx.stroke(); ctx.restore()
    if label:
        name = areas[i][0] if i < 7 else "ANTÁRTIDA"
        sz = 40 if w > 300 else (32 if w > 200 else 26)
        if w < 170 and " " in name:
            parts = name.split(" ", 1)
            text(ctx, parts[0], x + w / 2, y + h / 2 - 4, sz, "Anton", INK, a, maxw=w - 16)
            text(ctx, parts[1].upper(), x + w / 2, y + h / 2 + sz, sz, "Anton", INK, a, maxw=w - 16)
        else:
            text(ctx, name, x + w / 2, y + h / 2 + sz * 0.35, sz, "Anton", INK, a, maxw=w - 16)


def pill(ctx, s, x, y, size, bg, fg, a=1.0):
    ctx.select_font_face("Anton"); ctx.set_font_size(size); ex = ctx.text_extents(s)
    w = ex[4] + size * 1.1; h = size * 1.5
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2); ctx.set_source_rgba(*bg, a); ctx.fill()
    ctx.move_to(x - ex[4] / 2 - ex[0], y + size * 0.36); ctx.set_source_rgba(*fg, a); ctx.show_text(s)


def counter(ctx, t):
    """Contador de tierra frente al Pacífico debajo de la cubeta."""
    filled = 0.0
    for i, d in enumerate(drops):
        filled += areas[i][1] * ease((t - d - 0.55) / 0.5)
    a = ease((t - T_DROP0) / 0.5) * (1 - ease((t - T_REVEAL - 0.6) / 0.3))
    if a <= 0: return
    y = 1375
    text(ctx, "TIERRA", 120, y, 34, "DM Sans", DIM, a, align="l", bold=True)
    text(ctx, f"{filled:5.1f}".replace(".", ",") + " M km²", 120, y + 62, 54, "Anton", SAND, a, align="l")
    text(ctx, "PACÍFICO", 960, y, 34, "DM Sans", DIM, a, align="r", bold=True)
    text(ctx, "165,3 M km²", 960, y + 62, 54, "Anton", FOAM, a, align="r")
    ctx.set_source_rgba(1, 1, 1, 0.15 * a); rrect(ctx, 120, y + 92, 840, 18, 9); ctx.fill()
    ctx.set_source_rgba(*SAND, a); rrect(ctx, 120, y + 92, 840 * filled / PAC, 18, 9); ctx.fill()


def globe(ctx, t, a):
    cx, cy, R = 540, 960, 300
    p = 0.324 * ease((t - T_GLOBE - 0.4) / 1.4)
    ctx.arc(cx, cy, R + 12, 0, 2 * math.pi); ctx.set_source_rgba(*SAND, 0.9 * a); ctx.fill()
    ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.set_source_rgba(0.12, 0.20, 0.30, a); ctx.fill()
    ctx.move_to(cx, cy); ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p); ctx.close_path()
    ctx.set_source_rgba(*WATER, a); ctx.fill()
    ctx.move_to(cx, cy); ctx.arc(cx, cy, R, -math.pi / 2 + 2 * math.pi * 0.324, -math.pi / 2 + 2 * math.pi * (0.324 + 0.292 * ease((t - T_GLOBE - 1.6) / 1.0))); ctx.close_path()
    ctx.set_source_rgba(*SAND, 0.85 * a); ctx.fill()
    text(ctx, f"{round(p * 100)} %", 690, 880, 88, "Anton", WHITE, a)
    text(ctx, "PACÍFICO", 690, 925, 32, "DM Sans", FOAM, a, bold=True)
    b = ease((t - T_GLOBE - 1.6) / 0.6) * a
    text(ctx, "29 %", 575, 1130, 70, "Anton", INK, b)
    text(ctx, "TODA LA TIERRA", 575, 1170, 28, "DM Sans", INK, b, bold=True)
    text(ctx, "39 %", 385, 910, 64, "Anton", DIM, b)
    text(ctx, "OTROS OCÉANOS", 385, 950, 26, "DM Sans", DIM, b, bold=True)


def frame(ctx, t):
    background(ctx, t)
    # --- título superior según la fase
    if t < 7.0:
        a = 1.0 if t < 6.7 else 1 - ease((t - 6.7) / 0.3)
        text(ctx, "¿CABEN TODOS LOS", 540, 280, 104, "Anton", WHITE, a)
        text(ctx, "CONTINENTES", 540, 400, 118, "Anton", SAND, a)
        text(ctx, "DENTRO DEL PACÍFICO?", 540, 500, 84, "Anton", WHITE, a)
    elif t < T_REVEAL:
        a = ease((t - 7.0) / 0.4) * (1 - ease((t - T_REVEAL + 0.3) / 0.3))
        text(ctx, "LO COMPROBAMOS", 540, 300, 96, "Anton", WHITE, a)
        text(ctx, "A ESCALA: 1 PÍXEL = 248 km²", 540, 380, 44, "DM Sans", DIM, a, bold=True)
        nm = next((areas[i][0] for i in range(6, -1, -1) if t >= drops[i]), "")
        text(ctx, nm, 540, 470, 64, "Anton", SAND, a)
    elif t < T_TWIST:
        a = ease((t - T_REVEAL) / 0.3) * (1 - ease((t - T_TWIST + 0.3) / 0.3))
        sc = 1 + 0.12 * math.sin(min(1, (t - T_REVEAL) / 0.5) * math.pi)
        ctx.save(); ctx.translate(540, 340); ctx.scale(sc, sc); text(ctx, "¡CABEN!", 0, 0, 150, "Anton", CORAL, a); ctx.restore()
        text(ctx, "Y SOBRAN 16 MILLONES DE km²", 540, 460, 58, "Anton", WHITE, a)
    elif t < T_GLOBE:
        a = ease((t - T_TWIST) / 0.3) * (1 - ease((t - T_GLOBE + 0.3) / 0.3))
        text(ctx, "EN EL HUECO QUE QUEDA…", 540, 300, 80, "Anton", WHITE, a)
        b = ease((t - T_ANT - 0.6) / 0.4) * a
        text(ctx, "¡CABE OTRA ANTÁRTIDA!", 540, 420, 86, "Anton", CORAL, b)
        text(ctx, "y aún sobran unos 2 millones de km²", 540, 490, 44, "DM Sans", DIM, b)
    elif t < T_END:
        a = ease((t - T_GLOBE) / 0.3) * (1 - ease((t - T_END + 0.3) / 0.3))
        text(ctx, "¿POR QUÉ?", 540, 300, 110, "Anton", SAND, a)
        text(ctx, "Solo el Pacífico cubre casi", 540, 400, 52, "DM Sans", WHITE, a, bold=True)
        text(ctx, "1/3 del planeta: más que toda la tierra", 540, 470, 46, "DM Sans", WHITE, a, bold=True)

    # --- cubeta y bloques (hasta el globo)
    ba = 1 - ease((t - T_GLOBE) / 0.4)
    if ba > 0:
        basin(ctx, t, ba)
        # bloques en espera (antes de caer) en la fase de gancho
        for i in range(7):
            x, y, w, h = rects[i]
            d = drops[i]
            if t < d:
                if t < 7.0:  # estante de espera, pequeño, sobre la cubeta (dentro de la cubeta, flotando)
                    sc = 0.42; col = i % 4; row = i // 4
                    wx = BX + 30 + col * 215 + (row * 100); wy = BY + 90 + row * 270 + 10 * math.sin(t * 2 + i)
                    ctx.save(); ctx.translate(wx, wy); ctx.scale(sc, sc); block(ctx, i, 0, 0, min(w, 440), min(h, 420), ba * 0.95, True); ctx.restore()
                continue
            p = bounce((t - d) / 0.6)
            yy = (BY - 420 - h) + (y - (BY - 420 - h)) * p
            ctx.save(); ctx.rectangle(BX, BY, BW, BH); ctx.clip()
            block(ctx, i, x, yy, w, h, ba); ctx.restore()
        if t >= T_REVEAL and t < T_ANT + 0.6:  # hueco brillante
            pul = 0.35 + 0.25 * math.sin((t - T_REVEAL) * 6)
            ctx.set_source_rgba(*CORAL, pul * ba); ctx.set_line_width(7)
            rrect(ctx, gapX + 4, BY + 4, gapW - 8, BH - 8, 12); ctx.stroke()
        if t >= T_ANT:
            p = bounce((t - T_ANT) / 0.6); x, y, w, h = ANT2
            yy = (BY - 600) + (y - (BY - 600)) * p
            ctx.save(); ctx.rectangle(BX, BY, BW, BH); ctx.clip()
            block(ctx, 7, x, yy, w, h, ba, label=False); ctx.restore()
            ctx.save(); ctx.translate(x + w / 2 + 12, yy + h / 2); ctx.rotate(-math.pi / 2)
            text(ctx, "OTRA ANTÁRTIDA", 0, 0, 40, "Anton", INK, ba * ease((t - T_ANT - 0.6) / 0.3)); ctx.restore()
    if t >= T_GLOBE and t < T_END + 0.4:
        globe(ctx, t, ease((t - T_GLOBE) / 0.4) * (1 - ease((t - T_END) / 0.4)))

    # --- botones del quiz y cuenta atrás
    if t < 7.0:
        a = ease((t - 0.2) / 0.3) * (1 - ease((t - 6.7) / 0.3))
        pill(ctx, "CABEN", 330, 1390, 70, SAND, INK, a)
        pill(ctx, "NO CABEN", 750, 1390, 70, CORAL, INK, a)
        if t > 4.5:
            b = ease((t - 4.5) / 0.3) * a
            text(ctx, "¿TÚ QUÉ DICES? ESCRÍBELO", 540, 1490, 46, "DM Sans", WHITE, b, bold=True)
            c = 3 - int((t - 4.5) / 0.75)
            if c >= 1:
                ctx.set_source_rgba(*INK, 0.75 * b); ctx.arc(540, 930, 120, 0, 2 * math.pi); ctx.fill()
                fr = ((t - 4.5) % 0.75) / 0.75
                ctx.set_source_rgba(*SAND, b); ctx.set_line_width(12)
                ctx.arc(540, 930, 120, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - fr)); ctx.stroke()
                text(ctx, str(c), 540, 975, 130, "Anton", WHITE, b)
    counter(ctx, t)
    if T_REVEAL <= t < T_GLOBE:
        a = ease((t - T_REVEAL - 0.9) / 0.4) * (1 - ease((t - T_GLOBE + 0.3) / 0.3))
        text(ctx, "Tierra: 148,9 M km²   ·   Pacífico: 165,3 M km²", 540, 1400, 38, "DM Sans", DIM, a, bold=True)
    # --- final (bucle con el gancho)
    if t >= T_END:
        a = ease((t - T_END) / 0.4)
        text(ctx, "Y TÚ, ¿QUÉ HABÍAS DICHO?", 540, 520, 84, "Anton", WHITE, a)
        pill(ctx, "CABEN", 330, 900, 84, SAND, INK, a)
        pill(ctx, "NO CABEN", 750, 900, 84, CORAL, INK, a)
        text(ctx, "Escríbelo en los comentarios", 540, 1130, 50, "DM Sans", DIM, a, bold=True)
        text(ctx, "y cuéntanos qué océano crees que es el 2.º", 540, 1200, 42, "DM Sans", DIM, a)
    # --- marca y barra
    ctx.set_source_rgba(1, 1, 1, 0.12); ctx.rectangle(90, 1560, 900, 8); ctx.fill()
    ctx.set_source_rgba(*SAND, 0.9); ctx.rectangle(90, 1560, 900 * t / DUR, 8); ctx.fill()
    text(ctx, "EN 30 SEGUNDOS", 540, 220 - 40, 32, "DM Sans", DIM, 0.75, bold=True)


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
