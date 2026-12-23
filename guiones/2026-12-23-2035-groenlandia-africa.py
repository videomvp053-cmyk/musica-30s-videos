"""En 30 Segundos — Groenlandia vs África: ¿cuál es más grande? (geografía, comparación A vs B)
Programa propio: dibuja un mapa de carta náutica en proyección de Mercator con contornos reales
(Natural Earth, dominio público, vía geopandas 0.14 «naturalearth_lowres»), círculos de igual tamaño
real que se inflan hacia el polo, un barco que sigue un rumbo fijo en línea recta, Groenlandia que
«se desinfla» al bajar sobre África en proyección de áreas iguales (Lambert), 14 Groenlandias que
llenan el área de África y Argelia frente a Groenlandia. Paleta azul marino de carta náutica;
música original en La menor a ritmo de vals (cuerda pulsada Karplus-Strong + colchón + olas).
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Requiere: pip install --break-system-packages cairocffi "geopandas==0.14.4" pyproj
Fuentes: WorldAtlas «Why Greenland looks so big on maps» (Groenlandia 2.166.086 km², Statistics
Greenland; África ~30.365.000 km², Britannica; África ~14 veces mayor; Mercator publicó su mapa en
1569 para que los rumbos constantes fueran líneas rectas, a costa de agrandar las zonas cercanas a
los polos; Argelia 2.381.741 km² es mayor que Groenlandia). worldstats.io (Brasil 8.515.767 km²).
"""
import sys, math, subprocess, wave, random, warnings
import numpy as np, cairocffi as cairo
warnings.filterwarnings("ignore")
import geopandas as gpd
from pyproj import Transformer

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "groenlandia.mp4"
WAV = OUT + ".wav"

NAVY = (0.05, 0.13, 0.22); NAVY2 = (0.08, 0.20, 0.32); GRID = (0.55, 0.75, 0.85)
LAND = (0.20, 0.33, 0.40); ICE = (0.86, 0.95, 0.98); SUN = (0.98, 0.62, 0.26)
CREAM = (0.98, 0.95, 0.88); GOLD = (0.99, 0.82, 0.35); RED = (0.95, 0.35, 0.33); MINT = (0.45, 0.90, 0.75)

