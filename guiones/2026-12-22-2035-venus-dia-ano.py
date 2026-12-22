"""En 30 Segundos — En Venus, ¿qué dura más: un día o un año? (quiz)
Programa propio: dibuja Venus, su órbita alrededor del Sol, su giro lento y retrógrado
y un amanecer por el oeste (cairo); música original de pad espacial + campanitas en La menor.
Uso: python3 este.py salida.mp4
Fuentes: NASA Science «Venus Facts» (rotación 243 días terrestres, órbita 225 días,
gira al revés: el Sol sale por el oeste), NASA Space Place «All About Venus»,
timeanddate.com (día solar ≈ 117 días terrestres)."""
import sys, math, subprocess, wave, random
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "venus.mp4"
WAV = OUT + ".wav"

# Paleta: noche violeta + azufre
BG1 = (0.04, 0.03, 0.10); BG2 = (0.17, 0.07, 0.24)
SUL = (1.00, 0.83, 0.38); SUL2 = (0.93, 0.62, 0.25)
CREAM = (1.0, 0.96, 0.86); LILA = (0.74, 0.66, 0.95)
MINT = (0.42, 0.95, 0.80); CORAL = (1.0, 0.45, 0.42)

ESC = [(0.0, 4.0), (4.0, 7.5), (7.5, 13.5), (13.5, 19.5), (19.5, 25.5), (25.5, 30.5), (30.5, 34.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ música
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
acordes = [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 56, 59, 64]]  # Am7 Fmaj7 G7 E
L = 3.0
for k in range(int(DUR / L) + 1):
    s = int(k * L * SR); e = min(n, int((k + 1.3) * L * SR))
    if s >= n: break
    tt = t[s:e] - k * L; env = np.minimum(1, tt / 1.0) * np.exp(-0.35 * tt)
    for j, m in enumerate(acordes[k % 4]):
        f = nota(m)
        out[s:e] += 0.035 * env * (np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.4 * tt + j))
                                    + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt))
    out[s:e] += 0.07 * env * np.sin(2 * np.pi * nota(acordes[k % 4][0] - 24) * tt)
def bell(t0, f, amp):
    s = int(t0 * SR); e = min(n, s + int(2.0 * SR))
    if s >= n: return
    tt = t[s:e] - t0
    out[s:e] += amp * np.exp(-2.5 * tt) * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-6 * tt))
random.seed(7); tb = 0.0
while tb < DUR - 1:
    if not (4.0 <= tb < 7.5):
        k = int(tb / L) % 4; m = random.choice(acordes[k]) + 12 * random.choice([1, 1, 2])
        bell(tb, nota(m), 0.07)
    tb += 0.75 if tb < 19.5 else 0.375
for i in range(7):  # tic-tac en la cuenta atrás
    tt0 = 4.2 + i * 0.5; s = int(tt0 * SR); e = s + int(0.05 * SR); x = t[s:e] - tt0
    out[s:e] += 0.18 * np.exp(-90 * x) * np.sin(2 * np.pi * (1800 if i % 2 == 0 else 1400) * x)
bell(19.6, nota(81), 0.20); bell(19.6, nota(88), 0.14)  # revelación
out *= np.minimum(1, (DUR - t) / 1.8); out = out / np.max(np.abs(out)) * 0.8
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
random.seed(3)
STARS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1, 3.2), random.uniform(0, 6.28)) for _ in range(170)]

def text(s, x, y, size, font="Anton", col=CREAM, a=1.0, bold=False, align="c", maxw=930):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 3; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0] if align == "c" else x - ex[0]
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def background(tm):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *BG1); g.add_color_stop_rgb(1, *BG2)
    ctx.set_source(g); ctx.paint()
    for x, y, r, ph in STARS:
        a = 0.35 + 0.25 * math.sin(tm * 0.8 + ph)
        ctx.set_source_rgba(1, 1, 1, a); ctx.arc(x, y, r * 0.6, 0, 6.29); ctx.fill()

