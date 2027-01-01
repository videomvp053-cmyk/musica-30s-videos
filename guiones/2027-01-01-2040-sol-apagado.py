"""Si el Sol se apagara, ¿lo notarías YA o a los 8 MINUTOS?  — En 30 Segundos
Diseño: «control de misión». Pantalla de fósforo ámbar con retícula y líneas de barrido;
vista cenital del Sol, la órbita y la Tierra, y un reloj de la Tierra que corre acelerado.
Escenas: el Sol cae en el centro y se apaga · la «última luz» se aleja en un anillo
mientras el reloj corre 0:00→8:19 y la Tierra sigue iluminada · la Tierra se oscurece
a los 7 s: 8 min 19 s (150 millones de km ÷ 300.000 km/s; la Luna, 1,3 s) · giro 1:
rebobinado, el Sol desaparece y la Tierra sigue en órbita 8 minutos más y después sale
por la tangente (la gravedad también viaja a la velocidad de la luz: GW170817) · giro 2:
corte del Sol, un fotón rebota desde el núcleo y tarda ~40.000 años en salir · CTA de
una palabra · el Sol sube y vuelve a caer (bucle).
Uso: python3 guiones/2027-01-01-2040-sol-apagado.py videos/2027-01-01-sol-apagado.mp4
"""
import sys, math, subprocess, wave, os, random
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.5
OUT = sys.argv[1]
WAV = OUT + ".wav"

# ---------- paleta: fósforo ámbar sobre negro verdoso ----------
BG = (0.030, 0.040, 0.032)
AMB = (1.00, 0.69, 0.05)
AMB_D = (0.50, 0.33, 0.03)
AMB_L = (1.00, 0.88, 0.55)
CREAM = (1.00, 0.95, 0.84)
RED = (1.00, 0.33, 0.20)
TEAL = (0.22, 0.78, 0.86)
LEAF = (0.45, 0.82, 0.45)
DARK_E = (0.16, 0.19, 0.20)
GREY = (0.50, 0.50, 0.44)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def win(t, a, b, fi=0.35, fo=0.35):
    if t < a or t > b: return 0.0
    return clamp((t - a) / fi) * clamp((b - t) / fo)
def mix(c1, c2, k): return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))

# ---------- geometría ----------
CX, CY = 487, 905        # Sol
ORB = 330                # radio de la órbita
ER = 38                  # radio de la Tierra
SR_ = 88                 # radio del Sol
OMEGA = 0.16             # rad/s de la Tierra (acelerado para que se vea)
TH0 = -1.05

Y0 = CY - 250            # el Sol empieza (y acaba) aquí, ya visible
# tiempos clave
T_LAND = 0.45
T_OFF = 1.0
C1A, C1B = 1.5, 7.0      # primera cuenta: reloj 0→499 s
T_REW_A, T_REW_B = 12.0, 12.8
T_GONE = 13.1
C2A, C2B = 13.3, 16.0    # segunda cuenta (gravedad)
T_SUN_SCENE = 18.9
T_BACK = 25.3
T_UP = 30.2

# ---------- superficie y fondo fijo ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)

bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
b = cairo.Context(bg)
b.set_source_rgb(*BG); b.paint()
b.set_line_width(1)
for x in range(0, W, 60):
    b.set_source_rgba(*AMB, 0.045); b.move_to(x + 7, 0); b.line_to(x + 7, H); b.stroke()
for y in range(0, H, 60):
    b.set_source_rgba(*AMB, 0.045); b.move_to(0, y + 25); b.line_to(W, y + 25); b.stroke()
rng = random.Random(7)
for _ in range(140):   # estrellas lejanas, tenues
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    b.set_source_rgba(*AMB_L, rng.uniform(0.10, 0.35)); b.arc(x, y, rng.uniform(0.8, 2.0), 0, 6.283); b.fill()

over = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
o = cairo.Context(over)
for y in range(0, H, 4):
    o.set_source_rgba(0, 0, 0, 0.16); o.rectangle(0, y, W, 1.6); o.fill()
g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250)
g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
o.set_source(g); o.paint()

