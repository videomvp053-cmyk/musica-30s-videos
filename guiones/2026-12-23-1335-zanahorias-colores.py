"""En 30 Segundos — ¿Sabías que las zanahorias no siempre fueron naranjas? (comida, «¿sabías que…?»)
Programa propio: dibuja zanahorias (raíz, estrías, hojas plumosas) brotando de un corte de tierra,
un mapa esquemático Asia Central -> Europa, una selección por generaciones que vira del amarillo al
naranja y un sello de «mito». Fondo papel crema y tierra; música original de marimba en Re mayor.
Uso: python3 este.py salida.mp4   |   python3 este.py --frames 1 5 9 ...
Fuentes: UC Davis «Carrot genome paints picture of domestication» (silvestres blancas; primeras
cultivadas moradas y amarillas, documentadas hace ~1.100 años en Asia Central; la naranja aparece
en Europa en el siglo XVI), USDA-ARS «Simon carrot facts» (origen en Afganistán; los carotenos son
los pigmentos naranjas), Live Science «Are carrots orange because of a Dutch revolutionary?»
(granjeros neerlandeses las cultivan a gran escala en el s. XVI; no hay pruebas del homenaje a
Guillermo de Orange)."""
import sys, math, subprocess, wave, random
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "zanahorias.mp4"
WAV = OUT + ".wav"

# Paleta: papel crema + tierra + hojas
PAPER = (0.98, 0.94, 0.85); PAPER2 = (0.95, 0.88, 0.74)
SOIL = (0.42, 0.27, 0.17); SOIL2 = (0.30, 0.19, 0.12)
INK = (0.20, 0.13, 0.09); LEAF = (0.27, 0.58, 0.25); LEAF2 = (0.17, 0.42, 0.18)
PURP = (0.45, 0.16, 0.45); YELL = (0.98, 0.80, 0.22); ORAN = (0.96, 0.50, 0.12)
WHITE = (0.95, 0.92, 0.82); RED = (0.80, 0.18, 0.16); TEAL = (0.10, 0.45, 0.50)

BEAT = 60 / 112
ESC = [(0.0, 4.0), (4.0, 8.5), (8.5, 14.0), (14.0, 20.5), (20.5, 26.0), (26.0, 30.5), (30.5, 35.0)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

# ------------------------------------------------------------------ música: marimba + bajo pizzicato
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def marimba(t0, m, amp, dec=7.0):
    s = int(t0 * SR); e = min(n, s + int(1.2 * SR))
    if s >= n: return
    tt = t[s:e] - t0; f = nota(m)
    out[s:e] += amp * np.exp(-dec * tt) * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-25 * tt))
def bass(t0, m, amp):
    s = int(t0 * SR); e = min(n, s + int(0.6 * SR))
    if s >= n: return
    tt = t[s:e] - t0; f = nota(m)
    out[s:e] += amp * np.exp(-5 * tt) * np.tanh(2 * np.sin(2 * np.pi * f * tt))
def knock(t0, amp):
    s = int(t0 * SR); e = min(n, s + int(0.08 * SR))
    tt = t[s:e] - t0; rnd = np.random.default_rng(int(t0 * 100)).standard_normal(e - s)
    out[s:e] += amp * np.exp(-60 * tt) * (0.5 * rnd + np.sin(2 * np.pi * 180 * tt))
