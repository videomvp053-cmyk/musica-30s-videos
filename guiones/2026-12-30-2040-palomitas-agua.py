# «¿Qué hace explotar una palomita: AIRE o AGUA?» — En 30 Segundos
# Programa propio: grano de maíz gigante en una sartén sobre un hornillo, corte por dentro,
# termómetro y manómetro, explosión en espuma, salto con «pierna», giro del «pop» y grano que no explota.
# Música: piano eléctrico (FM) con contrabajo y escobillas en sol mayor a 120, con «pops» como percusión.
import math, random, subprocess, sys, wave, os
import numpy as np
import cairocffi as cairo

W, H, FPS, DUR = 1080, 1920, 30, 32.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "videos/2026-12-30-palomitas-agua.mp4"
TMP = os.environ.get("TMPDIR_VID", "/tmp")
WAV = os.path.join(TMP, "_palomitas.wav")
random.seed(7)

# ---------- paleta ----------
def hx(s, a=1.0):
    s = s.lstrip("#"); return (int(s[0:2], 16)/255, int(s[2:4], 16)/255, int(s[4:6], 16)/255, a)
BG1, BG2 = hx("1A1D4A"), hx("2C2066")
CREAM = hx("FFF4DC"); BUTTER = hx("FFD84D"); HOT = hx("FF6A2B"); WATER = hx("4FD3FF")
SHELL = hx("F2B233"); SHELL_D = hx("C2740F"); STARCH = hx("FFF1C9"); INK = hx("1A1D4A")
FOAM = hx("FFF8E6"); FOAM_D = hx("E9D3A0"); IRON = hx("2A2A33"); IRON_L = hx("4A4A58")
GREY = hx("8C8AA8")

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x

# ---------- texto ----------
def font(ctx, fam, size, bold=False):
    ctx.select_font_face(fam, 0, 1 if bold else 0); ctx.set_font_size(size)
def text_c(ctx, s, x, y, size, fam="Anton", col=CREAM, a=1.0, bold=False, maxw=820):
    font(ctx, fam, size, bold); e = ctx.text_extents(s)
    while e[4] > maxw and size > 20:
        size -= 3; font(ctx, fam, size, bold); e = ctx.text_extents(s)
    ctx.set_source_rgba(col[0], col[1], col[2], a * col[3])
    ctx.move_to(x - e[4] / 2, y); ctx.show_text(s); ctx.new_path()
    return e[4]
def wrap(ctx, s, size, fam, maxw, bold=False):
    font(ctx, fam, size, bold); lines, cur = [], ""
    for w in s.split():
        tst = (cur + " " + w).strip()
        if ctx.text_extents(tst)[4] > maxw and cur:
            lines.append(cur); cur = w
        else: cur = tst
    if cur: lines.append(cur)
    return lines
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi/2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5*math.pi); ctx.close_path()

def caption(ctx, s, a=1.0, hl=None):
    if a <= 0: return
    ctx.save(); rrect(ctx, 80, 1302, 820, 186, 34); ctx.set_source_rgba(0.06, 0.06, 0.2, 0.72 * a); ctx.fill()
    lines = wrap(ctx, s, 44, "DM Sans", 740, True)
    size = 44
    if len(lines) > 3:
        size = 38; lines = wrap(ctx, s, size, "DM Sans", 750, True)
    lh = size * 1.22; y0 = 1395 - (len(lines) - 1) * lh / 2 + size * 0.35
    for i, l in enumerate(lines):
        text_c(ctx, l, 490, y0 + i * lh, size, "DM Sans", CREAM, a, True, 760)
    ctx.restore()

# ---------- grano ----------
def kernel_path(ctx, cx, cy, s, sx=1.0, sy=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s * sx, s * 1.1 * sy)
    ctx.move_to(0, 1.0)
    ctx.curve_to(0.35, 0.85, 0.95, 0.45, 0.88, -0.1)
    ctx.curve_to(0.82, -0.75, 0.35, -0.95, 0, -0.95)
    ctx.curve_to(-0.35, -0.95, -0.82, -0.75, -0.88, -0.1)
    ctx.curve_to(-0.95, 0.45, -0.35, 0.85, 0, 1.0)
    ctx.close_path(); ctx.restore()

def draw_kernel_solid(ctx, cx, cy, s, rot=0.0, sx=1.0, sy=1.0, crack=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot)
    kernel_path(ctx, 0, 0, s, sx, sy)
    g = cairo.RadialGradient(-0.3*s, -0.45*s, 0.05*s, 0, 0, 1.2*s)
    g.add_color_stop_rgba(0, 1, 0.9, 0.55, 1); g.add_color_stop_rgba(0.55, *SHELL); g.add_color_stop_rgba(1, *SHELL_D)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*hx("8A4E08")); ctx.set_line_width(max(2, s*0.035)); ctx.stroke()
    # punta (pedúnculo)
    ctx.save(); ctx.scale(sx, sy)
    ctx.move_to(-0.16*s, 0.93*s); ctx.curve_to(-0.1*s, 1.08*s, 0.1*s, 1.08*s, 0.16*s, 0.93*s)
    ctx.curve_to(0.08*s, 0.86*s, -0.08*s, 0.86*s, -0.16*s, 0.93*s)
    ctx.set_source_rgba(*hx("FFF0C8")); ctx.fill()
    # brillo
    ctx.move_to(-0.55*s, -0.35*s); ctx.curve_to(-0.5*s, -0.75*s, -0.2*s, -0.9*s, 0.05*s, -0.9*s)
    ctx.set_source_rgba(1, 1, 1, 0.45); ctx.set_line_width(s*0.07); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    if crack > 0:
        pts = [(0.25, -0.75), (0.38, -0.5), (0.28, -0.32), (0.45, -0.1), (0.36, 0.1)]
        n = 1 + int(crack * (len(pts) - 1))
        ctx.move_to(pts[0][0]*s, pts[0][1]*s*1.1)
        for p in pts[1:n+1]: ctx.line_to(p[0]*s, p[1]*s*1.1)
        ctx.set_source_rgba(0.25, 0.12, 0.02, 0.95); ctx.set_line_width(s*0.035); ctx.stroke()
    ctx.restore(); ctx.restore()