# ---------- texto ----------
def fit(s, size, fnt, bold, maxw):
    ctx.select_font_face(fnt, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while maxw and ex[4] > maxw and size > 14:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    return ex

def text(s, x, y, size, col, a=1.0, fnt="Anton", bold=False, align="c", maxw=800, glow=True):
    if a <= 0: return
    ex = fit(s, size, fnt, bold, maxw)
    xx = x - ex[4] / 2 if align == "c" else (x if align == "l" else x - ex[4])
    if glow:   # brillo de fósforo
        for d, al in ((3, 0.10), (1.5, 0.18)):
            ctx.set_source_rgba(*col, a * al)
            for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                ctx.move_to(xx + dx, y + dy); ctx.show_text(s)
    ctx.set_source_rgba(*col, a); ctx.move_to(xx, y); ctx.show_text(s)

def check(x, y, sz, col, a):
    ctx.set_line_width(sz * 0.18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*col, a)
    ctx.move_to(x - sz * 0.45, y); ctx.line_to(x - sz * 0.12, y + sz * 0.32); ctx.line_to(x + sz * 0.5, y - sz * 0.4); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)

def rrect(x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def tag(s, x, y, size, fg, bgc, a=1.0, pad=22, fnt="DM Sans", bold=True, outline=False):
    if a <= 0: return
    ex = fit(s, size, fnt, bold, 760)
    w, h = ex[4] + 2 * pad, size * 1.55
    rrect(x - w / 2, y - h / 2, w, h, 8)
    if outline:
        ctx.set_source_rgba(*bgc, a); ctx.set_line_width(3); ctx.stroke()
        text(s, x, y + size * 0.36, size, bgc, a, fnt, bold, maxw=None, glow=False)
    else:
        ctx.set_source_rgba(*bgc, a); ctx.fill()
        text(s, x, y + size * 0.36, size, fg, a, fnt, bold, maxw=None, glow=False)
    return w

# ---------- piezas ----------
def sun_y(t):
    """Caída al principio y subida al final."""
    if t < T_LAND:
        return Y0 + (CY - Y0) * back(t / T_LAND)
    if t > T_UP:
        k = (t - T_UP) / (DUR - T_UP)
        return CY - (CY - Y0) * eio(k)
    return CY

def sun_on(t):
    """1 = encendido, 0 = apagado; -1 = ya no existe."""
    if t < T_OFF: return 1.0
    if t < T_REW_A: return 1 - eio((t - T_OFF) / 0.5)
    if t < T_REW_B: return eio((t - T_REW_A) / (T_REW_B - T_REW_A))
    if t < T_GONE: return 1.0
    if t < T_BACK: return -1.0
    return eio((t - T_BACK) / 0.6)

def draw_sun(t, x, y, on, alpha=1.0):
    if on < 0:
        # ya no está: solo un hueco marcado
        a = alpha * win(t, T_GONE, T_SUN_SCENE, 0.3, 0.4)
        ctx.set_dash([6, 10]); ctx.set_line_width(2); ctx.set_source_rgba(*GREY, 0.6 * a)
        ctx.arc(x, y, SR_, 0, 6.283); ctx.stroke(); ctx.set_dash([])
        return
    if on > 0:
        gl = cairo.RadialGradient(x, y, SR_ * 0.6, x, y, SR_ * 3.2)
        gl.add_color_stop_rgba(0, *AMB, 0.45 * on * alpha); gl.add_color_stop_rgba(1, *AMB, 0)
        ctx.set_source(gl); ctx.arc(x, y, SR_ * 3.2, 0, 6.283); ctx.fill()
        # corona que gira
        ctx.set_line_width(6)
        for k in range(16):
            ang = k * 6.283 / 16 + t * 0.35
            l = 22 + 10 * math.sin(t * 3 + k * 1.7)
            ctx.set_source_rgba(*AMB, 0.9 * on * alpha)
            ctx.move_to(x + math.cos(ang) * (SR_ + 12), y + math.sin(ang) * (SR_ + 12))
            ctx.line_to(x + math.cos(ang) * (SR_ + 12 + l), y + math.sin(ang) * (SR_ + 12 + l)); ctx.stroke()
    body = mix((0.14, 0.09, 0.04), AMB, on)
    core = mix((0.18, 0.11, 0.05), AMB_L, on)
    gr = cairo.RadialGradient(x - 25, y - 25, 5, x, y, SR_)
    gr.add_color_stop_rgba(0, *core, alpha); gr.add_color_stop_rgba(1, *body, alpha)
    ctx.set_source(gr); ctx.arc(x, y, SR_, 0, 6.283); ctx.fill()
    if on < 1:
        ctx.set_dash([10, 8]); ctx.set_line_width(4); ctx.set_source_rgba(*RED, (1 - on) * alpha)
        ctx.arc(x, y, SR_ + 4, 0, 6.283); ctx.stroke(); ctx.set_dash([])

def earth_pos(t):
    th = TH0 + OMEGA * t
    if C2B <= t < T_SUN_SCENE:
        # sale por la tangente
        thb = TH0 + OMEGA * C2B
        px, py = CX + ORB * math.cos(thb), CY + ORB * math.sin(thb)
        tx, ty = -math.sin(thb), math.cos(thb)
        v = OMEGA * ORB * (1 + 0.6 * (t - C2B))
        d = v * (t - C2B)
        return px + tx * d, py + ty * d
    return CX + ORB * math.cos(th), CY + ORB * math.sin(th)

def earth_lit(t):
    if t < C1B: return 1.0
    if t < T_REW_A: return 1 - eio((t - C1B) / 0.45)
    if t < T_REW_B: return eio((t - T_REW_A) / (T_REW_B - T_REW_A))
    if t < C2B: return 1.0
    if t < T_SUN_SCENE: return 1 - eio((t - C2B) / 0.45)
    return 1.0

def draw_earth(t, x, y, lit, alpha=1.0):
    sea = mix(DARK_E, TEAL, lit); land = mix((0.21, 0.24, 0.22), LEAF, lit)
    ctx.save(); ctx.arc(x, y, ER, 0, 6.283); ctx.clip()
    ctx.set_source_rgba(*sea, alpha); ctx.paint()
    ctx.set_source_rgba(*land, alpha)
    for (dx, dy, rx, ry) in ((-12, -14, 16, 11), (14, 6, 12, 17), (-18, 18, 9, 6)):
        ctx.save(); ctx.translate(x + dx, y + dy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore(); ctx.fill()
    # lado de noche: el opuesto al Sol
    ang = math.atan2(y - CY, x - CX)
    ctx.set_source_rgba(0, 0, 0, 0.55 * alpha)
    ctx.arc(x, y, ER + 2, ang - math.pi / 2, ang + math.pi / 2); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.set_line_width(2); ctx.set_source_rgba(*mix(GREY, AMB_L, lit), 0.8 * alpha)
    ctx.arc(x, y, ER, 0, 6.283); ctx.stroke()

def draw_orbit(alpha):
    ctx.set_dash([4, 12]); ctx.set_line_width(2); ctx.set_source_rgba(*AMB_D, 0.9 * alpha)
    ctx.arc(CX, CY, ORB, 0, 6.283); ctx.stroke(); ctx.set_dash([])

def light_front(t, a, b, alpha):
    """La última luz se aleja del Sol apagado."""
    if t < a: r = SR_
    else: r = SR_ + (ORB + 30 - SR_) * clamp((t - a) / (b - a))
    if t > b + 1.5: return
    fade = clamp((b + 1.5 - t) / 1.5) if t > b else 1.0
    gr = cairo.RadialGradient(CX, CY, r, CX, CY, r + 520)
    gr.add_color_stop_rgba(0, *AMB, 0.34 * alpha * fade); gr.add_color_stop_rgba(1, *AMB, 0)
    ctx.set_source(gr)
    ctx.arc(CX, CY, r + 520, 0, 6.283); ctx.arc_negative(CX, CY, r, 6.283, 0); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*AMB_L, 0.9 * alpha * fade)
    ctx.arc(CX, CY, r, 0, 6.283); ctx.stroke()
    if r < ORB - 20:
        ang = -2.35
        text("ÚLTIMA LUZ", CX + math.cos(ang) * (r + 34), CY + math.sin(ang) * (r + 34), 28, AMB_L, alpha * fade, "DM Sans", True, maxw=None)

def grav_wave(t, alpha):
    if t < T_GONE or t > C2B + 1.2: return
    r = SR_ + (ORB + 30 - SR_) * clamp((t - T_GONE) / (C2B - T_GONE))
    fade = clamp((C2B + 1.2 - t) / 1.2) if t > C2B else 1.0
    for k in range(3):
        rr = r - k * 26
        if rr < 20: continue
        ctx.set_line_width(3 - k * 0.8); ctx.set_source_rgba(*TEAL, (0.85 - k * 0.25) * alpha * fade)
        n = 180
        for i in range(n + 1):
            ang = i * 6.283 / n
            wob = 5 * math.sin(ang * 18 + t * 9)
            px, py = CX + math.cos(ang) * (rr + wob), CY + math.sin(ang) * (rr + wob)
            (ctx.move_to if i == 0 else ctx.line_to)(px, py)
        ctx.stroke()

def clock_val(t):
    if t < C1A: return 0
    if t < C1B: return 499 * (t - C1A) / (C1B - C1A)
    if t < T_REW_A: return 499
    if t < T_REW_B: return 499 * (1 - eio((t - T_REW_A) / (T_REW_B - T_REW_A)))
    if t < C2A: return 0
    if t < C2B: return 499 * (t - C2A) / (C2B - C2A)
    return 499

def panel(t, alpha):
    if alpha <= 0: return
    x, y, w, h = 140, 1285, 695, 190
    rrect(x, y, w, h, 14); ctx.set_source_rgba(0.02, 0.03, 0.02, 0.85 * alpha); ctx.fill_preserve()
    ctx.set_line_width(3); ctx.set_source_rgba(*AMB, 0.8 * alpha); ctx.stroke()
    # modo fórmula
    fa = win(t, 9.0, 11.9, 0.35, 0.3)
    ca = alpha * (1 - fa)
    if ca > 0.01:
        v = clock_val(t); m, s = int(v // 60), int(v % 60)
        lab = "RELOJ EN LA TIERRA"
        if T_REW_A <= t < T_REW_B: lab = "REBOBINANDO…"
        text(lab, x + 28, y + 44, 28, AMB_L, ca, "DM Sans", True, align="l", maxw=None, glow=False)
        running = (C1A <= t < C1B) or (C2A <= t < C2B)
        if running: text("×90", x + w - 28, y + 44, 28, AMB, ca, "DM Sans", True, align="r", maxw=None, glow=False)
        elif t > C1B and not (T_REW_A <= t < C2B): check(x + w - 44, y + 36, 30, LEAF, ca)
        col = AMB if v < 499 else AMB_L
        text(f"{m}:{s:02d}", x + w / 2, y + 160, 112, col, ca, "Anton", maxw=None)
        text("min", x + w / 2 + 150, y + 160, 30, AMB_D, ca, "DM Sans", True, align="l", maxw=None, glow=False)
    if fa > 0:
        text("150.000.000 km", x + w / 2, y + 62, 40, CREAM, fa * alpha, "Anton", maxw=None)
        ctx.set_source_rgba(*AMB, fa * alpha); ctx.rectangle(x + 120, y + 80, w - 240, 4); ctx.fill()
        text("300.000 km/s", x + w / 2, y + 128, 40, CREAM, fa * alpha, "Anton", maxw=None)
        text("= 499 s", x + w / 2, y + 178, 38, AMB, fa * alpha * clamp((t - 9.6) / 0.4), "Anton", maxw=None)

def header(lines, y0, a, sizes, cols, gap=16):
    y = y0
    for s, sz, c in zip(lines, sizes, cols):
        y += sz
        text(s, CX, y, sz, c, a, "Anton")
        y += gap

# ---------- escena 2: el Sol por dentro ----------
random.seed(11)
R_IN = 290
walk = [(0.0, 0.0)]
while True:
    x, y = walk[-1]
    ang = random.uniform(0, 6.283)
    r0 = math.hypot(x, y) + 1e-6
    st = 15
    nx, ny = x + st * math.cos(ang) + 1.9 * x / r0, y + st * math.sin(ang) + 1.9 * y / r0
    walk.append((nx, ny))
    if math.hypot(nx, ny) >= R_IN * 0.97: break
NW = len(walk)
W_A, W_B = 19.9, 23.8

def sun_scene(t, alpha):
    if alpha <= 0: return
    cx, cy = CX, 935
    grow = ease((t - T_SUN_SCENE) / 0.7)
    R = SR_ + (R_IN - SR_) * grow
    gl = cairo.RadialGradient(cx, cy, R * 0.8, cx, cy, R * 1.6)
    gl.add_color_stop_rgba(0, *AMB, 0.35 * alpha); gl.add_color_stop_rgba(1, *AMB, 0)
    ctx.set_source(gl); ctx.arc(cx, cy, R * 1.6, 0, 6.283); ctx.fill()
    for rr, col, lab in ((1.0, (0.85, 0.45, 0.03), "ZONA DE CONVECCIÓN"), (0.70, (0.98, 0.62, 0.05), "ZONA RADIATIVA"), (0.25, AMB_L, "NÚCLEO")):
        ctx.set_source_rgba(*col, alpha); ctx.arc(cx, cy, R * rr, 0, 6.283); ctx.fill()
    # celdas de convección (arcos que giran)
    ctx.set_line_width(3)
    for k in range(14):
        ang = k * 6.283 / 14 + t * 0.2
        ctx.set_source_rgba(0.55, 0.25, 0.02, 0.5 * alpha)
        ctx.arc(cx + math.cos(ang) * R * 0.85, cy + math.sin(ang) * R * 0.85, R * 0.1, ang, ang + 3.6); ctx.stroke()
    la = alpha * clamp((t - 19.4) / 0.4)
    text("NÚCLEO", cx, cy - R * 0.25 - 12, 30, (0.35, 0.18, 0.02), la, "DM Sans", True, maxw=None, glow=False)
    # camino del fotón
    p = eio((t - W_A) / (W_B - W_A))
    n = int(p * (NW - 1))
    if t >= W_A and n > 0:
        ctx.set_line_width(2.4); ctx.set_source_rgba(0.12, 0.05, 0.0, 0.85 * alpha)
        for i in range(n + 1):
            x, y = walk[i]; (ctx.move_to if i == 0 else ctx.line_to)(cx + x * R / R_IN, cy + y * R / R_IN)
        ctx.stroke()
        hx, hy = walk[n]
        hx, hy = hx * R / R_IN, hy * R / R_IN
        ctx.set_source_rgba(*CREAM, alpha); ctx.arc(cx + hx, cy + hy, 9, 0, 6.283); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.4 * alpha); ctx.arc(cx + hx, cy + hy, 16, 0, 6.283); ctx.fill()
    # sale disparado
    if t > W_B:
        k = ease((t - W_B) / 0.9)
        ex, ey = walk[-1]
        ang = math.atan2(ey, ex)
        sx, sy = cx + ex, cy + ey
        L = 190
        lx, ly = sx + math.cos(ang) * L * k, sy + math.sin(ang) * L * k
        ctx.set_line_width(5); ctx.set_source_rgba(*CREAM, alpha); ctx.move_to(sx, sy); ctx.line_to(lx, ly); ctx.stroke()
        ctx.arc(lx, ly, 9, 0, 6.283); ctx.fill()
    # contador de años
    yrs = int(round(40000 * p / 100.0) * 100) if t >= W_A else 0
    pa = alpha * clamp((t - 19.5) / 0.4)
    x, y, w, h = 140, 1285, 695, 190
    rrect(x, y, w, h, 14); ctx.set_source_rgba(0.02, 0.03, 0.02, 0.85 * pa); ctx.fill_preserve()
    ctx.set_line_width(3); ctx.set_source_rgba(*AMB, 0.8 * pa); ctx.stroke()
    text("AÑOS DENTRO DEL SOL", x + 28, y + 44, 28, AMB_L, pa, "DM Sans", True, align="l", maxw=None, glow=False)
    ys = f"{yrs:,}".replace(",", ".")
    text(("≈ " if p >= 1 else "") + ys, x + w / 2, y + 160, 104, AMB if p < 1 else AMB_L, pa, "Anton", maxw=None)
    if t > W_B + 0.4:
        a2 = alpha * clamp((t - W_B - 0.4) / 0.4)
        tag("Y LUEGO, 8 MINUTOS HASTA TI", CX, 600, 34, BG, AMB, a2)

# ---------- fotograma ----------
def frame(t):
    ctx.set_source_surface(bg); ctx.paint()
    s_scene = clamp((t - T_SUN_SCENE) / 0.5) * (1 - clamp((t - T_BACK) / 0.5))
    orb_a = 1 - s_scene
    if orb_a > 0:
        draw_orbit(orb_a)
        if C1A - 0.5 <= t < 10.5: light_front(t, C1A, C1B, orb_a)
        grav_wave(t, orb_a)
        on = sun_on(t)
        draw_sun(t, CX, sun_y(t), on, orb_a)
        ex, ey = earth_pos(t)
        # estela al salir por la tangente
        if C2B < t < T_SUN_SCENE:
            ctx.set_dash([3, 9]); ctx.set_line_width(3); ctx.set_source_rgba(*TEAL, 0.6 * orb_a)
            px, py = earth_pos(C2B); ctx.move_to(px, py); ctx.line_to(ex, ey); ctx.stroke(); ctx.set_dash([])
        draw_earth(t, ex, ey, earth_lit(t), orb_a)
        # la Luna, para comparar
        ma = win(t, 10.2, 11.9, 0.3, 0.3) * orb_a
        if ma > 0:
            mx, my = ex - 70, ey + 58
            ctx.set_source_rgba(*CREAM, ma); ctx.arc(mx, my, 13, 0, 6.283); ctx.fill()
            ctx.set_line_width(3); ctx.set_source_rgba(*AMB_L, ma); ctx.move_to(mx + 10, my - 8); ctx.line_to(ex - 30, ey + 18); ctx.stroke()
            tag("LUNA → TIERRA: 1,3 s", CX - 40, 1215, 30, BG, CREAM, ma)
        if T_LAND <= t < T_LAND + 0.5:   # onda del golpe
            k = (t - T_LAND) / 0.5
            ctx.set_line_width(3); ctx.set_source_rgba(*AMB_L, 0.7 * (1 - k))
            ctx.arc(CX, CY, SR_ + 30 + 120 * k, 0, 6.283); ctx.stroke()
        if T_OFF + 0.2 < t < T_REW_A:
            tag("APAGADO", CX, CY + SR_ + 70, 28, BG, RED, win(t, T_OFF + 0.2, T_REW_A, 0.3, 0.3) * orb_a, outline=True)
        if T_GONE + 0.2 < t < 17.5:
            tag("SIN SOL", CX, CY + SR_ + 70, 28, BG, GREY, win(t, T_GONE + 0.2, 17.5, 0.3, 0.3) * orb_a, outline=True)
        if C2A < t < C2B:
            tag("LA TIERRA SIGUE EN ÓRBITA…", CX, CY - 150, 30, BG, TEAL, win(t, C2A + 0.2, C2B, 0.3, 0.2) * orb_a)
        pa = orb_a * (1 - win(t, 17.6, 25.6, 0.4, 0.4)) * (1 - clamp((t - 29.6) / 0.4))
        panel(t, pa)
    sun_scene(t, s_scene)

    # ----- cabeceras -----
    a0 = 1 - clamp((t - 6.75) / 0.3)
    if a0 > 0:
        header(["SI EL SOL SE APAGARA…", "¿CUÁNDO LO NOTARÍAS?"], 190, a0, [64, 78], [AMB_L, CREAM])
    # opciones: visibles desde el primer fotograma
    oa = 1 - clamp((t - 11.6) / 0.3)
    if oa > 0:
        rev = clamp((t - 7.15) / 0.3)
        w1 = tag("A · AL INSTANTE", 300, 450, 38, BG, mix(AMB, GREY, rev), oa * (1 - 0.55 * rev))
        tag("B · 8 MINUTOS", 690, 450, 38, BG, mix(AMB, LEAF, rev), oa)
        if rev > 0:
            ctx.set_line_width(6); ctx.set_source_rgba(*RED, oa * rev)
            ctx.move_to(300 - w1 / 2 + 10, 450); ctx.line_to(300 - w1 / 2 + 10 + (w1 - 20) * rev, 450); ctx.stroke()
            check(690 + 172, 448, 44, LEAF, oa * rev)
    qa = win(t, 1.8, 6.6, 0.3, 0.3)
    if qa > 0:
        pulse = 0.85 + 0.15 * math.sin(t * 6)
        text("¿TÚ QUÉ DICES?", CX, 560, 40, AMB, qa * pulse, "DM Sans", True, maxw=None)
    a1 = win(t, 7.0, 11.75, 0.3, 0.3)
    if a1 > 0:
        header(["¡8 MINUTOS Y 19 SEGUNDOS!"], 205, a1, [74], [LEAF])
        text("Hasta entonces lo verías brillar", CX, 548, 38, CREAM, win(t, 7.5, 9.0, 0.3, 0.3), "DM Sans", True)
        text("La luz tarda en llegar desde el Sol:", CX, 548, 36, CREAM, win(t, 9.0, 11.75, 0.3, 0.3), "DM Sans", True)
    a2 = win(t, 11.75, 16.1, 0.3, 0.25)
    if a2 > 0:
        header(["¿Y LA GRAVEDAD?", "¿SALDRÍAMOS DISPARADOS YA?"], 190, a2, [80, 52], [TEAL, CREAM])
    a3 = win(t, 16.1, 18.9, 0.3, 0.35)
    if a3 > 0:
        header(["TAMBIÉN 8 MINUTOS", "Y LUEGO, POR LA TANGENTE"], 190, a3, [78, 52], [TEAL, CREAM])
        text("La gravedad viaja a la velocidad de la luz:", CX, 465, 34, CREAM, a3, "DM Sans", True)
        text("medido en 2017 con una colisión de estrellas", CX, 512, 34, CREAM, a3, "DM Sans", True)
        text("(onda y destello llegaron con 1,7 s de diferencia)", CX, 556, 30, AMB_L, a3 * clamp((t - 16.8) / 0.4), "DM Sans", True)
    a4 = win(t, 18.9, 25.3, 0.35, 0.35)
    if a4 > 0:
        header(["PERO ESA LUZ", "ES MUCHÍSIMO MÁS VIEJA"], 190, a4, [70, 62], [CREAM, AMB])
        text("Rebota dentro del Sol durante", CX, 490, 36, CREAM, a4 * clamp((t - 19.6) / 0.4), "DM Sans", True)
        text("unos 40.000 años antes de salir (NASA)", CX, 538, 36, CREAM, a4 * clamp((t - 19.6) / 0.4), "DM Sans", True)
    a5 = win(t, 25.5, 30.1, 0.35, 0.3)
    if a5 > 0:
        header(["¿QUÉ HABÍAS DICHO?"], 210, a5, [82], [CREAM])
        text("Escribe YA u OCHO", CX, 410, 66, AMB, a5, "Anton", maxw=None)
        tag("UNA SOLA PALABRA", CX, 500, 36, BG, TEAL, a5)

    text("EN 30 SEGUNDOS", CX, 1700, 28, AMB_D, 0.85, "DM Sans", True, maxw=None, glow=False)
    ctx.set_source_surface(over); ctx.paint()

# ---------- música y sonido (todo sintetizado) ----------
SR = 44100
N = int(DUR * SR)
out = np.zeros(N)
tt = np.arange(N) / SR
def put(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[: N - i]; out[i: i + len(sig)] += gain * sig
def env(n, a=0.005, r=0.3):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def note(f, d, kind="arp"):
    n = int(d * SR); x = np.arange(n) / SR
    if kind == "arp":   # pulso suave con filtro simple
        s = np.sign(np.sin(2 * np.pi * f * x)) * 0.35 + np.sin(2 * np.pi * f * x) * 0.65
        k = np.exp(-x * 7)
        s = np.convolve(s, np.ones(6) / 6, mode="same") * k
    elif kind == "pad":
        s = sum(np.sin(2 * np.pi * f * m * x + m) / m for m in (1, 2, 3)) * 0.4
        s *= env(n, 0.4, 0.6)
    elif kind == "bass":
        s = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x); s *= np.exp(-x * 2.2)
    elif kind == "bell":
        s = (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 3)
    return s * env(n, 0.004, min(0.15, d / 3))
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

BPM = 96; BEAT = 60 / BPM
# mi menor: Em - C - G - D
CH = [(52, [64, 67, 71, 76]), (48, [60, 64, 67, 72]), (43, [62, 67, 71, 74]), (50, [62, 66, 69, 74])]
def quiet(t):  # pausa antes de la respuesta y en el rebobinado
    return (5.6 <= t < 7.05) or (T_REW_A <= t < T_REW_B)
t0 = 0.0; bar = 0
while t0 < DUR - 0.5:
    root, arp = CH[bar % 4]
    if not quiet(t0):
        put(note(mtof(root), BEAT * 4 * 0.98, "bass"), t0, 0.22)
        put(note(mtof(root + 12), BEAT * 4, "pad"), t0, 0.05)
    for k in range(8):
        tk = t0 + k * BEAT / 2
        if tk >= DUR - 0.3 or quiet(tk): continue
        m = arp[[0, 1, 2, 3, 2, 1, 2, 3][k]]
        put(note(mtof(m), BEAT * 0.5, "arp"), tk, 0.075)
    t0 += BEAT * 4; bar += 1

def noise(d, lp=8):
    n = int(d * SR); s = np.random.default_rng(3).uniform(-1, 1, n)
    return np.convolve(s, np.ones(lp) / lp, mode="same")
# golpe al caer el Sol
x = np.arange(int(0.6 * SR)) / SR
put(np.sin(2 * np.pi * (60 * np.exp(-x * 3)) * x) * np.exp(-x * 6), T_LAND, 0.6)
put(noise(0.25, 20) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14), T_LAND, 0.25)
# apagado: barrido que baja
x = np.arange(int(0.7 * SR)) / SR
put(np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 3.5) + 50) / SR) * np.exp(-x * 2.5), T_OFF, 0.2)
# tics del reloj acelerado
def tick(f):
    n = int(0.05 * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * f * x) * np.exp(-x * 90)
