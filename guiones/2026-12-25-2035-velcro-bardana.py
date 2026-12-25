"""En 30 Segundos — ¿Qué invento nació de una mala hierba? (inventos, adivinanza con 3 pistas + respuesta)
Programa propio: fondo claro de papel cuadriculado de cuaderno de inventor; un sobre «?» con 3 tarjetas de pista
que se van abriendo: (1) sendero de montaña con huellas de perro que avanzan y fecha 1941; (2) bolitas de bardana
que vuelan y se quedan pegadas a un mechón de pelo ondulante; (3) un círculo de microscopio que hace zoom sobre una
púa y muestra su punta en forma de gancho; respuesta: dos tiras (ganchos arriba, bucles abajo) que bajan, se
enganchan y se separan; la palabra VEL·CRO que se parte en VELours + CROchet; cierre: «biomimética» y pregunta.
Paleta crema + tinta azul marino + mostaza + violeta bardana. Música original: marimba sintetizada en Re mayor
a 112 ppm, bajo pizzicato y «clic» de velcro (ruido filtrado) al engancharse.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: OMPI/WIPO «From a Mountain Walk to 2,100 Patents: The Velcro IP Story» (1941, paseo de caza con su
perro, cardos de bardana pegados al pelo, al microscopio cientos de ganchitos que se agarran a bucles; nombre de
velours «terciopelo» + crochet «gancho»; patentes en los años 50); Wikipedia «George de Mestral» (1941, bardana,
microscopio, nailon, patente suiza solicitada en 1951).
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "velcro.mp4"
WAV = OUT + ".wav"

PAPER = (0.97, 0.94, 0.86); GRID = (0.62, 0.74, 0.86); INK = (0.11, 0.15, 0.30)
MUST = (0.93, 0.66, 0.12); VIO = (0.52, 0.30, 0.62); VIO_D = (0.33, 0.17, 0.42)
GREEN = (0.36, 0.56, 0.30); FUR = (0.78, 0.56, 0.32); FUR_D = (0.56, 0.36, 0.18)
CORAL = (0.90, 0.38, 0.30); WHITE = (1, 1, 1)

ESC = [(0.0, 3.8), (3.8, 9.8), (9.8, 15.8), (15.8, 21.8), (21.8, 29.0), (29.0, 34.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ música original
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(1941)
BEAT = 60 / 112
def marimba(t0, m, amp):
    s = int(t0 * SR); N = min(n - s, int(0.9 * SR))
    if N <= 0: return
    tt = np.arange(N) / SR; f = nota(m)
    y = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 22)
    out[s:s + N] += amp * y * np.minimum(1, tt / 0.003)
def bass(t0, m, amp):
    s = int(t0 * SR); N = min(n - s, int(0.5 * SR))
    if N <= 0: return
    tt = np.arange(N) / SR; f = nota(m)
    y = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 8)
    out[s:s + N] += amp * y
def rip(t0, amp, dur=0.35):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    tt = np.arange(N) / SR
    nz = rng.standard_normal(N); nz = np.convolve(nz, np.ones(6) / 6, "same")
    mod = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 90 * tt))
    out[s:s + N] += amp * nz * mod * np.exp(-tt * 9)
# Re mayor: I - vi - IV - V
prog = [(50, [62, 66, 69, 74, 69, 66]), (47, [59, 62, 66, 71, 66, 62]), (43, [55, 59, 62, 67, 71, 67]), (45, [57, 61, 64, 69, 73, 69])]
for b in range(int(DUR / BEAT)):
    tb = b * BEAT
    if tb > DUR - 1.0: break
    root, arp = prog[(b // 4) % 4]
    if b % 2 == 0: bass(tb, root, 0.35)
    marimba(tb, arp[b % 6], 0.20)
    if tb > 15.8 and b % 2 == 1: marimba(tb + BEAT / 2, arp[(b + 3) % 6] + 12, 0.08)
for tr in (3.8, 9.8, 15.8):
    marimba(tr, 86, 0.25); marimba(tr + 0.12, 90, 0.2)
for tr in (24.0, 26.6): rip(tr, 0.35)
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.03)
out = out / np.max(np.abs(out)) * 0.8
wv = wave.open(WAV, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((out * 32767).astype('<i2').tobytes()); wv.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def text(s, x, y, size, font="Anton", col=INK, a=1.0, bold=False, maxw=860, align="c"):
    if a <= 0: return
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0] if align == "c" else x
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()
    return ex[4]

def background(tm):
    ctx.set_source_rgb(*PAPER); ctx.paint()
    ctx.set_line_width(1.5); ctx.set_source_rgba(*GRID, 0.45)
    off = (tm * 12) % 60
    for x in range(0, W + 60, 60):
        ctx.move_to(x - off, 0); ctx.line_to(x - off, H)
    for y in range(0, H + 60, 60):
        ctx.move_to(0, y - off); ctx.line_to(W, y - off)
    ctx.stroke()
    ctx.set_source_rgba(*CORAL, 0.5); ctx.set_line_width(3); ctx.move_to(60, 0); ctx.line_to(60, H); ctx.stroke()

def burr(cx, cy, r, a=1.0, rot=0.0, hooks=True):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot)
    ctx.set_source_rgba(*VIO_D, a); ctx.set_line_width(max(1.5, r * 0.07)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    N = 22
    for i in range(N):
        ang = i * 2 * math.pi / N
        x1, y1 = math.cos(ang) * r * 0.6, math.sin(ang) * r * 0.6
        x2, y2 = math.cos(ang) * r * 1.25, math.sin(ang) * r * 1.25
        ctx.move_to(x1, y1); ctx.line_to(x2, y2)
        if hooks:
            ang2 = ang + 0.5
            ctx.curve_to(x2 + math.cos(ang) * r * 0.12, y2 + math.sin(ang) * r * 0.12,
                         x2 + math.cos(ang2) * r * 0.18, y2 + math.sin(ang2) * r * 0.18,
                         x2 + math.cos(ang2 + 1.6) * r * 0.08 - math.cos(ang) * r * 0.06,
                         y2 + math.sin(ang2 + 1.6) * r * 0.08 - math.sin(ang) * r * 0.06)
        ctx.stroke()
    g = cairo.RadialGradient(-r * 0.2, -r * 0.2, r * 0.1, 0, 0, r * 0.7)
    g.add_color_stop_rgba(0, 0.70, 0.50, 0.80, a); g.add_color_stop_rgba(1, *VIO, a)
    ctx.arc(0, 0, r * 0.66, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.restore()

def card(num, title, a, k):
    """cabecera de pista: etiqueta mostaza que cae"""
    if a <= 0: return
    y = lerp(120, 250, back(k))
    ctx.save(); ctx.translate(540, y); ctx.rotate(-0.04)
    ctx.rectangle(-230, -62, 460, 110); ctx.set_source_rgba(*MUST, a); ctx.fill()
    ctx.restore()
    text(f"PISTA {num}", 540, y + 26, 84, col=INK, a=a)
    text(title, 540, y + 140, 50, "DM Sans", INK, a, bold=True)

def scene_alpha(tm, i):
    s, e = ESC[i]
    fin = clamp((tm - s) / 0.35) if i > 0 else 1.0
    return fin * (clamp((e - tm) / 0.35) if i < len(ESC) - 1 else 1.0)

def paw(x, y, s, a, rot):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_source_rgba(*INK, a)
    ctx.save(); ctx.scale(1, 0.85); ctx.arc(0, 0, s, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    for dx, dy in ((-1.0, -1.25), (-0.35, -1.65), (0.35, -1.65), (1.0, -1.25)):
        ctx.arc(dx * s, dy * s, s * 0.36, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def hook_strip(y, k_down, a, w=760, flip=False):
    """tira de ganchos (azul) — los ganchos miran hacia abajo"""
    x0 = 540 - w / 2
    ctx.rectangle(x0, y - 60, w, 60); ctx.set_source_rgba(*INK, a); ctx.fill()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*INK, a)
    for i in range(14):
        x = x0 + 30 + i * (w - 60) / 13
        ctx.move_to(x, y); ctx.line_to(x, y + 46)
        ctx.arc_negative(x + 12, y + 46, 12, math.pi, 0)
        ctx.line_to(x + 24, y + 38)
        ctx.stroke()

def loop_strip(y, a, w=760, wig=0.0):
    x0 = 540 - w / 2
    ctx.rectangle(x0, y, w, 60); ctx.set_source_rgba(*MUST, a); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(0.75, 0.48, 0.05, a)
    for i in range(18):
        x = x0 + 20 + i * (w - 40) / 17
        hh = 50 + 8 * math.sin(i * 1.7 + wig)
        ctx.move_to(x - 10, y); ctx.curve_to(x - 26, y - hh, x + 26, y - hh, x + 10, y); ctx.stroke()

def frame(tm):
    background(tm)
    # ---------------- escena 0: gancho
    a = scene_alpha(tm, 0)
    if a > 0:
        text("¿QUÉ INVENTO", 540, 400, 130, a=a)
        text("NACIÓ DE UNA", 540, 545, 130, a=a)
        text("MALA HIERBA?", 540, 690, 130, col=VIO, a=a)
        bob = 14 * math.sin(tm * 3)
        burr(540, 1010 + bob, 150, a, rot=tm * 0.4)
        ctx.save(); ctx.translate(540, 1300); ctx.rotate(0.03 * math.sin(tm * 4))
        ctx.rectangle(-380, -60, 760, 105); ctx.set_source_rgba(*INK, a); ctx.fill(); ctx.restore()
        text("3 PISTAS · ¿LO ADIVINAS?", 540, 1318, 54, "DM Sans", PAPER, a, bold=True)
    # ---------------- escena 1: paseo 1941
    a = scene_alpha(tm, 1)
    if a > 0:
        k = tm - ESC[1][0]
        card(1, "Suiza, 1941. Un ingeniero", a, k / 0.6)
        text("sale al monte con su perro", 540, 450, 50, "DM Sans", INK, a, bold=True)
        # montañas
        ctx.set_source_rgba(*GREEN, a * 0.9)
        ctx.move_to(75, 1250); ctx.line_to(300, 760); ctx.line_to(470, 1000); ctx.line_to(680, 640); ctx.line_to(1005, 1250); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*WHITE, a)
        ctx.move_to(680, 640); ctx.line_to(735, 730); ctx.line_to(700, 715); ctx.line_to(665, 745); ctx.line_to(630, 725); ctx.close_path(); ctx.fill()
        ctx.move_to(300, 760); ctx.line_to(340, 850); ctx.line_to(300, 830); ctx.line_to(262, 845); ctx.close_path(); ctx.fill()
        # sendero
        pts = [(140, 1450), (330, 1380), (520, 1420), (720, 1340), (900, 1380)]
        ctx.set_source_rgba(*FUR, a * 0.5); ctx.set_line_width(70); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.stroke()
        steps = int(clamp((k - 0.5) / 4.5) * 12)
        for i in range(steps):
            u = i / 11; seg = min(3, int(u * 4)); f = u * 4 - seg
            x = lerp(pts[seg][0], pts[seg + 1][0], f); y = lerp(pts[seg][1], pts[seg + 1][1], f)
            ang = math.atan2(pts[seg + 1][1] - pts[seg][1], pts[seg + 1][0] - pts[seg][0]) + math.pi / 2
            yy = y + (-14 if i % 2 else 14)
            paw(x, yy, 13, a, ang)
        yr = 1941
        text(str(yr), 230, 690, 120 * (0.6 + 0.4 * back(clamp((k - 0.4) / 0.6))), col=CORAL, a=a * clamp((k - 0.4) / 0.3))
    # ---------------- escena 2: bardana en el pelo
    a = scene_alpha(tm, 2)
    if a > 0:
        k = tm - ESC[2][0]
        card(2, "Vuelve lleno de bolitas", a, k / 0.6)
        text("de bardana pegadas al pelo", 540, 450, 50, "DM Sans", INK, a, bold=True)
        # mechón de pelo
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(34):
            x = 130 + i * 25
            ctx.set_source_rgba(*(FUR if i % 3 else FUR_D), a); ctx.set_line_width(14)
            ctx.move_to(x, 1450)
            for j in range(1, 11):
                yy = 1450 - j * 62
                ctx.line_to(x + 22 * math.sin(j * 0.55 + tm * 2 + i * 0.3), yy)
            ctx.stroke()
        spots = [(300, 1000), (560, 860), (780, 1100), (420, 1260), (680, 1320), (850, 880)]
        for i, (sx, sy) in enumerate(spots):
            ki = clamp((k - 0.7 - i * 0.55) / 0.6)
            if ki <= 0: continue
            x = lerp(-120 if i % 2 == 0 else 1200, sx, ease(ki)); y = lerp(sy - 300, sy, ease(ki))
            burr(x + 22 * math.sin(4 * 0.55 + tm * 2) * (ki >= 1), y, 46, a, rot=(1 - ki) * 6 + i)
        text("¡SE PEGAN Y NO SE SUELTAN!", 540, 1540, 52, col=VIO_D, a=a * clamp((k - 4.0) / 0.5))
    # ---------------- escena 3: microscopio
    a = scene_alpha(tm, 3)
    if a > 0:
        k = tm - ESC[3][0]
        card(3, "Las mira al microscopio y ve", a, k / 0.6)
        text("cientos de ganchitos diminutos", 540, 450, 50, "DM Sans", INK, a, bold=True)
        z = ease((k - 0.6) / 2.4)
        # bardana pequeña
        burr(250, 1350, 60, a * (1 - z * 0.6), rot=0.3)
        cx, cy, R = 560, 960, 330
        ctx.set_source_rgba(*INK, a * z); ctx.set_line_width(4)
        ctx.move_to(290, 1310); ctx.line_to(cx - R * 0.8, cy + R * 0.6); ctx.stroke()
        ctx.save()
        ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.clip()
        ctx.set_source_rgba(0.93, 0.97, 0.94, a); ctx.paint()
        # púa ampliada con gancho
        sc = lerp(0.4, 1.0, z)
        ctx.translate(cx - 40, cy + 40); ctx.scale(sc, sc); ctx.rotate(-0.6 + 0.04 * math.sin(tm * 2))
        ctx.set_source_rgba(*VIO, a); ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-60, 420); ctx.line_to(0, -120); ctx.stroke()
        ctx.set_line_width(36)
        ctx.arc(70, -120, 70, math.pi, 2 * math.pi); ctx.line_to(140, -60); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, a * 0.35); ctx.set_line_width(10)
        ctx.move_to(-48, 380); ctx.line_to(-10, -100); ctx.stroke()
        ctx.restore()
        ctx.set_source_rgba(*INK, a); ctx.set_line_width(22); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.stroke()
        if k > 3.0:
            aa = a * clamp((k - 3.0) / 0.4)
            ctx.set_source_rgba(*CORAL, aa); ctx.set_line_width(8)
            ctx.arc(cx + 30, cy - 70 - 40, 110, 0, 2 * math.pi); ctx.stroke()
            text("¡UN GANCHO!", 800, 1420, 72, col=CORAL, a=aa)
    # ---------------- escena 4: respuesta velcro
    a = scene_alpha(tm, 4)
    if a > 0:
        k = tm - ESC[4][0]
        text("ES EL...", 540, 330, 70, "DM Sans", INK, a * clamp(k / 0.3), bold=True)
        ks = back(clamp((k - 0.4) / 0.6))
        ctx.save(); ctx.translate(540, 520); ctx.scale(max(0.01, ks), max(0.01, ks))
        split = ease((k - 4.2) / 0.8) * 150
        ctx.restore()
        if ks > 0.05:
            ctx.save(); ctx.translate(540, 520); ctx.scale(ks, ks); ctx.translate(-540, -520)
            text("VEL", 540 - 140 - split, 560, 220, col=INK, a=a, align="c")
            text("CRO", 540 + 140 + split, 560, 220, col=VIO, a=a, align="c")
            ctx.restore()
        if k > 4.4:
            aa = a * clamp((k - 4.4) / 0.4)
            text("VELours", 540 - 140 - split, 650, 50, "DM Sans", INK, aa, bold=True)
            text("= terciopelo", 540 - 140 - split, 705, 40, "DM Sans", INK, aa)
            text("CROchet", 540 + 140 + split, 650, 50, "DM Sans", VIO, aa, bold=True)
            text("= gancho", 540 + 140 + split, 705, 40, "DM Sans", VIO, aa)
        # tiras: bajan (2.2 s), enganche, tirón para separar (4.8 s), y vuelven
        if k < 2.2: d = 1 - ease((k - 0.8) / 1.4)
        elif k < 4.6: d = 0
        elif k < 5.4: d = ease((k - 4.6) / 0.6) * 0.6
        else: d = 0.6 - ease((k - 5.6) / 0.8) * 0.6
        yl = 1250; yh = yl + 20 - d * 320
        jig = 6 * math.sin(k * 40) * (2.1 < k < 2.5)
        ctx.save(); ctx.translate(jig, 0)
        hook_strip(yh - 70, 0, a)
        ctx.restore()
        loop_strip(yl, a, wig=k * 2 * (d > 0))
        text("GANCHOS", 540, yh - 160, 44, "DM Sans", INK, a, bold=True)
        text("BUCLES", 540, yl + 130, 44, "DM Sans", (0.6, 0.38, 0.02), a, bold=True)
        if 2.2 < k < 4.6:
            text("¡CRRRIC!", 860, 1010, 64, col=CORAL, a=a * clamp((k - 2.2) / 0.2))
        text("Patentado en los años 50, en nailon", 540, 1500, 40, "DM Sans", INK, a * clamp((k - 2.8) / 0.4), bold=True)
    # ---------------- escena 5: cierre
    a = scene_alpha(tm, 5)
    if a > 0:
        k = tm - ESC[5][0]
        text("COPIAR A LA NATURALEZA", 540, 420, 84, a=a)
        text("TIENE NOMBRE:", 540, 520, 84, a=a)
        ks = back(clamp((k - 0.4) / 0.6))
        ctx.save(); ctx.translate(540, 660); ctx.rotate(-0.05); ctx.scale(ks, ks)
        ctx.rectangle(-380, -80, 760, 140); ctx.set_source_rgba(*MUST, a); ctx.fill(); ctx.restore()
        if ks > 0.3: text("BIOMIMÉTICA", 540, 700, 110, col=INK, a=a)
        burr(250, 1010, 80, a, rot=tm * 0.5)
        text("→", 540, 1040, 110, col=INK, a=a * clamp((k - 0.8) / 0.3))
        ctx.save(); ctx.translate(830 - 540, 0)
        ctx.restore()
        ctx.save(); ctx.translate(830, 1000); ctx.scale(0.28, 0.28); ctx.translate(-540, -1250)
        hook_strip(1220, 0, a); loop_strip(1250, a)
        ctx.restore()
        text("¿Qué otro invento copia", 540, 1260, 58, "DM Sans", INK, a * clamp((k - 1.4) / 0.4), bold=True)
        text("a la naturaleza?", 540, 1330, 58, "DM Sans", INK, a * clamp((k - 1.4) / 0.4), bold=True)
        text("TE LEO EN COMENTARIOS", 540, 1450, 60, col=VIO, a=a * clamp((k - 2.2) / 0.4))
    # firma + barra de progreso (punteada, distinta cada vídeo)
    p = tm / DUR
    for i in range(30):
        x = 120 + i * 29
        ctx.arc(x, 1720, 7, 0, 2 * math.pi)
        ctx.set_source_rgba(*(VIO if i / 30 < p else GRID), 1); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1800, 34, "DM Sans", INK, 0.8, bold=True)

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