DROPS = [(-0.42, -0.45), (0.15, -0.6), (0.5, -0.25), (-0.55, 0.05), (-0.1, -0.15), (0.35, 0.18),
         (-0.3, 0.38), (0.12, 0.5), (0.58, -0.62), (-0.2, -0.72)]
GRAINS = [(random.uniform(-0.8, 0.8), random.uniform(-0.85, 0.85), random.uniform(0.02, 0.05)) for _ in range(70)]

def draw_kernel_cut(ctx, cx, cy, s, t, steam=0.0, bulge=1.0, rot=0.0):
    """Corte: cáscara como anillo, almidón y gotitas de agua (o burbujas de vapor si steam>0)."""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(bulge, bulge)
    kernel_path(ctx, 0, 0, s); ctx.set_source_rgba(*SHELL); ctx.fill()
    kernel_path(ctx, 0, 0, s * 0.86)
    g = cairo.RadialGradient(0, -0.2*s, 0.1*s, 0, 0, s)
    g.add_color_stop_rgba(0, *STARCH); g.add_color_stop_rgba(1, *hx("F3DCA0"))
    ctx.set_source(g); ctx.fill_preserve(); ctx.save(); ctx.clip()
    for gx, gy, gr in GRAINS:
        ctx.arc(gx*s, gy*s*1.1, gr*s, 0, 2*math.pi); ctx.set_source_rgba(0.93, 0.82, 0.55, 0.55); ctx.fill()
    # germen
    ctx.move_to(-0.18*s, 0.85*s); ctx.curve_to(-0.32*s, 0.4*s, 0.32*s, 0.4*s, 0.18*s, 0.85*s); ctx.close_path()
    ctx.set_source_rgba(*hx("F7C95A")); ctx.fill()
    for i, (dx, dy) in enumerate(DROPS):
        ph = t * 3 + i * 1.7
        if steam <= 0:
            r = s * (0.055 + 0.008 * math.sin(ph))
            x, y = dx * s, dy * s * 1.1
            ctx.move_to(x, y - r * 1.6)
            ctx.curve_to(x + r * 1.1, y - r * 0.2, x + r, y + r, x, y + r)
            ctx.curve_to(x - r, y + r, x - r * 1.1, y - r * 0.2, x, y - r * 1.6)
            ctx.set_source_rgba(*WATER); ctx.fill()
            ctx.arc(x - r * 0.35, y + r * 0.1, r * 0.25, 0, 2*math.pi); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.fill()
        else:
            r = s * (0.055 + 0.13 * steam + 0.012 * math.sin(ph * 2))
            x, y = dx * s * (1 + 0.05*steam), dy * s * 1.1
            ctx.arc(x, y, r, 0, 2*math.pi); ctx.set_source_rgba(0.85, 0.96, 1, 0.55 + 0.2*steam); ctx.fill_preserve()
            ctx.set_source_rgba(*WATER); ctx.set_line_width(max(2, s*0.018)); ctx.stroke()
            ctx.arc(x - r*0.35, y - r*0.35, r*0.18, 0, 2*math.pi); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    ctx.restore()
    kernel_path(ctx, 0, 0, s); ctx.set_source_rgba(*hx("8A4E08")); ctx.set_line_width(s*0.03); ctx.stroke()
    ctx.restore()

# palomita (espuma)
BLOBS = [(0, 0, 0.5)]
for i in range(16):
    a = i / 16 * 2 * math.pi + random.uniform(-0.15, 0.15); d = random.uniform(0.45, 0.62)
    BLOBS.append((math.cos(a) * d, math.sin(a) * d * 0.85, random.uniform(0.27, 0.38)))
for i in range(8):
    a = random.uniform(0, 2*math.pi); d = random.uniform(0.15, 0.35)
    BLOBS.append((math.cos(a) * d, math.sin(a) * d, random.uniform(0.3, 0.4)))
BLOBS.sort(key=lambda b: -b[1])

def draw_popcorn(ctx, cx, cy, U, f=1.0, rot=0.0, leg=0.0, squash=1.0):
    if f <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(1/squash**0.5, squash)
    sc = U * f
    if leg > 0:  # «pierna» que empuja contra la sartén
        ctx.save(); ctx.translate(0, sc * (0.55 + 0.35 * leg)); ctx.scale(1, 1.0 + 0.6*leg)
        ctx.arc(0, 0, sc * 0.26, 0, 2*math.pi); ctx.restore()
        ctx.set_source_rgba(*FOAM_D); ctx.fill()
        ctx.save(); ctx.translate(0, sc * (0.55 + 0.35 * leg)); ctx.scale(1, 1.0 + 0.6*leg)
        ctx.arc(0, -sc*0.02, sc * 0.22, 0, 2*math.pi); ctx.restore()
        ctx.set_source_rgba(*FOAM); ctx.fill()
    for (bx, by, br) in BLOBS:
        ctx.arc(bx * sc, by * sc, br * sc, 0, 2*math.pi); ctx.set_source_rgba(*FOAM_D); ctx.fill()
    for (bx, by, br) in BLOBS:
        ctx.arc(bx * sc - br*sc*0.08, by * sc - br*sc*0.1, br * sc * 0.88, 0, 2*math.pi); ctx.set_source_rgba(*FOAM); ctx.fill()
    # restos de cáscara pegados
    for (bx, by) in [(0.05, 0.5), (-0.12, 0.46), (0.18, 0.42)]:
        ctx.save(); ctx.translate(bx*sc, by*sc); ctx.rotate(bx*4)
        ctx.scale(sc*0.09, sc*0.05); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
        ctx.set_source_rgba(*SHELL); ctx.fill()
    ctx.restore()