ESC = [(0.0, 3.5), (3.5, 9.0), (9.0, 15.0), (15.0, 21.5), (21.5, 27.0), (27.0, 31.5), (31.5, 35.5)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

# ------------------------------------------------------------------ geografía
world = gpd.read_file(gpd.datasets.get_path("naturalearth_lowres"))
def rings(geom):
    ps = getattr(geom, "geoms", [geom])
    return [np.array(p.exterior.coords) for p in ps]
GL = rings(world[world.name == "Greenland"].geometry.iloc[0])
AFG = world[world.continent == "Africa"].geometry.unary_union
AF = sorted(rings(AFG), key=len, reverse=True)
ALG = rings(world[world.name == "Algeria"].geometry.iloc[0])
OTHER = [r for g in world[(world.name != "Greenland") & (world.continent != "Africa") & (world.continent != "Antarctica")].geometry for r in rings(g)]

R = 6371.0
def merc(lonlat):
    lon, lat = np.radians(lonlat[:, 0]), np.radians(np.clip(lonlat[:, 1], -85, 85))
    return np.stack([lon, np.log(np.tan(np.pi / 4 + lat / 2))], 1)
# vista Mercator: lon -78..58, lat -37..84
MX0, MX1 = math.radians(-78), math.radians(58)
MY1 = math.log(math.tan(math.pi / 4 + math.radians(84) / 2)); MY0 = math.log(math.tan(math.pi / 4 + math.radians(-37) / 2))
MS = 960 / (MY1 - MY0); MCX = 540; MTOP = 430
def m2s(p):  # Mercator rad -> pantalla
    return np.stack([MCX + (p[:, 0] - (MX0 + MX1) / 2) * MS, MTOP + (MY1 - p[:, 1]) * MS], 1)
def mscreen(ll): return m2s(merc(ll))

def laea(ll, lat0, lon0):  # km en proyección de áreas iguales
    tr = Transformer.from_crs("EPSG:4326", f"+proj=laea +lat_0={lat0} +lon_0={lon0} +units=km", always_xy=True)
    x, y = tr.transform(ll[:, 0], ll[:, 1]); return np.stack([x, y], 1)
AF_KM = [laea(r, 2, 17) for r in AF]
GL_KM = [laea(r, 72, -40) for r in GL]
ALG_KM = [laea(r, 2, 17) for r in ALG]
alg_c = np.mean(ALG_KM[0], 0)

def poly(pts, fill=None, stroke=None, lw=3, a=1.0):
    ctx.new_path(); ctx.move_to(*pts[0])
    for x, y in pts[1:]: ctx.line_to(x, y)
    ctx.close_path()
    if fill: ctx.set_source_rgba(*fill, a); ctx.fill_preserve() if stroke else ctx.fill()
    if stroke: ctx.set_source_rgba(*stroke, a); ctx.set_line_width(lw); ctx.stroke()
    ctx.new_path()

# ------------------------------------------------------------------ música: vals en La menor
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(3)
def pluck(t0, m, amp, dur=1.4):
    s = int(t0 * SR); L = int(SR / nota(m)); N = min(n - s, int(dur * SR))
    if N <= 0: return
    buf = rng.uniform(-1, 1, L); y = np.zeros(N)
    for i in range(N):
        y[i] = buf[i % L]; buf[i % L] = 0.996 * 0.5 * (buf[i % L] + buf[(i + 1) % L])
    out[s:s + N] += amp * y
def pad(t0, t1, ms, amp):
    s, e = int(t0 * SR), min(n, int(t1 * SR)); tt = t[s:e] - t0
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (t1 - t0 - tt) / 0.6)
    for m in ms:
        f = nota(m); out[s:e] += amp * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.003 * f * tt))
BEAT = 60 / 138  # vals: 3 tiempos por compás
prog = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
bar = 3 * BEAT; nbar = int(DUR / bar) + 1
for b in range(nbar):
    tb = b * bar; root, ch = prog[b % 4]
    if tb >= DUR - 0.5: break
    pluck(tb, root - 12, 0.30, 1.6)
    for k in (1, 2):
        if tb + k * BEAT < DUR - 0.8: pluck(tb + k * BEAT, ch[k % 3] + 12 * (b % 2 and tb > 9), 0.14, 0.9)
    pad(tb, tb + bar + 0.3, [c + 12 for c in ch], 0.018)
mel = [76, 74, 72, 71, 72, 74, 76, 79]
for i, m in enumerate(mel):  # motivo de silbato en la revelación y en el cierre
    for t0 in (15.2, 31.6):
        if t0 + i * BEAT < DUR - 0.6: pluck(t0 + i * BEAT, m, 0.10, 0.8)
waves = np.convolve(rng.standard_normal(n), np.ones(400) / 400, "same")
out += 0.25 * waves * (0.6 + 0.4 * np.sin(2 * np.pi * t / 5.5))
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.8
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def text(s, x, y, size, font="Anton", col=CREAM, a=1.0, bold=False, align="c", maxw=900):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0] if align == "c" else x - ex[0]
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def sea(tm):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *NAVY); g.add_color_stop_rgb(1, *NAVY2)
    ctx.set_source(g); ctx.paint()
    # rosa de los vientos tenue en la esquina
    ctx.save(); ctx.translate(950, 1640); ctx.rotate(tm * 0.05)
    for k in range(16):
        L = 90 if k % 4 == 0 else (55 if k % 2 == 0 else 35)
        ctx.set_source_rgba(*GRID, 0.18); ctx.set_line_width(2)
        ctx.move_to(0, 0); ctx.line_to(L * math.cos(k * math.pi / 8), L * math.sin(k * math.pi / 8)); ctx.stroke()
    ctx.arc(0, 0, 60, 0, 6.29); ctx.stroke(); ctx.restore()