prog = [(50, [62, 66, 69, 74]), (47, [59, 62, 66, 71]), (43, [55, 59, 62, 67]), (45, [57, 61, 64, 69])]  # D Bm G A
pat = [0, 2, 1, 3, 2, 1, 3, 2]
random.seed(11)
nb = int(DUR / BEAT)
for b in range(nb):
    tb = b * BEAT; root, ch = prog[(b // 8) % 4]
    if b % 2 == 0: bass(tb, root - 12 if b % 4 == 0 else root - 5, 0.16)
    if tb > 4.0: knock(tb + BEAT / 2, 0.05)
    for h in range(2):
        th = tb + h * BEAT / 2
        if th >= DUR - 1.2: break
        idx = pat[(b * 2 + h) % 8]
        m = ch[idx] + (12 if (b // 16) % 2 and tb > 14 else 0)
        marimba(th, m, 0.09 if h == 0 else 0.06)
for k, m in enumerate([74, 78, 81, 86]):  # campanilla en la llegada a Europa y en el sello
    marimba(20.6 + k * 0.12, m, 0.12, 4); marimba(26.4 + k * 0.08, m - 2, 0.1, 4)
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.8
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
random.seed(5)
GRAIN = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1, 2.5)) for _ in range(500)]
PEBBLES = [(random.uniform(0, W), random.uniform(0, 1), random.uniform(5, 14)) for _ in range(60)]

def text(s, x, y, size, font="Anton", col=INK, a=1.0, bold=False, align="c", maxw=900):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0] if align == "c" else x - ex[0]
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def paper():
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *PAPER); g.add_color_stop_rgb(1, *PAPER2)
    ctx.set_source(g); ctx.paint()
    for x, y, r in GRAIN:
        ctx.set_source_rgba(*INK, 0.05); ctx.arc(x, y, r, 0, 6.29); ctx.fill()

def soil(y0, y1, a=1.0):
    ctx.set_source_rgba(*SOIL, a); ctx.move_to(0, y0)
    for x in range(0, W + 1, 30): ctx.line_to(x, y0 + 10 * math.sin(x / 70) + 6 * math.sin(x / 23))
    ctx.line_to(W, y1); ctx.line_to(0, y1); ctx.close_path(); ctx.fill()
    for x, fy, r in PEBBLES:
        ctx.set_source_rgba(*SOIL2, 0.8 * a); ctx.arc(x, y0 + 40 + fy * (y1 - y0 - 60), r, 0, 6.29); ctx.fill()

def carrot(x, y, L, wd, col, ang=0.0, leaf=1.0, a=1.0, sway=0.0):
    """Zanahoria con el cuello en (x,y) y la punta hacia abajo (ang en radianes)."""
    if L < 2: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    # hojas plumosas
    if leaf > 0:
        for k in range(5):
            th = -math.pi / 2 + (k - 2) * 0.32 + sway * 0.12 * math.sin(k)
            ll = L * 0.75 * leaf * (0.75 + 0.25 * (k % 2))
            ex, ey = math.cos(th) * ll, math.sin(th) * ll
            ctx.set_source_rgba(*(LEAF if k % 2 else LEAF2), a); ctx.set_line_width(max(3, wd * 0.08))
            ctx.move_to(0, 0); ctx.curve_to(ex * 0.3, ey * 0.5, ex * 0.8, ey * 0.85, ex, ey); ctx.stroke()
            for j in range(1, 6):
                f = j / 6; px, py = ex * f, ey * f
                for sgn in (-1, 1):
                    lx = px + sgn * math.cos(th + math.pi / 2) * wd * 0.35 * (1 - f * 0.5) + ex * 0.06
                    ly = py + sgn * math.sin(th + math.pi / 2) * wd * 0.35 * (1 - f * 0.5) + ey * 0.06
                    ctx.move_to(px, py); ctx.line_to(lx, ly); ctx.stroke()
    # raíz
    hw = wd / 2
    ctx.move_to(-hw, 0)
    ctx.curve_to(-hw * 1.05, L * 0.35, -hw * 0.45, L * 0.75, 0, L)
    ctx.curve_to(hw * 0.45, L * 0.75, hw * 1.05, L * 0.35, hw, 0)
    ctx.curve_to(hw * 0.6, -hw * 0.25, -hw * 0.6, -hw * 0.25, -hw, 0); ctx.close_path()
    g = cairo.LinearGradient(-hw, 0, hw, 0)
    g.add_color_stop_rgba(0, *mix(col, (0, 0, 0), 0.25), a); g.add_color_stop_rgba(0.35, *mix(col, (1, 1, 1), 0.18), a)
    g.add_color_stop_rgba(1, *mix(col, (0, 0, 0), 0.2), a)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*mix(col, INK, 0.6), a); ctx.set_line_width(max(2, wd * 0.04)); ctx.stroke()
    # estrías
    ctx.set_line_width(max(1.5, wd * 0.03))
    for k in range(1, 7):
        yy = L * k / 8; half = hw * (1 - (yy / L) ** 1.6) * 0.9
        ctx.set_source_rgba(*mix(col, INK, 0.5), 0.55 * a)
        s = -1 if k % 2 else 1
        ctx.move_to(s * half, yy); ctx.line_to(s * half * 0.35, yy + L * 0.015); ctx.stroke()
    ctx.restore()