# ---------- escenario ----------
PAN_Y = 1180
SMALL = [(150, 0.05, 26), (232, 0.22, 24), (300, 0.5, 22), (690, 0.12, 25), (770, 0.35, 27), (848, 0.62, 23)]
SMALL_POP = [2.7, 8.2, 11.5, 4.6, 16.1, 16.5]

def heat(t):
    if t < 6.3: return 0.25 + 0.35 * seg(t, 0, 6.3)
    if t < 10: return 0.6
    if t < 15: return 0.6 + 0.4 * seg(t, 10, 15)
    if t < 29: return 1.0
    return 1.0 - 0.6 * seg(t, 29, 31.5)

def temp(t):
    if t < 6.3: return lerp(20, 150, einout(seg(t, 0, 6.3)))
    if t < 10: return lerp(150, 160, seg(t, 6.3, 10))
    if t < 15: return lerp(160, 180, einout(seg(t, 10, 15)))
    if t < 30.5: return 180
    return lerp(180, 20, seg(t, 30.5, 32))

def background(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *BG1); g.add_color_stop_rgba(1, *BG2)
    ctx.set_source(g); ctx.paint()
    # patrón de granitos que suben (fondo vivo)
    for i in range(26):
        x = (i * 173) % 1040 + 20; sp = 18 + (i % 5) * 6
        y = (H + 100 - ((t * sp + i * 311) % (H + 200)))
        ctx.save(); ctx.translate(x, y); ctx.rotate(i + t * 0.3)
        ctx.scale(9, 11); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
        ctx.set_source_rgba(1, 0.85, 0.4, 0.06); ctx.fill()
    # resplandor del hornillo
    h = heat(t)
    rg = cairo.RadialGradient(490, PAN_Y + 80, 30, 490, PAN_Y + 80, 620)
    rg.add_color_stop_rgba(0, 1, 0.42, 0.17, 0.35 * h); rg.add_color_stop_rgba(1, 1, 0.42, 0.17, 0)
    ctx.set_source(rg); ctx.paint()

def pan(ctx, t):
    h = heat(t)
    # resistencia del hornillo
    for k in range(3):
        ctx.save(); ctx.translate(490, PAN_Y + 78 + k * 6); ctx.scale(360 - k * 70, 16)
        ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
        ctx.set_source_rgba(lerp(0.35, 1.0, h), lerp(0.1, 0.45, h), lerp(0.1, 0.15, h), 1); ctx.set_line_width(7); ctx.stroke()
    # sartén
    rrect(ctx, 100, PAN_Y, 780, 62, 26); ctx.set_source_rgba(*IRON); ctx.fill()
    rrect(ctx, 92, PAN_Y - 10, 796, 20, 10); ctx.set_source_rgba(*IRON_L); ctx.fill()
    ctx.move_to(130, PAN_Y + 40); ctx.line_to(850, PAN_Y + 40); ctx.set_source_rgba(1, 1, 1, 0.06); ctx.set_line_width(4); ctx.stroke()
    # ondas de calor
    for i in range(5):
        x = 180 + i * 160; ph = t * 2.2 + i
        ctx.move_to(x, PAN_Y - 20)
        for k in range(1, 9):
            ctx.line_to(x + 10 * math.sin(ph + k * 0.9), PAN_Y - 20 - k * 12)
        ctx.set_source_rgba(1, 0.6, 0.3, 0.12 * h); ctx.set_line_width(3); ctx.stroke()

