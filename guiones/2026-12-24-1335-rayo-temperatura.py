"""En 30 Segundos — Un rayo calienta el aire a unos 28.000 °C (ciencia, dato sorprendente con cifra grande)
Programa propio: dibuja un rayo fractal (desplazamiento de punto medio) sobre un cielo de tormenta violeta,
un termómetro gigante que sube por tres marcas (agua hirviendo, superficie del Sol, rayo), un zoom al
aire del rayo con moléculas de aire que se agitan, una onda de choque que se expande (el trueno) y un
paisaje con contador de segundos para calcular a qué distancia está la tormenta.
Paleta violeta tormenta + amarillo eléctrico + cian; música original: pulso grave en Re dórico a 96 ppm,
arpegio de campanas FM y retumbo de ruido filtrado como trueno (sin destellos rápidos: el brillo sube y baja suave).
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: NWS weather.gov/safety/lightning-temperature (el rayo puede calentar el aire hasta 50.000 °F,
5 veces más que la superficie del Sol); NWS Melbourne «What is lightning» (hasta 50.000 °F ≈ 28.000 °C en una
fracción de segundo; el aire se expande más rápido que el sonido, «literalmente explota»: eso es el trueno);
NOAA NSSL Severe Weather 101 (la expansión rápida del aire crea la onda sonora del trueno);
Omni Calculator (distancia en km ≈ segundos entre relámpago y trueno / 3; sonido 0,33-0,35 km/s).
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "rayo.mp4"
WAV = OUT + ".wav"

SKY0 = (0.10, 0.05, 0.20); SKY1 = (0.22, 0.12, 0.34); CLOUD = (0.30, 0.22, 0.42)
BOLT = (1.00, 0.97, 0.75); YEL = (1.00, 0.86, 0.20); CYAN = (0.45, 0.90, 1.00)
WHITE = (0.97, 0.96, 1.00); LILA = (0.78, 0.70, 0.95); HOT = (1.00, 0.45, 0.25); GROUND = (0.07, 0.04, 0.12)

ESC = [(0.0, 3.2), (3.2, 10.0), (10.0, 15.5), (15.5, 21.0), (21.0, 28.5), (28.5, 33.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ rayos fractales
def make_bolt(x0, y0, x1, y1, seed, rough=0.32, depth=7):
    rng = np.random.default_rng(seed)
    pts = [(x0, y0), (x1, y1)]; off = abs(y1 - y0) * rough
    for _ in range(depth):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            mx, my = (ax + bx) / 2, (ay + by) / 2
            new += [(mx + rng.uniform(-off, off), my + rng.uniform(-off, off) * 0.25), (bx, by)]
        pts = new; off *= 0.55
    branches = []
    for i in rng.choice(range(10, len(pts) - 20), 4, replace=False):
        bx, by = pts[i]; L = rng.uniform(140, 280); ang = rng.uniform(0.4, 1.0) * rng.choice([-1, 1])
        branches.append(make_simple(bx, by, bx + L * math.sin(ang), by + L * math.cos(ang), rng))
    return pts, branches

def make_simple(x0, y0, x1, y1, rng):
    pts = [(x0, y0), (x1, y1)]; off = math.hypot(x1 - x0, y1 - y0) * 0.25
    for _ in range(5):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            new += [((ax + bx) / 2 + rng.uniform(-off, off), (ay + by) / 2 + rng.uniform(-off, off)), (bx, by)]
        pts = new; off *= 0.55
    return pts

BIG = make_bolt(780, 800, 690, 1580, 11, 0.22)
SMALL = make_bolt(250, 560, 300, 1180, 5, 0.25, 6)

# ------------------------------------------------------------------ música (original, sintetizada)
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(24)
BEAT = 60 / 96
def tone(t0, m, amp, dur, kind="bell"):
    s = int(t0 * SR); e = min(n, s + int(dur * SR))
    if e <= s: return
    tt = t[s:e] - t0; f = nota(m)
    if kind == "bell":  # FM suave
        y = np.sin(2 * np.pi * f * tt + 1.8 * np.exp(-tt * 3) * np.sin(2 * np.pi * 3.5 * f * tt)) * np.exp(-tt * 2.6)
    else:  # bajo pulsado
        y = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 4) * np.minimum(1, tt / 0.01)
    out[s:e] += amp * y
bass = [38, 38, 41, 43]  # D D F G  (Re dórico)
arp = [62, 65, 69, 72, 71, 69, 65, 64]
for b in range(int(DUR / BEAT)):
    tb = b * BEAT
    if tb > DUR - 1: break
    tone(tb, bass[(b // 4) % 4], 0.35, 0.5, "bass")
    if b % 2 == 0 or tb > 15.5: tone(tb + BEAT / 2, arp[b % 8] + (12 if 21 < tb < 28 else 0), 0.10, 1.2)
def rumble(t0, dur, amp):
    s = int(t0 * SR); e = min(n, s + int(dur * SR)); N = e - s
    if N <= 0: return
    noise = rng.standard_normal(N)
    for k in (300, 300, 120): noise = np.convolve(noise, np.ones(k) / k, "same")
    tt = np.arange(N) / SR
    env = np.minimum(1, tt / 0.08) * np.exp(-tt * 1.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.7 * tt))
    out[s:e] += amp * noise / (np.max(np.abs(noise)) + 1e-9) * env
rumble(0.15, 3.0, 0.55); rumble(16.4, 4.0, 0.9); rumble(26.2, 2.4, 0.6)
rain = np.convolve(rng.standard_normal(n), [1, -1], "same") * 0.03
out += rain
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.8
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def text(s, x, y, size, font="Anton", col=WHITE, a=1.0, bold=False, maxw=900, glow=None):
    if a <= 0: return
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0]
    if glow:
        for r, ga in ((10, 0.10), (6, 0.18), (3, 0.3)):
            ctx.move_to(xx, y); ctx.text_path(s); ctx.set_source_rgba(*glow, ga * a)
            ctx.set_line_width(r * 2); ctx.set_line_join(1); ctx.stroke()
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def sky(tm, glow=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *[lerp(a, b, glow * 0.5) for a, b in zip(SKY0, LILA)])
    g.add_color_stop_rgb(1, *SKY1); ctx.set_source(g); ctx.paint()
    # nubes que derivan lentamente
    for i in range(9):
        cx = (i * 170 + tm * (12 + i * 3)) % 1400 - 160; cy = 60 + (i % 3) * 55
        ctx.set_source_rgba(*CLOUD, 0.55 + 0.25 * glow); ctx.arc(cx, cy, 110 + (i % 4) * 25, 0, 6.29); ctx.fill()

def path(pts):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)

def draw_bolt(b, a, grow=1.0, scale=1.0):
    pts, brs = b
    k = max(2, int(len(pts) * clamp(grow)))
    ctx.set_line_cap(1); ctx.set_line_join(1)
    for wdt, al, col in ((40, 0.06, LILA), (22, 0.12, YEL), (10, 0.35, YEL), (4.5, 1.0, BOLT)):
        ctx.set_source_rgba(*col, al * a); ctx.set_line_width(wdt * scale)
        path(pts[:k]); ctx.stroke()
        for br in brs:
            if grow >= 0.85:
                ctx.set_line_width(wdt * scale * 0.5); path(br); ctx.stroke()

def ground(a=1.0, y=1560):
    ctx.set_source_rgba(*GROUND, a); ctx.move_to(0, y)
    for x in range(0, W + 40, 40): ctx.line_to(x, y - 18 * math.sin(x / 140) - 10 * math.sin(x / 47))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()

def thermometer(x, ytop, ybot, level, a):
    # tubo
    ctx.set_source_rgba(*WHITE, 0.15 * a); rr = 34
    ctx.arc(x, ytop, rr, math.pi, 0); ctx.line_to(x + rr, ybot); ctx.line_to(x - rr, ybot); ctx.close_path(); ctx.fill()
    ctx.arc(x, ybot + 40, 62, 0, 6.29); ctx.fill()
    ctx.set_source_rgba(*WHITE, 0.6 * a); ctx.set_line_width(4)
    ctx.arc(x, ytop, rr, math.pi, 0); ctx.line_to(x + rr, ybot); ctx.stroke()
    ctx.move_to(x - rr, ytop); ctx.line_to(x - rr, ybot); ctx.stroke()
    # líquido
    yl = lerp(ybot, ytop, level)
    gr = cairo.LinearGradient(0, ybot, 0, ytop)
    gr.add_color_stop_rgb(0, *HOT); gr.add_color_stop_rgb(0.6, *YEL); gr.add_color_stop_rgb(1, *BOLT)
    ctx.set_source(gr); ctx.rectangle(x - 20, yl, 40, ybot - yl + 30); ctx.fill()
    ctx.arc(x, ybot + 40, 48, 0, 6.29); ctx.set_source_rgba(*HOT, a); ctx.fill()

def sun_icon(x, y, r, a, tm):
    for k in range(12):
        an = k * math.pi / 6 + tm * 0.4
        ctx.set_source_rgba(*YEL, 0.8 * a); ctx.set_line_width(5)
        ctx.move_to(x + (r + 6) * math.cos(an), y + (r + 6) * math.sin(an))
        ctx.line_to(x + (r + 18) * math.cos(an), y + (r + 18) * math.sin(an)); ctx.stroke()
    ctx.set_source_rgba(1, 0.7, 0.2, a); ctx.arc(x, y, r, 0, 6.29); ctx.fill()

def pot_icon(x, y, a, tm):
    ctx.set_source_rgba(*CYAN, a); ctx.rectangle(x - 34, y - 14, 68, 40); ctx.fill()
    ctx.rectangle(x - 44, y - 20, 88, 8); ctx.fill()
    for k in range(3):
        ph = (tm * 1.2 + k * 0.33) % 1
        ctx.set_source_rgba(*WHITE, 0.6 * (1 - ph) * a); ctx.arc(x - 20 + k * 20, y - 30 - ph * 40, 6, 0, 6.29); ctx.fill()

MOL = np.random.default_rng(7).uniform(0, 1, (70, 2))

def frame(tm):
    si = next((i for i, (a, b) in enumerate(ESC) if a <= tm < b), len(ESC) - 1)
    a0, b0 = ESC[si]; lt = tm - a0; last = si == len(ESC) - 1
    fa = ease(lt / 0.45) * (1 if last else 1 - smooth((tm - (b0 - 0.35)) / 0.35))
    if si == 0: fa = 1 - smooth((tm - (b0 - 0.35)) / 0.35)

    if si == 0:  # gancho: la cifra ya legible
        glow = 0.6 + 0.4 * math.exp(-lt * 1.2)
        sky(tm, glow * 0.6); ground(1)
        draw_bolt(BIG, fa * glow)
        text("UN RAYO CALIENTA EL AIRE A", 540, 330, 66, col=LILA, a=fa, maxw=920)
        text("28.000 °C", 540, 560, 230, col=WHITE, a=fa, glow=YEL)
        text("5 veces más que la superficie del Sol", 540, 700, 50, "DM Sans", YEL, fa, bold=True)
    elif si == 1:  # termómetro gigante
        sky(tm); ground(1, 1600)
        text("¿CUÁNTO ES ESO?", 540, 300, 104, col=YEL, a=fa)
        x, yt, yb = 300, 520, 1380
        lv = [(0.0, 0.004, 100), (1.6, 0.20, 5500), (3.4, 1.0, 28000)]  # (inicio, nivel, valor) escala lineal
        lev = 0.0
        for i, (st, l, v) in enumerate(lv):
            k = smooth((lt - st) / 1.4)
            if k > 0: lev = lerp(lv[i - 1][1] if i else 0, l, k)
        thermometer(x, yt, yb, lev, fa)
        marks = [("AGUA HIRVIENDO", "100 °C", 0.004, 0.2, pot_icon, CYAN),
                 ("SUPERFICIE DEL SOL", "≈ 5.500 °C", 0.20, 1.8, sun_icon, (1, 0.7, 0.2)),
                 ("AIRE DEL RAYO", "hasta 28.000 °C", 1.0, 3.8, None, BOLT)]
        for lab, val, l, st, icon, col in marks:
            g = ease((lt - st) / 0.5)
            if g <= 0: continue
            y = lerp(yb, yt, l)
            ctx.set_source_rgba(*col, g * fa); ctx.set_line_width(4)
            ctx.move_to(x + 40, y); ctx.line_to(x + 90, y); ctx.stroke()
            text(lab, 690, y - 10, 44, "DM Sans", col, g * fa, bold=True, maxw=560)
            text(val, 690, y + 50, 56, col=WHITE, a=g * fa, maxw=560)
            if icon is pot_icon: pot_icon(160, y + 10, g * fa, tm)
            elif icon is sun_icon: sun_icon(160, y, 36, g * fa, tm)
        if lt > 3.8:
            gg = ease((lt - 3.8) / 0.6) * (0.6 + 0.2 * math.sin(tm * 3))
            rg = cairo.RadialGradient(x, yt, 0, x, yt, 160); rg.add_color_stop_rgba(0, *BOLT, 0.6 * gg * fa); rg.add_color_stop_rgba(1, *YEL, 0)
            ctx.set_source(rg); ctx.arc(x, yt, 160, 0, 6.29); ctx.fill()
    elif si == 2:  # corte del canal: moléculas que se agitan
        sky(tm, 0.2)
        text("ZOOM AL AIRE DEL RAYO", 540, 290, 90, col=WHITE, a=fa)
        text("el aire conduce mal y la corriente lo calienta", 540, 365, 52, "DM Sans", LILA, fa, bold=True)
        heat = smooth((lt - 1.2) / 2.5)
        cx, cy, R = 540, 900, 360
        ctx.set_source_rgba(0.05, 0.02, 0.1, 0.6 * fa); ctx.arc(cx, cy, R, 0, 6.29); ctx.fill()
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, R)
        g.add_color_stop_rgba(0, *BOLT, 0.9 * heat * fa); g.add_color_stop_rgba(0.35, *YEL, 0.5 * heat * fa)
        g.add_color_stop_rgba(1, *HOT, 0.0); ctx.set_source(g); ctx.arc(cx, cy, R, 0, 6.29); ctx.fill()
        ctx.set_source_rgba(*LILA, fa); ctx.set_line_width(5); ctx.arc(cx, cy, R, 0, 6.29); ctx.stroke()
        for i, (u, v) in enumerate(MOL):
            ang = u * 6.283; rad = math.sqrt(v) * (R - 30)
            amp = 3 + 34 * heat * (1 - rad / R * 0.5)
            mx = cx + rad * math.cos(ang) + amp * math.sin(tm * (9 + i % 7) + i)
            my = cy + rad * math.sin(ang) + amp * math.cos(tm * (11 + i % 5) + i * 2)
            col = tuple(lerp(a, b, heat) for a, b in zip(CYAN, HOT))
            ctx.set_source_rgba(*col, fa); ctx.arc(mx, my, 13, 0, 6.29); ctx.fill()
        text("moléculas de aire", 540, 1330, 48, "DM Sans", CYAN, fa * (1 - smooth(heat * 2.5)), bold=True)
        text("¡en una fracción de segundo!", 540, 1330, 52, "DM Sans", YEL, fa * smooth((heat - 0.45) * 2.5), bold=True)
        text("El aire se calienta tanto que…", 540, 1450, 52, "DM Sans", WHITE, fa * ease((lt - 3.4) / 0.5), bold=True)
    elif si == 3:  # onda de choque = trueno
        sky(tm, 0.3); ground(1, 1600)
        draw_bolt(BIG, fa * (0.5 + 0.5 * math.exp(-max(0, lt - 0.6) * 0.8)), 1, 0.8)
        for k in range(5):
            r = (lt - 0.6 - k * 0.55) * 300
            if r <= 0: continue
            al = clamp(1 - r / 900) * fa
            ctx.set_source_rgba(*CYAN, al); ctx.set_line_width(10 - k)
            ctx.arc(740, 1150, r, 0, 6.29); ctx.stroke()
        text("¡EXPLOTA!", 540, 320, 150, col=YEL, a=fa * back((lt - 0.4) / 0.5), glow=HOT)
        text("se expande más rápido que el sonido", 540, 410, 50, "DM Sans", WHITE, fa * ease((lt - 1.0) / 0.5), bold=True)
        text("ESE ESTALLIDO", 540, 1330, 76, col=WHITE, a=fa * ease((lt - 2.4) / 0.5))
        text("ES EL TRUENO", 540, 1440, 110, col=CYAN, a=fa * ease((lt - 3.0) / 0.5), glow=CYAN)
    elif si == 4:  # truco: contar segundos
        sky(tm, 0); ground(1, 1250)
        text("TRUCO PARA TORMENTAS", 540, 290, 92, col=YEL, a=fa)
        text("cuenta segundos entre luz y trueno", 540, 365, 50, "DM Sans", WHITE, fa, bold=True)
        # rayo lejano a la izquierda, casa a la derecha
        draw_bolt(SMALL, fa * clamp(1 - max(0, lt - 1.2) * 0.25), ease((lt - 0.4) / 0.5), 0.55)
        hx, hy = 860, 1215
        ctx.set_source_rgba(*LILA, fa); ctx.rectangle(hx - 60, hy - 90, 120, 90); ctx.fill()
        ctx.move_to(hx - 80, hy - 90); ctx.line_to(hx, hy - 160); ctx.line_to(hx + 80, hy - 90); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*YEL, fa); ctx.rectangle(hx - 20, hy - 70, 40, 34); ctx.fill()
        # cada «segundo» del contador dura 0,7 s de vídeo; el trueno llega a los 6
        SEC = 0.7; t0 = 1.0
        cnt = int(clamp((lt - t0) / SEC, 0, 6))
        prog = clamp((lt - t0) / (6 * SEC))
        sx0, sx1 = 300, hx - 70
        for k in range(4):
            xx = lerp(sx0, sx1, prog) - k * 30
            if xx < sx0 or lt < t0: continue
            ctx.set_source_rgba(*CYAN, fa * (1 - k * 0.22)); ctx.set_line_width(6)
            ctx.arc(xx, 1050, 70 - k * 8, -0.7, 0.7); ctx.stroke()
        text(f"{cnt}", 540, 820, 200, col=WHITE, a=fa * (1 if lt > t0 else 0))
        text("segundos", 540, 890, 46, "DM Sans", LILA, fa * (1 if lt > t0 else 0), bold=True)
        arrive = ease((lt - t0 - 6 * SEC) / 0.5)
        text("6 s ÷ 3 = 2 km", 540, 1400, 100, col=YEL, a=fa * arrive, glow=HOT)
        text("el sonido recorre ~1 km cada 3 segundos", 540, 1480, 44, "DM Sans", WHITE, fa * ease((lt - t0 - 6 * SEC - 0.6) / 0.5), bold=True)
    else:  # cierre: pregunta para comentar
        sky(tm, 0.1); ground(1, 1600)
        draw_bolt(BIG, fa * 0.35, 1, 0.7)
        text("LA PRÓXIMA TORMENTA", 540, 420, 96, col=WHITE, a=fa)
        text("¡CUENTA!", 540, 580, 170, col=YEL, a=fa * back((lt - 0.3) / 0.6), glow=HOT)
        text("¿A cuántos km cayó", 540, 1250, 70, col=CYAN, a=fa * ease((lt - 1.0) / 0.5))
        text("el último rayo que oíste?", 540, 1340, 70, col=CYAN, a=fa * ease((lt - 1.2) / 0.5))
        text("Escríbelo en los comentarios", 540, 1430, 46, "DM Sans", WHITE, fa * ease((lt - 1.6) / 0.5), bold=True)

    # marca: barra de progreso con forma de chispa que recorre un cable
    p = tm / DUR
    ctx.set_source_rgba(*LILA, 0.3); ctx.set_line_width(4)
    ctx.move_to(110, 1760); ctx.line_to(970, 1760); ctx.stroke()
    ctx.set_source_rgba(*YEL, 0.95); ctx.move_to(110, 1760); ctx.line_to(110 + 860 * p, 1760); ctx.stroke()
    x = 110 + 860 * p
    ctx.move_to(x - 6, 1730); ctx.line_to(x + 10, 1756); ctx.line_to(x - 2, 1758); ctx.line_to(x + 8, 1790)
    ctx.line_to(x - 12, 1762); ctx.line_to(x + 0, 1760); ctx.close_path(); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1840, 34, "DM Sans", LILA, 0.85, bold=True)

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