for a, bb, step in ((C1A, C1B, 0.25), (C2A, C2B, 0.2)):
    k = 0; tk = a
    while tk < bb:
        put(tick(1900 if k % 2 == 0 else 1500), tk, 0.18); tk += step; k += 1
# la Tierra se oscurece: golpe grave + campanilla de respuesta
x = np.arange(int(1.0 * SR)) / SR
put(np.sin(2 * np.pi * 45 * x) * np.exp(-x * 3), C1B, 0.5)
put(note(mtof(83), 1.4, "bell"), C1B + 0.2, 0.25); put(note(mtof(88), 1.4, "bell"), C1B + 0.32, 0.2)
# rebobinado
x = np.arange(int(0.8 * SR)) / SR
put(np.sin(2 * np.pi * np.cumsum(200 + 900 * x) / SR) * 0.5 * env(len(x), 0.05, 0.2), T_REW_A, 0.18)
# onda gravitatoria: zumbido que ondula
x = np.arange(int((C2B - T_GONE) * SR)) / SR
put(np.sin(2 * np.pi * (70 + 8 * np.sin(2 * np.pi * 3 * x)) * x) * env(len(x), 0.2, 0.3), T_GONE, 0.25)
# salida por la tangente
x = np.arange(int(1.2 * SR)) / SR
put(noise(1.2, 40) * env(len(x), 0.1, 0.8), C2B, 0.35)
put(note(mtof(76), 1.2, "bell"), C2B + 0.1, 0.18)
# fotón que rebota
rng2 = np.random.default_rng(5)
tk = W_A
while tk < W_B:
    put(note(mtof(int(rng2.integers(84, 96))), 0.08, "bell"), tk, 0.05); tk += rng2.uniform(0.05, 0.12)
put(note(mtof(88), 1.0, "bell"), W_B, 0.22)
# subida final
x = np.arange(int(1.2 * SR)) / SR
put(np.sin(2 * np.pi * np.cumsum(150 + 700 * x) / SR) * env(len(x), 0.3, 0.3), T_UP, 0.12)

out /= max(1e-6, np.max(np.abs(out))) / 0.88
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()

# ---------- render ----------
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
ONLY = os.environ.get("FRAMES")
if ONLY:   # modo revisión: solo algunos fotogramas en PNG
    ff.kill()
    for s in ONLY.split(","):
        frame(float(s)); surf.write_to_png(f"{OUT}_{s}.png")
    os.remove(WAV); sys.exit()
for i in range(int(DUR * FPS)):
    frame(i / FPS)
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
os.remove(WAV)