def thermometer(ctx, t, a=1.0):
    if a <= 0: return
    x, top, bot = 850, 720, 1100
    T = temp(t); frac = clamp(T / 200)
    ctx.save()
    rrect(ctx, x - 17, top - 12, 34, bot - top + 30, 17); ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.fill()
    ctx.arc(x, bot + 28, 32, 0, 2*math.pi); ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.fill()
    ctx.arc(x, bot + 28, 23, 0, 2*math.pi); ctx.set_source_rgba(*HOT[:3], a); ctx.fill()
    yv = bot - (bot - top) * frac
    rrect(ctx, x - 8, yv, 16, bot - yv + 20, 8); ctx.set_source_rgba(*HOT[:3], a); ctx.fill()
    for v in (50, 100, 150, 180):
        yy = bot - (bot - top) * v / 200
        ctx.move_to(x - 30, yy); ctx.line_to(x - 18, yy); ctx.set_source_rgba(*CREAM[:3], 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        font(ctx, "DM Sans", 24, True); e = ctx.text_extents(str(v))
        ctx.move_to(x - 36 - e[4], yy + 8); ctx.show_text(str(v)); ctx.new_path()
    big = T >= 179.5
    text_c(ctx, f"{int(round(T))} °C", x - 6, top - 40, 46 if not big else 54, "Anton", BUTTER if big else CREAM, a, maxw=200)
    ctx.restore()

def gauge(ctx, t, p, a=1.0, cx=190, cy=650, r=92):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(lerp(0.6, 1, ease(a)), lerp(0.6, 1, ease(a)))
    ctx.arc(0, 0, r + 10, 0, 2*math.pi); ctx.set_source_rgba(*IRON_L[:3], a); ctx.fill()
    ctx.arc(0, 0, r, 0, 2*math.pi); ctx.set_source_rgba(*CREAM[:3], a); ctx.fill()
    a0, a1 = math.radians(135), math.radians(405)
    ctx.arc(0, 0, r - 14, a0 + (a1 - a0) * 8/12, a1); ctx.set_source_rgba(*HOT[:3], 0.85 * a); ctx.set_line_width(12); ctx.stroke()
    for v in range(0, 13, 2):
        an = a0 + (a1 - a0) * v / 12
        ctx.move_to(math.cos(an) * (r - 22), math.sin(an) * (r - 22)); ctx.line_to(math.cos(an) * (r - 8), math.sin(an) * (r - 8))
        ctx.set_source_rgba(*INK[:3], a); ctx.set_line_width(3); ctx.stroke()
    an = a0 + (a1 - a0) * clamp(p / 12)
    ctx.move_to(-math.cos(an) * 12, -math.sin(an) * 12); ctx.line_to(math.cos(an) * (r - 18), math.sin(an) * (r - 18))
    ctx.set_source_rgba(*hx("D7261E")[:3], a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.arc(0, 0, 10, 0, 2*math.pi); ctx.set_source_rgba(*INK[:3], a); ctx.fill()
    text_c(ctx, f"{p:.0f}", 0, r * 0.62, 38, "Anton", INK, a, maxw=120)
    text_c(ctx, "atm", 0, r + 46, 30, "DM Sans", CREAM, a, True)
    ctx.restore()

def pill(ctx, x, y, w, h, label, badge, state=0.0, a=1.0, scale=1.0, size=60):
    """state: 0 neutro, 1 correcto (agua), -1 descartado."""
    if a <= 0: return
    ctx.save(); ctx.translate(x + w/2, y + h/2); ctx.scale(scale, scale); ctx.translate(-w/2, -h/2)
    if state > 0:
        rrect(ctx, -8, -8, w + 16, h + 16, h/2 + 8); ctx.set_source_rgba(*WATER[:3], 0.35 * a * state); ctx.fill()
    col = CREAM if state >= 0 else GREY
    if state > 0: col = (lerp(CREAM[0], WATER[0], state), lerp(CREAM[1], WATER[1], state), lerp(CREAM[2], WATER[2], state), 1)
    rrect(ctx, 0, 0, w, h, h/2); ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.fill()
    ctx.arc(h/2, h/2, h/2 - 10, 0, 2*math.pi); ctx.set_source_rgba(*INK[:3], a); ctx.fill()
    text_c(ctx, badge, h/2, h/2 + 15, 40, "Anton", col, a)
    text_c(ctx, label, w/2 + h/4, h/2 + size*0.36, size, "Anton", INK, a, maxw=w - h - 20)
    if state < 0:
        ctx.move_to(h - 6, h/2); ctx.line_to(w - 24, h/2); ctx.set_source_rgba(0.85, 0.15, 0.12, a); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()

def wisp(ctx, x, y, t, k, a, length=140, col=(1, 1, 1)):
    ph = (t * 0.9 + k * 0.37) % 1.0
    yy = y - ph * length; al = a * math.sin(math.pi * ph) * 0.8
    ctx.move_to(x, yy)
    for j in range(1, 7):
        ctx.line_to(x + 14 * math.sin(t * 4 + k + j * 0.8), yy - j * 14)
    ctx.set_source_rgba(col[0], col[1], col[2], al); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def check(ctx, x, y, s, a, ok=True):
    ctx.save(); ctx.translate(x, y)
    ctx.arc(0, 0, s, 0, 2*math.pi); ctx.set_source_rgba(*(hx("2BB673")[:3] if ok else hx("D7261E")[:3]), a); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(s * 0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(-s*0.45, 0); ctx.line_to(-s*0.1, s*0.38); ctx.line_to(s*0.5, -s*0.4)
    else:
        ctx.move_to(-s*0.4, -s*0.4); ctx.line_to(s*0.4, s*0.4); ctx.move_to(s*0.4, -s*0.4); ctx.line_to(-s*0.4, s*0.4)
    ctx.stroke(); ctx.restore()

def label(ctx, s, x, y, tx, ty, a):
    if a <= 0: return
    ctx.move_to(x, y); ctx.line_to(tx, ty); ctx.set_source_rgba(*CREAM[:3], 0.85 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.arc(tx, ty, 7, 0, 2*math.pi); ctx.fill()
    font(ctx, "DM Sans", 34, True); e = ctx.text_extents(s)
    bx = x - e[4]/2 - 16
    bx = clamp(bx, 80, 900 - e[4] - 32)
    rrect(ctx, bx, y - 34, e[4] + 32, 50, 25); ctx.set_source_rgba(*CREAM[:3], a); ctx.fill()
    ctx.set_source_rgba(*INK[:3], a); ctx.move_to(bx + 16, y + 3); ctx.show_text(s); ctx.new_path()

# ---------- fotograma ----------
KS = 180
def kernel_y_rest(s): return PAN_Y - 10 - s * 1.1 * 1.0

def small_kernels(ctx, t):
    tt = t if t < 31 else t - 32  # bucle: vuelven a caer al final
    for i, (x, t0, s) in enumerate(SMALL):
        rest = kernel_y_rest(s)
        popped_at = SMALL_POP[i]
        if 30 <= t < 31:
            # palomitas que se desvanecen antes del bucle
            draw_popcorn(ctx, x, rest - s * 0.5, s * 2.0, 1.0 - seg(t, 30, 30.8))
            continue
        if tt < t0 + 0.5:
            u = clamp((tt - (t0 - 0.6)) / 1.1)
            y = lerp(rest - 900, rest, u * u)
            if t >= 31 or t0 - 0.6 <= tt:
                draw_kernel_solid(ctx, x, y, s, rot=i + (1 - u) * 3)
            continue
        if t >= popped_at and t < 30:
            f = back(seg(t, popped_at, popped_at + 0.35))
            hop = 60 * math.sin(math.pi * seg(t, popped_at, popped_at + 0.6))
            draw_popcorn(ctx, x, rest - s * 0.5 * f - hop, s * 2.0, f, rot=i * 0.7)
        else:
            jig = 0
            if t > 2.0:
                ph = (t * (1.3 + i * 0.21) + i * 0.4) % 1.0
                jig = 18 * heat(t) * max(0, math.sin(ph * math.pi * 2)) ** 6
            draw_kernel_solid(ctx, x, rest - jig, s, rot=0.2 * math.sin(t * 3 + i))

def frame(ctx, t):
    background(ctx, t)
    font(ctx, "DM Sans", 28, True)
    text_c(ctx, "EN 30 SEGUNDOS", 490, 200, 28, "DM Sans", CREAM, 0.6, True)
    pan(ctx, t)
    small_kernels(ctx, t)
    rest = kernel_y_rest(KS)

    # ---------- titular ----------
    if t < 6.3:
        text_c(ctx, "¿QUÉ HACE EXPLOTAR", 490, 300, 104, col=CREAM)
        text_c(ctx, "UNA PALOMITA?", 490, 412, 104, col=BUTTER)
    elif t < 10:
        text_c(ctx, "¡EL AGUA!", 490, 340, 130, col=WATER, a=ease(seg(t, 6.3, 6.7)))
    elif t < 15:
        text_c(ctx, "VAPOR ENCERRADO", 490, 330, 104, col=CREAM, a=ease(seg(t, 10, 10.4)))
    elif t < 20.5:
        text_c(ctx, "¡PUM! A 180 °C", 490, 330, 112, col=BUTTER, a=ease(seg(t, 15, 15.3)))
    elif t < 25:
        text_c(ctx, "GIRO: ¿DE DÓNDE", 490, 290, 96, col=CREAM, a=ease(seg(t, 20.5, 20.9)))
        text_c(ctx, "SALE EL ¡POP!?", 490, 396, 96, col=BUTTER, a=ease(seg(t, 20.6, 21.0)))
    elif t < 29:
        text_c(ctx, "¿Y LAS QUE", 490, 290, 100, col=CREAM, a=ease(seg(t, 25, 25.4)))
        text_c(ctx, "NO EXPLOTAN?", 490, 400, 100, col=BUTTER, a=ease(seg(t, 25.1, 25.5)))
    else:
        text_c(ctx, "¿QUÉ HABÍAS", 490, 290, 108, col=CREAM, a=ease(seg(t, 29, 29.4)))
        text_c(ctx, "DICHO TÚ?", 490, 402, 108, col=BUTTER, a=ease(seg(t, 29.1, 29.5)))

    # ---------- opciones ----------
    if t < 10:
        st_air = -ease(seg(t, 6.3, 6.8)); st_wat = ease(seg(t, 6.3, 6.8))
        pul = 1 + 0.04 * math.sin(t * 7) if t < 6.3 else 1.0
        a = 1.0 - seg(t, 9.4, 10)
        yb = 460 if t < 6.3 else lerp(460, 420, ease(seg(t, 6.3, 6.8)))
        pill(ctx, 95, yb, 380, 110, "AIRE", "A", st_air, a, pul)
        pill(ctx, 505, yb, 380, 110, "AGUA", "B", st_wat, a, pul if t < 6.3 else 1 + 0.06 * math.sin(math.pi * seg(t, 6.3, 7.0)))
        if t >= 6.3:
            check(ctx, 860, yb + 10, 30, ease(seg(t, 6.5, 6.9)), True)
    if t >= 29:
        a = ease(seg(t, 29.2, 29.7)); pul = 1 + 0.05 * math.sin(t * 6)
        pill(ctx, 95, 470, 380, 110, "AIRE", "A", 0, a, pul)
        pill(ctx, 505, 470, 380, 110, "AGUA", "B", 0, a, 1 + 0.05 * math.sin(t * 6 + math.pi))

    # ---------- termómetro y manómetro ----------
    thermometer(ctx, t, (1.0 if t < 30.5 else 1 - seg(t, 31.2, 31.8)) * (1 - seg(t, 20.5, 20.9) + seg(t, 25.0, 25.4)))
    if 10.2 <= t < 15.4:
        p = lerp(1, 10, einout(seg(t, 10.6, 14.9)))
        if t >= 15: p = lerp(10, 1, seg(t, 15, 15.3))
        gauge(ctx, t, p, ease(seg(t, 10.2, 10.6)) * (1 - seg(t, 15.1, 15.4)))
    if 25.6 <= t < 29.3:
        p = 2.8 + 0.6 * math.sin(t * 5) + 0.3 * math.sin(t * 13)
        gauge(ctx, t, p, ease(seg(t, 25.6, 26.0)) * (1 - seg(t, 28.9, 29.3)))
        if t > 26.4:
            a = ease(seg(t, 26.4, 26.8)) * (1 - seg(t, 28.9, 29.3))
            text_c(ctx, "nunca llega a 10", 190, 830, 30, "DM Sans", BUTTER, a, True, 260)

    # ---------- grano gigante ----------
    if t < 6.3 or t >= 30.0:
        if t >= 30.0:
            u = seg(t, 30.0, 32.0); y = lerp(-300, 790, u ** 1.6)
            draw_kernel_solid(ctx, 490, y, KS, rot=0.3 * (1 - u))
            for k in range(3):
                ctx.move_to(420 + k * 70, y - 260 - k * 10); ctx.line_to(420 + k * 70, y - 360 - k * 10)
                ctx.set_source_rgba(*CREAM[:3], 0.35 * u); ctx.set_line_width(5); ctx.stroke()
        else:
            T0 = 0.35
            if t < T0:
                y = 790 + (rest - 790) * (t / T0) ** 2; sx = sy = 1.0; rot = 0.25 * (1 - t / T0)
                for k in range(3):  # líneas de velocidad
                    ctx.move_to(420 + k * 70, y - 230 - k * 10); ctx.line_to(420 + k * 70, y - 330 - k * 10)
                    ctx.set_source_rgba(*CREAM[:3], 0.45); ctx.set_line_width(5); ctx.stroke()
            else:
                u = t - T0
                b = abs(math.sin(u * 9)) * 55 * math.exp(-u * 4.5)
                y = rest - b
                sq = 0.16 * math.exp(-u * 7) * math.cos(u * 18)
                sx, sy = 1 + sq, 1 - sq
                wob = 0.02 + 0.08 * seg(t, 1, 6.3)
                rot = wob * math.sin(t * 22) * seg(t, 0.8, 1.5)
                hop = 14 * max(0, math.sin(t * 5.5)) ** 8 * seg(t, 3, 6)
                y -= hop
            if t < T0 + 0.3:
                # polvo del impacto
                for k in range(8):
                    a2 = clamp((t - T0) / 0.3); ang = math.pi + k * math.pi / 7
                    ctx.arc(490 + math.cos(ang) * (190 + 120 * a2), PAN_Y - 18 + math.sin(ang) * 20 * a2, 8 * (1 - a2) + 1, 0, 2*math.pi)
                    ctx.set_source_rgba(*BUTTER[:3], 0.8 * (1 - a2) if t > T0 else 0); ctx.fill()
            draw_kernel_solid(ctx, 490, y, KS, rot, sx, sy)
    elif t < 15:
        # corte por dentro (barrido de arriba abajo)
        y = rest
        steam = einout(seg(t, 10.4, 14.6)) if t >= 10 else 0
        bulge = 1 + 0.05 * seg(t, 11, 15) ** 2 + 0.012 * math.sin(t * 30) * seg(t, 12, 15)
        rot = 0.02 * math.sin(t * 25) * seg(t, 12, 15)
        w = ease(seg(t, 6.3, 6.85))
        draw_kernel_solid(ctx, 490, y, KS)
        ctx.save(); ctx.rectangle(0, 0, W, (y - KS * 1.2) + w * KS * 2.5); ctx.clip()
        draw_kernel_cut(ctx, 490, y, KS, t, steam, bulge, rot)
        ctx.restore()
        if w < 1:
            yl = (y - KS * 1.2) + w * KS * 2.5
            ctx.move_to(260, yl); ctx.line_to(720, yl); ctx.set_source_rgba(*CREAM[:3], 0.9); ctx.set_line_width(4); ctx.stroke()
        if t < 10:
            label(ctx, "cáscara dura", 230, 690, 490 - KS * 0.8, y - KS * 0.6, ease(seg(t, 7.0, 7.4)) * (1 - seg(t, 9.6, 10)))
            label(ctx, "almidón", 720, 760, 490 + KS * 0.3, y - KS * 0.2, ease(seg(t, 7.6, 8.0)) * (1 - seg(t, 9.6, 10)))
            label(ctx, "agua: 14 %", 470, 600, 490 + 0.15 * KS, y - 0.66 * KS, ease(seg(t, 6.9, 7.3)) * (1 - seg(t, 9.6, 10)))
        if t > 12.5:
            for k in range(6):  # grietas que aparecen
                pass
    elif t < 25:
        U = 300
        if t < 20.5:
            f = back(seg(t, 15.0, 15.45))
            cy = lerp(rest, PAN_Y - 10 - U * 0.88, ease(seg(t, 15.0, 15.45)))
            rot = 0; leg = 0; squash = 1; jump = 0
            if 17.6 <= t < 18.3:
                leg = einout(seg(t, 17.6, 18.2)); squash = 1 - 0.08 * leg
            elif 18.3 <= t < 19.7:
                u = seg(t, 18.3, 19.7); jump = 330 * math.sin(math.pi * u); rot = 2 * math.pi * 0.75 * ease(u)
                leg = max(0, 1 - u * 5)
            elif 19.7 <= t < 20.1:
                u = seg(t, 19.7, 20.1); squash = 1 - 0.1 * math.sin(math.pi * u); rot = 2 * math.pi * 0.75
            elif t >= 20.1:
                rot = 2 * math.pi * 0.75
            # cáscara que salta en trozos
            if t < 16.6:
                u = t - 15.0
                for k, (vx, vy, sp) in enumerate([(-520, -700, 5), (560, -620, -6), (-160, -900, 7), (300, -820, 4)]):
                    x = 490 + vx * u; yv = rest - 80 + vy * u + 900 * u * u
                    ctx.save(); ctx.translate(x, yv); ctx.rotate(sp * u)
                    ctx.arc(0, 0, 60, math.pi * 1.1, math.pi * 1.9); ctx.set_source_rgba(*SHELL[:3], 1 - seg(t, 16.0, 16.6))
                    ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.restore()
                # anillo de choque suave
                r = 200 + 500 * ease(seg(t, 15.0, 15.8))
                ctx.arc(490, rest, r, 0, 2 * math.pi); ctx.set_source_rgba(*BUTTER[:3], 0.35 * (1 - seg(t, 15.0, 15.8))); ctx.set_line_width(14); ctx.stroke()
            # sombra
            ctx.save(); ctx.translate(490, PAN_Y - 6); ctx.scale(230 * (1 - jump / 700), 14); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
            if t < 15.45:
                draw_kernel_cut(ctx, 490, rest, KS * (1 - 0.3 * seg(t, 15, 15.2)), t, 1.0, 1.05)
            draw_popcorn(ctx, 490, cy - jump, U, f, rot, leg, squash)
            if 15.6 <= t < 17.6:
                a = ease(seg(t, 15.6, 16.0)) * (1 - seg(t, 17.3, 17.6))
                # comparación de tamaño: grano original punteado
                ctx.save(); ctx.set_dash([12, 10])
                kernel_path(ctx, 170, 800, 70); ctx.set_source_rgba(*BUTTER[:3], a); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
                text_c(ctx, "antes", 170, 930, 30, "DM Sans", BUTTER, a, True)
                text_c(ctx, "×8", 175, 640, 76, "Anton", BUTTER, a)
            if 17.6 <= t < 20.5:
                a = ease(seg(t, 17.6, 17.9)) * (1 - seg(t, 20.2, 20.5))
                rrect(ctx, 90, 600, 250, 120, 24); ctx.set_source_rgba(*CREAM[:3], a); ctx.fill()
                text_c(ctx, "0,02 s", 215, 672, 58, "Anton", INK, a)
                text_c(ctx, "a cámara lenta", 215, 708, 24, "DM Sans", INK, a, True)
        else:
            # giro: el «pop» es el vapor
            sc = lerp(1.0, 0.7, ease(seg(t, 20.5, 21.0)))
            Uc = U * sc; cy = PAN_Y - 10 - Uc * 0.88
            ctx.save(); ctx.translate(490, PAN_Y - 6); ctx.scale(230 * sc, 14); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
            draw_popcorn(ctx, 490, cy, Uc, 1.0, 2 * math.pi * 0.75)
            if t > 22.4:
                # chorros de vapor y ondas de sonido
                av = ease(seg(t, 22.4, 22.8))
                for k in range(6):
                    wisp(ctx, 400 + k * 36, cy - Uc * 0.55, t, k, av, 160)
                for k in range(3):
                    ph = ((t - 22.4) * 1.6 + k / 3) % 1.0
                    r = 120 + ph * 260
                    for side in (-1, 1):
                        ctx.arc(490, cy - 40, r, (-0.35 if side > 0 else math.pi - 0.35), (0.35 if side > 0 else math.pi + 0.35))
                        ctx.set_source_rgba(*WATER[:3], av * (1 - ph) * 0.9); ctx.set_line_width(8); ctx.new_sub_path(); ctx.stroke()
            # tarjetas
            a1 = ease(seg(t, 21.0, 21.4))
            rrect(ctx, 85, 520, 380, 170, 28); ctx.set_source_rgba(*CREAM[:3], a1); ctx.fill()
            text_c(ctx, "LA CÁSCARA", 275, 590, 48, "Anton", INK, a1, maxw=330)
            text_c(ctx, "AL ROMPERSE", 275, 648, 48, "Anton", INK, a1, maxw=330)
            check(ctx, 450, 530, 30, ease(seg(t, 21.9, 22.2)), False)
            if t > 22.2:
                ctx.move_to(110, 605); ctx.line_to(110 + 330 * ease(seg(t, 21.9, 22.3)), 625)
                ctx.set_source_rgba(0.85, 0.15, 0.12, a1); ctx.set_line_width(7); ctx.stroke()
            a2 = ease(seg(t, 22.4, 22.8))
            rrect(ctx, 515, 520, 380, 170, 28); ctx.set_source_rgba(*WATER[:3], a2); ctx.fill()
            text_c(ctx, "EL VAPOR QUE", 705, 590, 48, "Anton", INK, a2, maxw=330)
            text_c(ctx, "SALE DE GOLPE", 705, 648, 48, "Anton", INK, a2, maxw=330)
            check(ctx, 880, 530, 30, ease(seg(t, 22.8, 23.1)), True)
    elif t < 30.3:
        # la palomita se va y entra el grano que no explota
        U = 300 * 0.7
        if t < 25.8:
            u = seg(t, 25.0, 25.8); cy = PAN_Y - 10 - U * 0.88 - 500 * math.sin(math.pi * u * 0.9)
            draw_popcorn(ctx, 490 + 700 * u, cy, U, 1.0, 2 * math.pi * (0.75 + u))
        s = 150; ry = kernel_y_rest(s)
        u = ease(seg(t, 25.3, 26.0))
        x = lerp(-200, 490, u)
        out = seg(t, 29.55, 30.0); yk = ry + 600 * out * out
        if out < 1:
            draw_kernel_solid(ctx, x, yk, s, rot=-0.2 * (1 - u) + 0.03 * math.sin(t * 20) * seg(t, 26, 29), crack=ease(seg(t, 26.0, 26.6)))
            if t > 26.4 and out == 0:
                for k in range(4):
                    wisp(ctx, x + 0.38 * s + k * 6, yk - 0.2 * s, t * 1.3, k * 2.3, ease(seg(t, 26.4, 26.8)), 120)
                label(ctx, "grieta", 700, 760, x + 0.4 * s, yk - 0.45 * s, ease(seg(t, 26.6, 27.0)) * (1 - seg(t, 28.8, 29.0)))

    # ---------- subtítulos ----------
    caps = [
        (0.0, 6.3, None),
        (6.3, 10.0, "Dentro del grano hay un 14 % de agua, encerrada en una cáscara muy dura."),
        (10.0, 12.6, "Al calentarse, el agua se convierte en vapor… y no tiene por dónde salir."),
        (12.6, 15.0, "La presión sube hasta unas 10 atmósferas: más de 4 veces la de una rueda de coche."),
        (15.0, 17.6, "La cáscara revienta y el almidón se hincha como una espuma: ocupa unas 8 veces más."),
        (17.6, 20.5, "Y salta gracias a una «pierna» de espuma que empuja contra la sartén."),
        (20.5, 25.0, "Un estudio de 2015 lo grabó a 2.900 imágenes por segundo: el ruido apunta al vapor, no a la cáscara."),
        (25.0, 29.0, "Si la cáscara tiene una grieta o el grano está seco, el vapor se escapa poco a poco."),
        (29.0, 32.0, "Escribe AIRE o AGUA en comentarios. Solo una palabra."),
    ]
    for a0, a1, s in caps:
        if a0 <= t < a1:
            al = ease(seg(t, a0, a0 + 0.3)) * (1 - seg(t, a1 - 0.2, a1) if a1 < 32 else 1)
            if s is None:
                # cuenta atrás con la escena en marcha
                ctx.save(); rrect(ctx, 80, 1302, 820, 186, 34); ctx.set_source_rgba(0.06, 0.06, 0.2, 0.72); ctx.fill(); ctx.restore()
                text_c(ctx, "¿Tú qué dices?", 400, 1420, 66, "Anton", CREAM)
                n = 5 - int(clamp(t - 1.3, 0, 4.99)) if t >= 1.3 else 5
                pop = 1 + 0.25 * (1 - seg((t - 1.3) % 1.0 if t >= 1.3 else 1, 0, 0.25))
                ctx.save(); ctx.translate(780, 1395); ctx.scale(pop, pop)
                ctx.arc(0, 0, 62, 0, 2*math.pi); ctx.set_source_rgba(*HOT); ctx.fill()
                # arco de progreso del segundo
                fr = ((t - 1.3) % 1.0) if t >= 1.3 else 0
                ctx.arc(0, 0, 70, -math.pi/2, -math.pi/2 + 2*math.pi*fr); ctx.set_source_rgba(*BUTTER); ctx.set_line_width(8); ctx.stroke()
                text_c(ctx, str(n), 0, 30, 84, "Anton", CREAM)
                ctx.restore()
            else:
                caption(ctx, s, al)

# ---------- audio ----------
SR = 44100
N = int(SR * DUR)
mix = np.zeros(N)
def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig)); mix[i:j] += sig[:j - i] * gain
def tt(d): return np.arange(int(d * SR)) / SR
def ep(f, d, vel=1.0):
    x = tt(d); env = np.exp(-x * 2.6) * np.minimum(1, x * 400)
    I = 1.8 * np.exp(-x * 7)
    s = np.sin(2*np.pi*f*x + I * np.sin(2*np.pi*f*x)) * env + 0.25 * np.sin(2*np.pi*2*f*x) * np.exp(-x * 6)
    return s * vel
def bass(f, d):
    x = tt(d); env = np.exp(-x * 3.5) * np.minimum(1, x * 300)
    return (np.sin(2*np.pi*f*x) + 0.35 * np.sin(2*np.pi*2*f*x)) * env
rng = np.random.default_rng(3)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(sig, k):
    if k <= 1: return sig
    c = np.cumsum(np.concatenate([np.zeros(k), sig])); return (c[k:] - c[:-k]) / k
def hp(sig, k=8): return sig - lp(sig, k)
def brush(d=0.12):
    x = tt(d); return hp(noise(d), 6) * np.exp(-x * 30)
def pop_sfx(big=False):
    d = 0.18 if big else 0.09; x = tt(d)
    n = hp(noise(d), 4) * np.exp(-x * (25 if big else 60))
    f = np.where(True, 700 * np.exp(-x * 14) + 220, 0)
    b = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-x * (18 if big else 35))
    s = 0.7 * n + 0.6 * b
    if big:
        s += 0.9 * np.sin(2*np.pi*85*x) * np.exp(-x * 12)
    return s
def thud(f0=80, d=0.35):
    x = tt(d); f = f0 * (1 + 1.5 * np.exp(-x * 30))
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-x * 10) + 0.3 * lp(noise(d), 6) * np.exp(-x * 25)
def tick():
    x = tt(0.08); return (np.sin(2*np.pi*1900*x) + 0.5*np.sin(2*np.pi*950*x)) * np.exp(-x * 70)