def graticule(a):
    ctx.set_line_width(1.5)
    for lat in range(-30, 90, 15):
        y = mscreen(np.array([[0, lat]]))[0, 1]
        ctx.set_source_rgba(*GRID, (0.35 if lat == 0 else 0.15) * a); ctx.move_to(60, y); ctx.line_to(1020, y); ctx.stroke()
    for lon in range(-75, 60, 15):
        x = mscreen(np.array([[lon, 0]]))[0, 0]
        ctx.set_source_rgba(*GRID, 0.15 * a); ctx.move_to(x, MTOP); ctx.line_to(x, MTOP + (MY1 - MY0) * MS); ctx.stroke()

def merc_map(a, gl_col=ICE, af_col=SUN, others=True):
    ctx.save(); ctx.rectangle(60, MTOP - 10, 960, (MY1 - MY0) * MS + 20); ctx.clip()
    if others:
        for r in OTHER: poly(mscreen(r), LAND, None, a=a)
    for r in AF: poly(mscreen(r), af_col, NAVY, 2, a)
    for r in GL: poly(mscreen(r), gl_col, NAVY, 2, a)
    ctx.restore()

KM = 0.105  # px por km en la vista de áreas iguales
AFC = (540, 900)
def km2s(km, c, s=KM): return np.stack([c[0] + km[:, 0] * s, c[1] - km[:, 1] * s], 1)

def ship(x, y, ang, s, a):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.move_to(-30, -8); ctx.line_to(30, -8); ctx.line_to(20, 10); ctx.line_to(-22, 10); ctx.close_path()
    ctx.set_source_rgba(*CREAM, a); ctx.fill()
    ctx.move_to(0, -8); ctx.line_to(0, -50); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(2, -48); ctx.line_to(26, -16); ctx.line_to(2, -16); ctx.close_path(); ctx.set_source_rgba(*GOLD, a); ctx.fill()
    ctx.restore()