def label_box(x, y, w, h, col, s, size, a=1.0, tcol=PAPER):
    ctx.new_path(); r = 18
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.arc(x + w - r, y + r, r, 1.5 * math.pi, 2 * math.pi)
    ctx.arc(x + w - r, y + h - r, r, 0, 0.5 * math.pi); ctx.arc(x + r, y + h - r, r, 0.5 * math.pi, math.pi); ctx.close_path()
    ctx.set_source_rgba(*col, a); ctx.fill()
    text(s, x + w / 2, y + h / 2 + size * 0.36, size, col=tcol, a=a, maxw=w - 30)

def blob(cx, cy, rx, ry, seed, col, a):
    rnd = random.Random(seed); pts = 14; ph = [rnd.uniform(0.82, 1.15) for _ in range(pts)]
    ctx.new_path()
    for i in range(pts + 1):
        k = i % pts; th = 2 * math.pi * k / pts
        x, y = cx + rx * ph[k] * math.cos(th), cy + ry * ph[k] * math.sin(th)
        ctx.line_to(x, y) if i else ctx.move_to(x, y)
    ctx.close_path(); ctx.set_source_rgba(*col, a); ctx.fill()

def windmill(x, y, s, rot, a):
    ctx.set_source_rgba(*INK, a)
    ctx.move_to(x - s * 0.35, y); ctx.line_to(x - s * 0.18, y - s * 1.2); ctx.line_to(x + s * 0.18, y - s * 1.2)
    ctx.line_to(x + s * 0.35, y); ctx.close_path(); ctx.fill()
    hx, hy = x, y - s * 1.2
    for k in range(4):
        th = rot + k * math.pi / 2
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(th)
        ctx.rectangle(s * 0.08, -s * 0.09, s * 0.85, s * 0.18); ctx.set_source_rgba(*PAPER, a); ctx.fill_preserve()
        ctx.set_source_rgba(*INK, a); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
    ctx.arc(hx, hy, s * 0.08, 0, 6.29); ctx.fill()