def venus(cx, cy, r, spin, marker=True, a=1.0):
    """Venus con bandas de nubes; 'spin' en radianes (marcador rojo = un punto fijo de la superficie)."""
    glow = cairo.RadialGradient(cx, cy, r * 0.8, cx, cy, r * 1.6)
    glow.add_color_stop_rgba(0, *SUL, 0.25 * a); glow.add_color_stop_rgba(1, *SUL, 0)
    ctx.set_source(glow); ctx.arc(cx, cy, r * 1.6, 0, 6.29); ctx.fill()
    ctx.save(); ctx.arc(cx, cy, r, 0, 6.29); ctx.clip()
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r * 1.05)
    g.add_color_stop_rgba(0, 1.0, 0.95, 0.75, a); g.add_color_stop_rgba(0.6, *SUL, a); g.add_color_stop_rgba(1, *SUL2, a)
    ctx.set_source(g); ctx.paint()
    ctx.set_line_width(r * 0.07)
    for k in range(-4, 5):
        yy = cy + k * r * 0.22
        ctx.set_source_rgba(0.85, 0.55, 0.22, 0.28 * a)
        ctx.move_to(cx - r, yy)
        for xx in range(int(cx - r), int(cx + r) + 1, 6):
            ctx.line_to(xx, yy + r * 0.05 * math.sin((xx - cx) / r * 4 + k * 1.3 - spin * 2))
        ctx.stroke()
    if marker:  # montaña marcada en el ecuador vista desde el polo (giro visible)
        mx = cx + r * 0.72 * math.cos(spin); my = cy + r * 0.72 * math.sin(spin)
        ctx.set_source_rgba(*CORAL, a); ctx.arc(mx, my, r * 0.13, 0, 6.29); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(max(2, r * 0.03))
        ctx.arc(mx, my, r * 0.13, 0, 6.29); ctx.stroke()
    ctx.restore()

def sun(cx, cy, r, tm, a=1.0):
    for k in range(3):
        rr = r * (1.4 + 0.5 * k + 0.05 * math.sin(tm * 2 + k))
        g = cairo.RadialGradient(cx, cy, r, cx, cy, rr)
        g.add_color_stop_rgba(0, 1, 0.7, 0.3, 0.25 * a); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
        ctx.set_source(g); ctx.arc(cx, cy, rr, 0, 6.29); ctx.fill()
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0, 1, 1, 0.9, a); g.add_color_stop_rgba(1, 1, 0.72, 0.25, a)
    ctx.set_source(g); ctx.arc(cx, cy, r, 0, 6.29); ctx.fill()

def pill(x, y, w, h, col, fill_a, label, la=1.0, size=88):
    ctx.new_path(); rr = h / 2
    ctx.arc(x + rr, y + rr, rr, math.pi / 2, 3 * math.pi / 2); ctx.arc(x + w - rr, y + rr, rr, -math.pi / 2, math.pi / 2); ctx.close_path()
    ctx.set_source_rgba(*col, fill_a); ctx.fill_preserve(); ctx.set_source_rgba(*col, la); ctx.set_line_width(6); ctx.stroke()
    text(label, x + w / 2, y + h / 2 + size * 0.36, size, col=CREAM if fill_a > 0.5 else col, a=la)

def bar_counter(y, label, value, maxv, col, a, shown):
    text(label, 90, y, 60, col=col, a=a, align="l")
    ctx.set_source_rgba(1, 1, 1, 0.10 * a); ctx.rectangle(90, y + 25, 900, 54); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.rectangle(90, y + 25, 900 * shown / maxv, 54); ctx.fill()
    ctx.select_font_face("Anton"); ctx.set_font_size(60); s = f"{int(round(shown))} DÍAS"
    ex = ctx.text_extents(s); ctx.move_to(990 - ex[4] - ex[0], y); ctx.set_source_rgba(*CREAM, a); ctx.show_text(s); ctx.new_path()