def bell():
    x = tt(1.6); return sum(a * np.sin(2*np.pi*f*x) * np.exp(-x * k) for f, a, k in [(1568, 0.6, 3), (2349, 0.3, 4), (3136, 0.2, 6), (784, 0.4, 2.5)])

def m2f(m): return 440 * 2 ** ((m - 69) / 12)
BEAT = 0.5; BAR = 2.0
CH = [[55, 59, 62, 66], [52, 55, 59, 62], [48, 52, 55, 59], [50, 54, 57, 60]]  # Gmaj7 Em7 Cmaj7 D7
ROOT = [43, 40, 36, 38]
WALK = [[0, 7, 9, 11], [0, 3, 7, 10], [0, 4, 7, 11], [0, 4, 7, 3]]
MEL = [[74, 71, 69, 67], [67, 69, 71, 74], [76, 74, 71, 69], [69, 66, 67, 69]]
for b in range(16):
    t0 = b * BAR; c = b % 4
    if t0 >= DUR: break
    section = "intro" if t0 < 6.3 else ("calm" if 20.5 <= t0 < 25 else "full")
    # bajo
    for k in range(4):
        tb = t0 + k * BEAT
        if section == "intro" and k % 2 == 1: continue
        add(bass(m2f(ROOT[c] + WALK[c][k]), 0.48), tb, 0.30)
    # piano eléctrico
    if section == "intro":
        for n in CH[c]: add(ep(m2f(n), 1.9), t0, 0.07)
    else:
        for off, v, d in [(0, 0.10, 0.6), (0.75, 0.08, 0.5), (1.5, 0.07, 0.4)]:
            for n in CH[c]: add(ep(m2f(n), d), t0 + off, v)
    # escobillas
    if section == "full":
        for k in range(8):
            add(brush(0.08), t0 + k * 0.25, 0.05 if k % 2 else 0.035)
        add(brush(0.16), t0 + 0.5, 0.12); add(brush(0.16), t0 + 1.5, 0.12)
    # melodía
    if t0 >= 10 and section == "full":
        for k, n in enumerate(MEL[c]):
            add(ep(m2f(n + 12), 0.45), t0 + k * BEAT + (0.25 if k == 3 else 0), 0.07)