def frame(tm):
    paper()
    si = next(i for i, (a, b) in enumerate(ESC) if a <= tm < b) if tm < DUR else len(ESC) - 1
    a0, b0 = ESC[si]; lt = tm - a0; last = si == len(ESC) - 1
    fa = ease(lt / 0.4) * (1 if last else 1 - smooth((tm - (b0 - 0.3)) / 0.3))
    sway = math.sin(tm * 2.2)

    if si == 0:  # gancho: zanahoria que cambia de color
        text("¿SABÍAS QUE LAS", 540, 300, 104)
        text("ZANAHORIAS", 540, 440, 150, col=ORAN)
        text("NO SIEMPRE FUERON NARANJAS?", 540, 545, 70)
        soil(1000, 1520)
        k = (tm / 1.0) % 3; cols = [ORAN, PURP, YELL]
        c = mix(cols[int(k)], cols[(int(k) + 1) % 3], smooth((k % 1 - 0.6) / 0.4))
        carrot(540, 1000, 470, 190, c, 0, 1.0, 1.0, sway)
    elif si == 1:  # silvestre: blanca y fina
        text("LA ZANAHORIA SILVESTRE", 540, 290, 88, a=fa)
        text("es blanca y su raíz, fina", 540, 370, 56, "DM Sans", TEAL, fa, bold=True)
        soil(820, 1520, fa)
        for i, (x, L) in enumerate([(300, 380), (540, 450), (780, 360)]):
            g = ease((lt - 0.3 - i * 0.35) / 1.2)
            carrot(x, 820, L * g, 62, WHITE, 0.05 * (i - 1), g, fa, sway)
        # flor de umbela (silvestre)
        for i, x in enumerate([300, 540, 780]):
            g = ease((lt - 1.6 - i * 0.3) / 0.8); cy = 820 - 300 * g
            for k in range(9):
                th = 2 * math.pi * k / 9
                ctx.set_source_rgba(*WHITE, fa * g); ctx.arc(x + 36 * math.cos(th), cy + 14 * math.sin(th), 13, 0, 6.29); ctx.fill()
                ctx.set_source_rgba(*INK, 0.5 * fa * g); ctx.set_line_width(2); ctx.arc(x + 36 * math.cos(th), cy + 14 * math.sin(th), 13, 0, 6.29); ctx.stroke()
        text("Así es aún en campos y cunetas", 540, 1460, 46, "DM Sans", PAPER, fa * ease((lt - 2.2) / 0.6))
    elif si == 2:  # Asia Central: moradas y amarillas
        text("HACE MÁS DE 1.000 AÑOS", 540, 290, 92, a=fa)
        text("en Asia Central ya se cultivaban…", 540, 370, 52, "DM Sans", TEAL, fa, bold=True)
        blob(540, 640, 330, 150, 4, (0.85, 0.74, 0.55), 0.8 * fa)
        text("ASIA CENTRAL", 540, 610, 58, col=SOIL, a=fa)
        text("(zona de Afganistán)", 540, 670, 40, "DM Sans", SOIL, fa)
        soil(1000, 1520, fa)
        for i in range(6):
            g = back((lt - 0.8 - i * 0.25) / 0.7)
            col = PURP if i % 2 == 0 else YELL
            carrot(190 + i * 140, 1000 - 30 * (i % 2), 400 * clamp(g, 0, 1.2), 110, col, 0.06 * (i - 2.5), clamp(g), fa, sway)
        label_box(140, 1420, 360, 110, PURP, "MORADAS", 64, fa * ease((lt - 2.5) / 0.5))
        label_box(580, 1420, 360, 110, YELL, "AMARILLAS", 64, fa * ease((lt - 2.9) / 0.5), INK)
    elif si == 3:  # selección: de amarillo a naranja
        text("¿Y EL NARANJA?", 540, 290, 110, col=ORAN, a=fa)
        text("Algunas amarillas salían más anaranjadas…", 540, 370, 46, "DM Sans", INK, fa, bold=True)
        text("y los agricultores guardaban sus semillas", 540, 430, 46, "DM Sans", INK, fa * ease((lt - 1.0) / 0.5), bold=True)
        rows = 4
        for r in range(rows):
            y = 560 + r * 230; g = ease((lt - 0.6 - r * 1.1) / 0.8)
            text(f"GENERACIÓN {r + 1}", 90, y + 30, 40, "DM Sans", TEAL, fa * g, bold=True, align="l")
            for c in range(5):
                k = clamp((r + (c / 5) * 0.8) / 3.2)
                col = mix(YELL, ORAN, k)
                carrot(480 + c * 105, y - 20, 175 * g, 62, col, math.pi / 2 * 0.0, 0.5 * g, fa, sway)
            ctx.set_source_rgba(*INK, 0.15 * fa * g); ctx.set_line_width(3); ctx.move_to(90, y + 175); ctx.line_to(990, y + 175); ctx.stroke()
        text("El color naranja viene de los carotenos", 540, 1490, 44, "DM Sans", ORAN, fa * ease((lt - 4.8) / 0.6), bold=True)
    elif si == 4:  # Europa, siglo XVI, Países Bajos
        text("SIGLO XVI, EUROPA", 540, 290, 104, a=fa)
        text("La naranja triunfa en los Países Bajos", 540, 370, 52, "DM Sans", TEAL, fa, bold=True)
        windmill(540, 1000, 230, tm * 0.9, fa)
        # lluvia suave: clima templado y húmedo
        for k in range(26):
            x = (k * 83 + 40) % W; y = 470 + ((tm * 220 + k * 97) % 360)
            ctx.set_source_rgba(*TEAL, 0.35 * fa); ctx.set_line_width(4); ctx.move_to(x, y); ctx.line_to(x - 6, y + 26); ctx.stroke()
        soil(1000, 1520, fa)
        for i in range(7):
            g = ease((lt - 0.5 - i * 0.18) / 0.6)
            carrot(130 + i * 137, 1010, 330 * g, 100, ORAN, 0, g, fa, sway)
        text("Su clima suave y húmedo les sentaba de maravilla", 540, 1400, 42, "DM Sans", PAPER, fa * ease((lt - 1.5) / 0.6))
        text("y los comerciantes las llevaron por toda Europa", 540, 1460, 42, "DM Sans", PAPER, fa * ease((lt - 2.5) / 0.6))
    elif si == 5:  # el mito
        text("¿LAS HICIERON NARANJAS", 540, 280, 88, a=fa)
        text("EN HONOR A GUILLERMO DE ORANGE?", 540, 370, 70, col=ORAN, a=fa)
        carrot(540, 860, 450, 200, ORAN, 0, 0.9, fa, sway)
        sc = back((lt - 1.0) / 0.5)
        if sc > 0:
            ctx.save(); ctx.translate(540, 1080); ctx.rotate(-0.22); ctx.scale(sc, sc)
            ctx.set_source_rgba(*RED, 0.92 * fa); ctx.set_line_width(14)
            ctx.rectangle(-330, -120, 660, 240); ctx.stroke()
            text("SIN PRUEBAS", 0, 62, 160, col=RED, a=fa); ctx.restore()
        text("Es una leyenda: no hay documentos", 540, 1390, 50, "DM Sans", INK, fa * ease((lt - 1.8) / 0.6), bold=True)
        text("y ya había zanahorias naranjas antes", 540, 1455, 50, "DM Sans", INK, fa * ease((lt - 2.6) / 0.6))
    else:  # cierre: arcoíris de zanahorias
        text("HOY HAY ZANAHORIAS", 540, 300, 104, a=fa)
        text("DE TODOS ESTOS COLORES", 540, 410, 86, col=TEAL, a=fa)
        soil(820, 1300, fa)
        cols = [WHITE, YELL, ORAN, RED, PURP]
        for i, c in enumerate(cols):
            g = back((lt - 0.2 - i * 0.15) / 0.6)
            carrot(200 + i * 170, 820, 380 * clamp(g, 0, 1.2), 120, c, 0.04 * (i - 2), clamp(g), fa, sway)
        text("¿Cuál probarías tú?", 540, 1420, 70, col=ORAN, a=fa * ease((lt - 1.2) / 0.5))
        text("Responde con un color en los comentarios", 540, 1500, 46, "DM Sans", INK, fa * ease((lt - 1.6) / 0.5))

    # marca: hilera de semillas como barra de progreso
    nseeds = 30
    for i in range(nseeds):
        on = i / nseeds < tm / DUR
        ctx.set_source_rgba(*(ORAN if on else INK), 0.85 if on else 0.15)
        ctx.save(); ctx.translate(105 + i * 30, 1765); ctx.scale(1, 0.6); ctx.arc(0, 0, 8, 0, 6.29); ctx.restore(); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1840, 34, "DM Sans", SOIL, 0.85, bold=True)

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