def frame(tm):
    background(tm)
    si = next(i for i, (a, b) in enumerate(ESC) if a <= tm < b) if tm < DUR else len(ESC) - 1
    a0, b0 = ESC[si]; lt = tm - a0; last = si == len(ESC) - 1
    fa = ease(lt / 0.45) * (1 if last else 1 - smooth((tm - (b0 - 0.3)) / 0.3))

    if si == 0:  # gancho
        text("EN VENUS,", 540, 330, 120, col=CREAM)
        text("¿QUÉ DURA MÁS?", 540, 470, 130, col=SUL)
        venus(540, 900, 270 + 8 * math.sin(tm * 2), -tm * 0.25)
        pill(110, 1240, 400, 140, MINT, 0.15, "UN DÍA", 1.0)
        pill(570, 1240, 400, 140, CORAL, 0.15, "UN AÑO", 1.0)
        text("Elige antes de que acabe la cuenta", 540, 1470, 46, "DM Sans", LILA, ease(lt / 1.2))
    elif si == 1:  # cuenta atrás
        k = 3 - min(2, int(lt / (3.5 / 3)))
        text("PIÉNSALO…", 540, 360, 110, col=CREAM, a=fa)
        cx, cy = 540, 880
        ctx.set_source_rgba(1, 1, 1, 0.12); ctx.set_line_width(22); ctx.arc(cx, cy, 300, 0, 6.29); ctx.stroke()
        ctx.set_source_rgba(*SUL, 1); ctx.arc(cx, cy, 300, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(lt / 3.5)); ctx.stroke()
        venus(cx, cy, 210, -tm * 0.25, a=0.55)
        text(str(k), cx, cy + 110, 320, col=CREAM)
        pill(110, 1290, 400, 140, MINT, 0.15, "UN DÍA", fa)
        pill(570, 1290, 400, 140, CORAL, 0.15, "UN AÑO", fa)
    elif si == 2:  # año = vuelta al Sol
        text("UN AÑO =", 540, 300, 100, col=CORAL, a=fa)
        text("una vuelta completa al Sol", 540, 380, 54, "DM Sans", CREAM, fa)
        cx, cy, R = 540, 860, 330
        sun(cx, cy, 85, tm, fa)
        p = clamp((lt - 0.5) / 5.0)
        ctx.set_source_rgba(*LILA, 0.35 * fa); ctx.set_line_width(4); ctx.set_dash([14, 14]); ctx.arc(cx, cy, R, 0, 6.29); ctx.stroke(); ctx.set_dash([])
        ctx.set_source_rgba(*CORAL, 0.9 * fa); ctx.set_line_width(10)
        if p > 0: ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p); ctx.stroke()
        ang = -math.pi / 2 + 2 * math.pi * p
        venus(cx + R * math.cos(ang), cy + R * math.sin(ang), 60, 0, marker=False, a=fa)
        bar_counter(1330, "ÓRBITA", 225, 260, CORAL, fa, 225 * p)
        text("días terrestres", 540, 1480, 44, "DM Sans", LILA, fa)
    elif si == 3:  # día = vuelta sobre sí misma
        text("UN DÍA =", 540, 300, 100, col=MINT, a=fa)
        text("una vuelta completa sobre sí mismo", 540, 380, 54, "DM Sans", CREAM, fa)
        p = clamp((lt - 0.5) / 5.0)
        cx, cy = 540, 860
        ctx.set_source_rgba(*MINT, 0.9 * fa); ctx.set_line_width(10)
        if p > 0: ctx.arc_negative(cx, cy, 330, -math.pi / 2, -math.pi / 2 - 2 * math.pi * p); ctx.stroke()
        venus(cx, cy, 270, -math.pi / 2 - 2 * math.pi * p, a=fa)
        text("¡y gira hacia atrás!", 540, 1230, 50, "DM Sans", MINT, fa * ease((lt - 2) / 0.6), bold=True)
        bar_counter(1330, "GIRO", 243, 260, MINT, fa, 243 * p)
        text("días terrestres", 540, 1480, 44, "DM Sans", LILA, fa)
    elif si == 4:  # respuesta: carrera simultánea
        text("¡EL DÍA!", 540, 320, 150, col=MINT, a=fa)
        text("Su día dura más que su año", 540, 410, 56, "DM Sans", CREAM, fa, bold=True)
        cx, cy, R = 540, 840, 270
        sun(cx, cy, 70, tm, fa)
        p = clamp((lt - 0.4) / 4.0)  # p=1: órbita completa (225 d)
        ctx.set_source_rgba(*LILA, 0.35 * fa); ctx.set_line_width(4); ctx.set_dash([14, 14]); ctx.arc(cx, cy, R, 0, 6.29); ctx.stroke(); ctx.set_dash([])
        ang = -math.pi / 2 + 2 * math.pi * p
        spin = -math.pi / 2 - 2 * math.pi * p * 225 / 243
        venus(cx + R * math.cos(ang), cy + R * math.sin(ang), 70, spin, a=fa)
        bar_counter(1200, "AÑO", 225, 260, CORAL, fa, 225 * p)
        bar_counter(1340, "DÍA", 243, 260, MINT, fa, 243 * p)
        text("Termina la vuelta al Sol antes que su propio giro", 540, 1490, 42, "DM Sans", LILA, fa * ease((lt - 4.2) / 0.6))
    elif si == 5:  # giro: amanecer por el oeste
        text("Y COMO GIRA AL REVÉS…", 540, 330, 92, col=CREAM, a=fa)
        text("el Sol sale por el OESTE", 540, 420, 62, "DM Sans", SUL, fa, bold=True)
        hy = 1180; rise = ease((lt - 0.4) / 3.5)
        sx, sy = 820, lerp(hy + 80, hy - 330, rise)
        ctx.save(); ctx.rectangle(0, 0, W, hy + 60); ctx.clip()
        g = cairo.LinearGradient(0, 500, 0, hy); g.add_color_stop_rgba(0, 1, 0.6, 0.3, 0); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0.35 * rise * fa)
        ctx.set_source(g); ctx.rectangle(0, 500, W, hy - 440); ctx.fill()
        sun(sx, sy, 80, tm, fa); ctx.restore()
        ctx.set_source_rgba(0.45, 0.22, 0.14, fa); ctx.move_to(0, hy)
        for x in range(0, W + 1, 20): ctx.line_to(x, hy - 30 * math.sin(x / 140) - 18 * math.sin(x / 47))
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(0.62, 0.32, 0.18, fa); ctx.rectangle(0, hy + 60, W, H); ctx.fill()
        text("ESTE", 200, hy + 160, 70, col=LILA, a=fa)
        text("OESTE", 820, hy + 160, 70, col=SUL, a=fa)
        text("De amanecer a amanecer pasan", 540, 1420, 46, "DM Sans", CREAM, fa * ease((lt - 1.8) / 0.6))
        text("unos 117 días terrestres", 540, 1480, 46, "DM Sans", CREAM, fa * ease((lt - 1.8) / 0.6), bold=True)
    else:  # cierre
        venus(540, 760, 230, -tm * 0.25)
        text("¿HABÍAS ACERTADO?", 540, 1160, 112, col=SUL, a=fa)
        text("Escribe DÍA o AÑO en los comentarios", 540, 1260, 50, "DM Sans", CREAM, fa)
        text("y dinos qué planeta quieres ver", 540, 1325, 50, "DM Sans", LILA, fa)

    ctx.set_source_rgba(1, 1, 1, 0.12); ctx.rectangle(90, 1760, 900, 8); ctx.fill()
    ctx.set_source_rgba(*SUL, 0.9); ctx.rectangle(90, 1760, 900 * tm / DUR, 8); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1840, 34, "DM Sans", LILA, 0.8, bold=True)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--frames":
        for s in sys.argv[2:]:
            frame(float(s)); surf.flush(); surf.write_to_png(f"/tmp/claude-0/f_{s}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(i / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