# cierre en sol
add(sum(ep(m2f(n + 12), 1.2) for n in [55, 59, 62, 67]), 31.0, 0.05)

# efectos
add(thud(70, 0.4), 0.35, 0.55)
for (x, t0, s) in SMALL:
    add(thud(160, 0.12), t0 + 0.5, 0.12)
for k in range(5): add(tick(), 1.3 + k, 0.22)
for tp in SMALL_POP: add(pop_sfx(), tp, 0.35)
add(bell(), 6.3, 0.22)
siz = lp(noise(5.0), 3) * np.linspace(0.02, 0.16, int(5.0 * SR)); add(siz, 10.0)
add(pop_sfx(True), 15.0, 0.75)
wh = noise(0.6); wx = tt(0.6); add(lp(wh, 5) * np.sin(np.pi * wx / 0.6) ** 2, 18.2, 0.25)
add(thud(110, 0.25), 19.68, 0.3)
for k in range(5): add(lp(noise(0.35), 2) * np.sin(np.pi * tt(0.35) / 0.35), 22.4 + k * 0.62, 0.12)
leak = hp(noise(2.6), 3) * 0.05 * np.minimum(1, tt(2.6) * 3); add(leak, 26.4)
add(thud(90, 0.3), 25.95, 0.2)

mix = np.tanh(mix * 1.1)
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.86
fade = int(0.25 * SR); mix[-fade:] *= np.linspace(1, 0.3, fade)
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()

# ---------- vídeo ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
nf = int(DUR * FPS)
for i in range(nf):
    t = i / FPS
    ctx.save(); frame(ctx, t); ctx.restore()
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
print("ok", OUT)