def frame(tm):
    sea(tm)
    si = next(i for i, (a, b) in enumerate(ESC) if a <= tm < b) if tm < DUR else len(ESC) - 1
    a0, b0 = ESC[si]; lt = tm - a0; last = si == len(ESC) - 1
    fa = ease(lt / 0.4) * (1 if last else 1 - smooth((tm - (b0 - 0.3)) / 0.3))
    if si == 0: fa = 1 - smooth((tm - (b0 - 0.3)) / 0.3)

    if si == 0:  # gancho
        text("¿QUÉ ES MÁS GRANDE?", 540, 300, 110, col=GOLD, a=fa)
        text("GROENLANDIA", 290, 400, 74, col=ICE, a=fa)
        text("vs", 540, 400, 54, "DM Sans", CREAM, fa, bold=True)
        text("ÁFRICA", 800, 400, 74, col=SUN, a=fa)
        graticule(fa); merc_map(fa)
        p = 0.5 + 0.5 * math.sin(tm * 4)
        for rr, col in ((GL, ICE), (AF, SUN)):
            for r in rr: poly(mscreen(r), None, col, 4 + 3 * p, fa * 0.8)
    elif si == 1:  # en el mapa parecen iguales
        text("EN MUCHOS MAPAS", 540, 290, 96, a=fa)
        text("parecen casi del mismo tamaño", 540, 370, 54, "DM Sans", GRID, fa, bold=True)
        graticule(fa); merc_map(fa)
        # reglas de medida
        g1 = ease((lt - 0.8) / 1.0); g2 = ease((lt - 1.8) / 1.0)
        gs = mscreen(GL[0]); afs = mscreen(AF[0])
        for pts, g, col, lab, side in ((gs, g1, ICE, "GROENLANDIA", 1), (afs, g2, SUN, "ÁFRICA", 1)):
            y0, y1 = pts[:, 1].min(), pts[:, 1].max(); x = pts[:, 0].max() + 30
            if x > 990: x = 990
            ctx.set_source_rgba(*col, fa * g); ctx.set_line_width(5)
            ctx.move_to(x, y0); ctx.line_to(x, lerp(y0, y1, g)); ctx.stroke()
            for yy in (y0, lerp(y0, y1, g)): ctx.move_to(x - 14, yy); ctx.line_to(x + 14, yy); ctx.stroke()
        text("Es la proyección de MERCATOR", 540, 1470, 52, "DM Sans", GOLD, fa * ease((lt - 3.0) / 0.6), bold=True)
    elif si == 2:  # por qué: rumbo recto y círculos que se inflan
        text("UN MAPA DE 1569", 540, 290, 104, col=GOLD, a=fa)
        text("pensado para navegar con brújula", 540, 370, 54, "DM Sans", CREAM, fa, bold=True)
        graticule(fa); merc_map(fa * 0.45, LAND, LAND, True)
        # barco con rumbo fijo = línea recta
        A = mscreen(np.array([[-10, -30]]))[0]; B = mscreen(np.array([[45, 40]]))[0]
        g = ease((lt - 0.4) / 2.6)
        ctx.set_source_rgba(*GOLD, 0.9 * fa); ctx.set_line_width(4); ctx.set_dash([16, 12])
        ctx.move_to(*A); ctx.line_to(*(A + (B - A) * g)); ctx.stroke(); ctx.set_dash([])
        P = A + (B - A) * g; ship(P[0], P[1], 0, 1.0, fa)
        text("Rumbo fijo = línea recta", 700, 1360, 46, "DM Sans", GOLD, fa * ease((lt - 0.8) / 0.5), bold=True)
        # círculos del mismo tamaño real
        for i, lat in enumerate([0, 30, 50, 65, 75]):
            gi = back((lt - 2.6 - i * 0.45) / 0.6)
            if gi <= 0: continue
            c = mscreen(np.array([[-55, lat]]))[0]
            r = 26 / math.cos(math.radians(lat)) * clamp(gi, 0, 1.2)
            ctx.set_source_rgba(*MINT, 0.35 * fa); ctx.arc(c[0], c[1], r, 0, 6.29); ctx.fill_preserve()
            ctx.set_source_rgba(*MINT, fa); ctx.set_line_width(3); ctx.stroke()
        text("Precio: cuanto más cerca del polo,", 540, 1430, 46, "DM Sans", MINT, fa * ease((lt - 3.2) / 0.5), bold=True)
        text("más se estira todo", 540, 1485, 46, "DM Sans", MINT, fa * ease((lt - 3.5) / 0.5), bold=True)
    elif si == 3:  # Groenlandia baja y se desinfla
        text("A TAMAÑO REAL…", 540, 290, 110, col=GOLD, a=fa)
        k = smooth((lt - 0.6) / 2.4)
        ctx.save(); ctx.rectangle(0, 400, W, 1300); ctx.clip()
        for i, r in enumerate(AF):
            poly(mscreen(r) * (1 - k) + km2s(AF_KM[i], AFC) * k, SUN, NAVY, 2, fa)
        gc = (lerp(0, 1, 1), 0)
        target = (AFC[0] - 70, AFC[1] - 230)
        for i, r in enumerate(GL):
            poly(mscreen(r) * (1 - k) + km2s(GL_KM[i], target) * k, ICE, NAVY, 3, fa * 0.92)
        ctx.restore()
        g = ease((lt - 3.3) / 0.6)
        text("GROENLANDIA  2,17 mill. km²", 540, 1420, 54, "DM Sans", ICE, fa * g, bold=True)
        text("ÁFRICA  30,4 mill. km²", 540, 1485, 54, "DM Sans", SUN, fa * ease((lt - 3.9) / 0.6), bold=True)
    elif si == 4:  # 14 Groenlandias
        text("EN ÁFRICA CABEN", 540, 290, 100, a=fa)
        cnt = int(clamp((lt - 0.6) / 3.6) * 14 + 0.999) if lt > 0.6 else 0
        s2 = 0.06
        for i, r in enumerate(AF_KM): poly(km2s(r, (300, 700), s2), SUN, NAVY, 2, fa)
        for j in range(14):
            row, col = divmod(j, 5)
            cx = 150 + col * 190 if row < 2 else 245 + col * 190
            cy = 1190 + row * 190
            if j < 4:  # primeras cuatro a la derecha de África
                cx, cy = 720 + (j % 2) * 170, 590 + (j // 2) * 200
            else:
                jj = j - 4; row, col = divmod(jj, 5); cx = 160 + col * 190; cy = 1015 + row * 162
            gj = back((lt - 0.6 - j * 0.26) / 0.4)
            if gj <= 0: continue
            sc = s2 * clamp(gj, 0, 1.15)
            for r in GL_KM: poly(km2s(r, (cx, cy), sc), ICE, NAVY, 2, fa)
        text(f"{cnt}", 540, 1415, 105, col=GOLD, a=fa * (1 if cnt else 0))
        text("GROENLANDIAS", 540, 1475, 56, col=ICE, a=fa * ease((lt - 4.2) / 0.5))
    elif si == 5:  # giro: Argelia
        text("Y AÚN HAY MÁS:", 540, 290, 96, a=fa)
        text("solo ARGELIA ya es más grande", 540, 370, 56, "DM Sans", MINT, fa, bold=True)
        s3 = 0.12; c = (540 - alg_c[0] * s3, 800 + alg_c[1] * s3)
        ctx.save(); ctx.rectangle(60, 420, 960, 980); ctx.clip()
        for r in AF_KM: poly(km2s(r, c, s3), mix(SUN, NAVY, 0.55), NAVY, 2, fa)
        for r in ALG_KM: poly(km2s(r, c, s3), MINT, NAVY, 3, fa)
        ctx.restore()
        g = ease((lt - 1.0) / 1.0)
        gl_c = np.mean(GL_KM[0], 0)
        for r in GL_KM: poly(km2s(r - gl_c, (540 + 330 * (1 - g), 800 + 300 * (1 - g)), s3), ICE, ICE, 4, fa * (0.15 + 0.15 * g))
        text("ARGELIA 2,38 mill. km²  >  GROENLANDIA 2,17", 540, 1470, 44, "DM Sans", CREAM, fa * ease((lt - 2.2) / 0.5), bold=True)
    else:  # cierre
        text("NINGÚN MAPA PLANO", 540, 300, 100, col=GOLD, a=fa)
        text("puede ser fiel en todo a la vez", 540, 380, 52, "DM Sans", CREAM, fa, bold=True)
        for i, r in enumerate(AF_KM): poly(km2s(r, (420, 820), 0.07), SUN, NAVY, 2, fa)
        for r in GL_KM: poly(km2s(r, (830, 640 + 10 * math.sin(tm * 2)), 0.07), ICE, NAVY, 2, fa)
        text("¿Qué país te gustaría ver", 540, 1330, 66, col=MINT, a=fa * ease((lt - 0.8) / 0.5))
        text("a su tamaño real?", 540, 1410, 66, col=MINT, a=fa * ease((lt - 1.0) / 0.5))
        text("Dímelo en los comentarios", 540, 1480, 46, "DM Sans", CREAM, fa * ease((lt - 1.4) / 0.5))

    # marca: barquito que avanza por una línea de rumbo como barra de progreso
    p = tm / DUR
    ctx.set_source_rgba(*GRID, 0.3); ctx.set_line_width(3); ctx.set_dash([10, 10])
    ctx.move_to(110, 1760); ctx.line_to(970, 1760); ctx.stroke(); ctx.set_dash([])
    ctx.set_source_rgba(*GOLD, 0.9); ctx.move_to(110, 1760); ctx.line_to(110 + 860 * p, 1760); ctx.stroke()
    ship(110 + 860 * p, 1756, 0, 0.5, 1)
    text("EN 30 SEGUNDOS", 540, 1840, 34, "DM Sans", GRID, 0.85, bold=True)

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
