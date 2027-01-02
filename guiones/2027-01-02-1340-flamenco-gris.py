"""¿El flamenco nace ROSA o GRIS? — En 30 Segundos, 2 ene 2027.
Diseño propio: salina al amanecer en papel recortado (cielo lila-melocotón, colinas en capas,
costra de sal), nido de barro en forma de cono, huevo que cae, cría gris, cadena algas → artemia →
flamenco, fila de edades y leche de buche roja que destiñe a los padres.
Música: kalimba en re mayor 6/8 a 100 pulsos con bajo pizzicato y maraca.
Uso: python3 guiones/2027-01-02-1340-flamenco-gris.py videos/2027-01-02-flamenco-gris.mp4
"""
import sys, math, subprocess, wave, random
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.5
OUT = sys.argv[1]
WAV = "/tmp/_flamenco.wav"
random.seed(7); np.random.seed(7)

# ---------------- paleta
def hx(s): return tuple(int(s[i:i+2], 16)/255 for i in (0, 2, 4))
SKY1, SKY2 = hx("B6A3DA"), hx("F9CBA7")
HILL1, HILL2, HILL3 = hx("8E7BB8"), hx("A48BC2"), hx("C3A2C6")
WATER, WATER2 = hx("A9D3CD"), hx("8FC0BB")
SALT = hx("F6F1EA")
MUD, MUD2 = hx("9C7A5B"), hx("7E5F44")
PLUM = hx("3B1E3F")
CREAM = hx("FFF8EE")
PINK = hx("FF6F91"); PINK2 = hx("F2477A"); PINKL = hx("FFB3C6")
GREY = hx("A4A2A8"); GREYD = hx("7D7B83"); GREYL = hx("C9C7CC")
RED = hx("E0233D")
ALGA = hx("5FA84F"); SHRIMP = hx("FF8A3D")
BLACK = hx("231A24")

def mix(a, b, t):
    t = max(0.0, min(1.0, t)); return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return 1-(1-x)**3
def eio(x): x = cl(x); return x*x*(3-2*x)
def back(x):
    x = cl(x); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def seg(t, a, b): return cl((t-a)/(b-a))

# ---------------- AUDIO
SR = 44100; N = int(SR*DUR); T = np.arange(N)/SR; mixb = np.zeros(N)
def midi(m): return 440*2**((m-69)/12)
def add(sig, t0, gain=1.0):
    s = int(t0*SR); e = min(N, s+len(sig))
    if s < N and e > s: mixb[s:e] += gain*sig[:e-s]
def kalimba(f, d=1.2):
    t = np.arange(int(d*SR))/SR
    env = np.exp(-t*4.5)*np.minimum(1, t/0.004)
    return env*(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*18)+0.15*np.sin(4*np.pi*f*t))
def pizz(f, d=0.5):
    t = np.arange(int(d*SR))/SR
    env = np.exp(-t*9)*np.minimum(1, t/0.003)
    return env*(np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))
def noise(d, decay, hp=True):
    n = np.random.randn(int(d*SR))
    if hp: n = np.diff(n, prepend=0)
    t = np.arange(len(n))/SR
    return n*np.exp(-t*decay)
def tone(f, d, decay=6):
    t = np.arange(int(d*SR))/SR
    return np.sin(2*np.pi*f*t)*np.exp(-t*decay)*np.minimum(1, t/0.005)

BEAT = 60/100/2   # corchea en 6/8 (pulso con puntillo = 100)
# progresión D - Bm - G - A (compás de 6 corcheas)
chords = [(62, 66, 69), (59, 62, 66), (55, 59, 62), (57, 61, 64)]
bass = [38, 35, 43, 45]
pat = [0, 2, 1, 2, 0, 1]
bar = 6*BEAT; nb = int(DUR/bar)+1
melody = [74, 76, 78, 81, 78, 76, 74, 71, 73, 74, 76, 73]
silence = [(5.6, 6.5)]  # pausa antes de la respuesta
def silent(t): return any(a <= t < b for a, b in silence)
for k in range(nb):
    t0 = k*bar; c = chords[k % 4]
    for j in range(6):
        tt = t0+j*BEAT
        if tt >= DUR-0.3 or silent(tt): continue
        add(kalimba(midi(c[pat[j]]+12), 0.9), tt, 0.10)
        if j in (0, 3): add(pizz(midi(bass[k % 4]) if j == 0 else midi(bass[k % 4]+7)), tt, 0.22)
        add(noise(0.06, 80), tt, 0.010 if j % 3 else 0.02)
    if k >= 2 and not silent(t0):
        m = melody[k % len(melody)]
        add(kalimba(midi(m), 1.4), t0, 0.12)
        add(kalimba(midi(melody[(k+5) % len(melody)]), 1.0), t0+3*BEAT, 0.08)
# efectos
add(tone(90, 0.35, 10), 0.42, 0.35); add(noise(0.1, 60, False), 0.42, 0.15)   # huevo aterriza en el barro
for tc_ in (1.6, 3.1, 4.6):                                      # grietas
    add(noise(0.05, 120), tc_, 0.25); add(noise(0.04, 150), tc_+0.07, 0.18)
for i, tc_ in enumerate((1.2, 2.2, 3.2, 4.2, 5.2)):              # cuenta atrás (tacos)
    add(tone(1200-i*60, 0.12, 30), tc_, 0.18)
add(noise(0.15, 40), 6.5, 0.35); add(tone(880, 0.8, 4)+tone(1320, 0.8, 5), 6.55, 0.18)  # ¡crac! + campanilla
for i in range(14):                                              # burbujas de pigmento
    add(tone(500+i*40, 0.08, 40), 11.0+i*0.35, 0.07)
for i in range(6):                                               # gotas de leche de buche
    add(tone(1500-i*50, 0.1, 35)*np.linspace(1, 0.6, int(0.1*SR)), 20.4+i*0.55, 0.12)
for i in range(8):                                               # pienso que cae
    add(noise(0.03, 200), 25.9+i*0.09, 0.15)
add(tone(90, 0.35, 10), 31.05, 0.25)                             # bucle
mixb *= np.minimum(1, (DUR-T)/0.6)
mixb = mixb/np.max(np.abs(mixb))*0.85
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mixb*32767).astype('<i2').tobytes()); w.close()

# ---------------- DIBUJO
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
# textura de papel
g = (np.random.rand(H//2, W//2)*255).astype(np.uint8)
tex = np.zeros((H//2, W//2, 4), np.uint8); tex[..., 0] = g; tex[..., 1] = g; tex[..., 2] = g; tex[..., 3] = 255
paper = cairo.ImageSurface.create_for_data(bytearray(tex.tobytes()), cairo.FORMAT_ARGB32, W//2, H//2)

def rgb(c, a=1.0): ctx.set_source_rgba(c[0], c[1], c[2], a)
def font(name, size, bold=False):
    ctx.select_font_face(name, 0, 1 if bold else 0); ctx.set_font_size(size)
def text(s, x, y, size, col, fnt="Anton", a=1.0, anchor="c", bold=False, maxw=820):
    font(fnt, size, bold); ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 18:
        size -= 2; font(fnt, size, bold); ex = ctx.text_extents(s)
    if anchor == "c": xx = x-ex[4]/2-ex[0]
    elif anchor == "l": xx = x-ex[0]
    else: xx = x-ex[4]-ex[0]
    ctx.move_to(xx, y); rgb(col, a); ctx.show_text(s)
    return ex[4]
def shadow_text(s, x, y, size, col, sh=PLUM, a=1.0, fnt="Anton", maxw=820):
    text(s, x+5, y+6, size, sh, fnt, a*0.35, maxw=maxw); text(s, x, y, size, col, fnt, a, maxw=maxw)
def rrect(x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); ctx.close_path()
def paper_card(x, y, w, h, col, a=1.0, r=26):
    rrect(x+8, y+10, w, h, r); rgb(PLUM, 0.22*a); ctx.fill()
    rrect(x, y, w, h, r); rgb(col, a); ctx.fill()
def pill(s, cx, y, size, fg, bg, a=1.0, pad=34, scale=1.0):
    font("Anton", size); ex = ctx.text_extents(s); w = ex[4]+2*pad; h = size*1.32
    ctx.save(); ctx.translate(cx, y+h/2); ctx.scale(scale, scale); ctx.translate(-cx, -(y+h/2))
    paper_card(cx-w/2, y, w, h, bg, a, r=h/2)
    text(s, cx, y+h*0.5+size*0.42, size, fg, a=a); ctx.restore()
    return w

def background(t, pan=0.0):
    gr = cairo.LinearGradient(0, 0, 0, 1150); gr.add_color_stop_rgb(0, *SKY1); gr.add_color_stop_rgb(1, *SKY2)
    ctx.set_source(gr); ctx.rectangle(0, 0, W, 1150); ctx.fill()
    # sol bajo
    sx, sy = 760-pan*0.2, 1000-min(t, 31)*2.5
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 300); rg.add_color_stop_rgba(0, 1, 0.93, 0.8, 0.9); rg.add_color_stop_rgba(1, 1, 0.9, 0.8, 0)
    ctx.set_source(rg); ctx.paint()
    ctx.arc(sx, sy, 95, 0, 2*math.pi); rgb(hx("FFE7C2")); ctx.fill()
    # colinas recortadas en capas
    for col, base, amp, fr, ph, par in ((HILL3, 1010, 60, 0.004, 1.0, 0.15), (HILL2, 1060, 45, 0.006, 2.2, 0.3), (HILL1, 1110, 35, 0.009, 0.4, 0.5)):
        ctx.move_to(0, H)
        for x in range(0, W+21, 20):
            xx = x+pan*par
            ctx.line_to(x, base-amp*(0.6*math.sin(xx*fr+ph)+0.4*math.sin(xx*fr*2.3+ph*1.7)))
        ctx.line_to(W, H); ctx.close_path(); rgb(col); ctx.fill()
    # laguna
    gr = cairo.LinearGradient(0, 1120, 0, H); gr.add_color_stop_rgb(0, *WATER); gr.add_color_stop_rgb(1, *WATER2)
    ctx.set_source(gr); ctx.rectangle(0, 1120, W, H-1120); ctx.fill()
    for i in range(7):  # reflejos
        y = 1160+i*55; off = math.sin(t*1.3+i)*30
        ctx.set_line_width(5); rgb(CREAM, 0.35)
        ctx.move_to(120+off+i*37 % 200, y); ctx.line_to(330+off+i*37 % 200, y); ctx.stroke()
    # costra de sal
    ctx.move_to(0, 1420)
    for x in range(0, W+21, 30): ctx.line_to(x, 1420+12*math.sin(x*0.03)+6*math.sin(x*0.11))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); rgb(SALT); ctx.fill()

def grain():
    ctx.save(); ctx.scale(2, 2); ctx.set_source_surface(paper, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT) if hasattr(cairo, "OPERATOR_SOFT_LIGHT") else None
    ctx.paint_with_alpha(0.10); ctx.restore(); ctx.set_operator(cairo.OPERATOR_OVER)

def nest(x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-170, 0); ctx.curve_to(-120, -20, -100, -110, -80, -120); ctx.line_to(80, -120)
    ctx.curve_to(100, -110, 120, -20, 170, 0); ctx.close_path(); rgb(MUD); ctx.fill()
    ctx.move_to(-80, -120); ctx.line_to(80, -120); ctx.line_to(60, -105); ctx.line_to(-60, -105); ctx.close_path(); rgb(MUD2); ctx.fill()
    ctx.set_line_width(4); rgb(MUD2, 0.6)
    for i in range(4):
        ctx.move_to(-140+i*15, -18-i*25); ctx.curve_to(-60, -25-i*25, 60, -25-i*25, 140-i*15, -18-i*25); ctx.stroke()
    ctx.restore()

def egg(x, y, rot=0.0, cracks=0.0, s=1.0, top_off=None):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    def shape():
        ctx.move_to(0, -130); ctx.curve_to(70, -130, 95, -30, 95, 20); ctx.curve_to(95, 80, 50, 110, 0, 110)
        ctx.curve_to(-50, 110, -95, 80, -95, 20); ctx.curve_to(-95, -30, -70, -130, 0, -130); ctx.close_path()
    if top_off is None:
        shape(); rgb(PLUM, 0.2); ctx.save(); ctx.translate(8, 10); ctx.restore(); ctx.fill_preserve()
        rgb(CREAM); ctx.fill()
        ctx.arc(-35, -60, 22, 0, 2*math.pi); rgb((1, 1, 1), 0.8); ctx.fill()
        ctx.move_to(95, 20); ctx.curve_to(95, 80, 50, 110, 0, 110); ctx.curve_to(40, 90, 80, 60, 95, 20); rgb(hx("E8DCCB")); ctx.fill()
        if cracks > 0:
            ctx.set_line_width(5); rgb(PLUM, 0.85); ctx.set_line_join(cairo.LINE_JOIN_MITER)
            pts = [(-92, -10), (-60, -30), (-35, -5), (-5, -35), (20, -8), (50, -38), (75, -12), (93, -25)]
            n = cracks*(len(pts)-1)
            ctx.move_to(*pts[0])
            for i in range(1, len(pts)):
                if i <= n: ctx.line_to(*pts[i])
                else:
                    f = n-(i-1)
                    if f > 0: ctx.line_to(pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f)
                    break
            ctx.stroke()
    else:
        # cáscara rota: mitad inferior con borde dentado
        zig = [(-95, -20), (-65, -40), (-35, -15), (-5, -45), (25, -15), (55, -45), (80, -18), (95, -30)]
        ctx.move_to(*zig[0])
        for p in zig[1:]: ctx.line_to(*p)
        ctx.curve_to(95, 80, 50, 110, 0, 110); ctx.curve_to(-50, 110, -95, 80, -95, 20); ctx.close_path()
        rgb(CREAM); ctx.fill()
        ctx.save(); ctx.translate(top_off[0], top_off[1]); ctx.rotate(top_off[2])
        ctx.move_to(*zig[0])
        for p in zig[1:]: ctx.line_to(*p)
        ctx.curve_to(95, -60, 60, -130, 0, -130); ctx.curve_to(-60, -130, -95, -60, -95, -20); ctx.close_path()
        rgb(CREAM); ctx.fill(); ctx.restore()
    ctx.restore()

def chick(x, y, s=1.0, col=GREY, t=0.0, bob=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # patas cortas y gruesas
    ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgb(GREYD)
    ctx.move_to(-22, -30); ctx.line_to(-26, 0); ctx.move_to(22, -30); ctx.line_to(26, 0); ctx.stroke()
    # cuerpo de plumón
    yb = -95+bob
    for i in range(26):
        a = i/26*2*math.pi; r = 72+6*math.sin(i*2.7)
        ctx.arc(math.cos(a)*r*0.9, yb+math.sin(a)*r*0.8, 16, 0, 2*math.pi); rgb(mix(col, GREYL, 0.2)); ctx.fill()
    ctx.save(); ctx.translate(0, yb); ctx.scale(1, 0.85); ctx.arc(0, 0, 75, 0, 2*math.pi); ctx.restore(); rgb(col); ctx.fill()
    ctx.save(); ctx.translate(-20, yb+10); ctx.scale(1.3, 0.8); ctx.arc(0, 0, 30, 0, 2*math.pi); ctx.restore(); rgb(mix(col, GREYD, 0.35)); ctx.fill()
    # cabeza
    hy = yb-85+bob*0.5
    for i in range(14):
        a = i/14*2*math.pi; ctx.arc(30+math.cos(a)*42, hy+math.sin(a)*40, 10, 0, 2*math.pi); rgb(mix(col, GREYL, 0.2)); ctx.fill()
    ctx.arc(30, hy, 44, 0, 2*math.pi); rgb(col); ctx.fill()
    ctx.arc(46, hy-8, 7, 0, 2*math.pi); rgb(BLACK); ctx.fill()
    ctx.arc(48, hy-10, 2.5, 0, 2*math.pi); rgb(CREAM); ctx.fill()
    # pico recto
    ctx.move_to(68, hy-6); ctx.line_to(122, hy+4); ctx.line_to(68, hy+14); ctx.close_path(); rgb(GREYD); ctx.fill()
    ctx.restore()

def flamingo(x, y, s=1.0, col=PINK, pose=0.0, walk=None, flip=False, tuck=False, bob=0.0):
    """pose 0 = cuello erguido, 1 = cabeza abajo comiendo del revés."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    legc = mix(col, hx("D9577A"), 0.5) if col != CREAM else hx("E9A7B6")
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # patas (rodilla hacia atrás)
    ph = [0, math.pi] if walk is not None else [0, 0]
    for k in range(2):
        if tuck and k == 1:
            ctx.set_line_width(9); rgb(legc); ctx.move_to(0, -250); ctx.line_to(-35, -190); ctx.line_to(10, -215); ctx.stroke(); continue
        sw = math.sin((walk or 0)+ph[k])*28 if walk is not None else (k*2-1)*8
        lift = max(0, math.sin((walk or 0)+ph[k]))*18 if walk is not None else 0
        ctx.set_line_width(9); rgb(legc)
        ctx.move_to(0, -250); ctx.line_to(sw*0.4-6, -130-lift*0.5); ctx.line_to(sw, -lift); ctx.stroke()
        ctx.arc(sw*0.4-6, -130-lift*0.5, 8, 0, 2*math.pi); ctx.fill()
        ctx.set_line_width(7); ctx.move_to(sw-6, -lift); ctx.line_to(sw+28, -lift); ctx.stroke()
    # cuerpo
    by = -300+bob
    ctx.save(); ctx.translate(-10, by); ctx.rotate(-0.12); ctx.scale(1.0, 0.56)
    ctx.arc(0, 0, 100, 0, 2*math.pi); ctx.restore(); rgb(col); ctx.fill()
    # cola de plumas
    ctx.move_to(-95, by-10); ctx.curve_to(-150, by-5, -165, by+20, -175, by+45); ctx.curve_to(-140, by+40, -110, by+30, -80, by+20); ctx.close_path()
    rgb(mix(col, PLUM, 0.15)); ctx.fill()
    # ala
    ctx.move_to(60, by-25); ctx.curve_to(10, by-55, -90, by-40, -130, by+10); ctx.curve_to(-70, by+35, 20, by+25, 60, by-25); ctx.close_path()
    rgb(mix(col, PLUM, 0.12)); ctx.fill()
    ctx.move_to(-60, by+5); ctx.curve_to(-100, by+20, -130, by+25, -150, by+30); ctx.set_line_width(5); rgb(BLACK, 0.85); ctx.stroke()
    # cuello
    p0 = (70, by-25)
    up = [(150, by-120), (20, by-200), (70, by-290)]
    dn = [(170, by-60), (190, -120), (140, -30)]
    c1, c2, hd = [(up[i][0]+(dn[i][0]-up[i][0])*pose, up[i][1]+(dn[i][1]-up[i][1])*pose) for i in range(3)]
    ctx.set_line_width(26); rgb(col); ctx.move_to(*p0); ctx.curve_to(*c1, *c2, *hd); ctx.stroke()
    # cabeza y pico doblado
    ctx.save(); ctx.translate(*hd); ctx.rotate(math.pi*pose*0.95)
    ctx.arc(0, 0, 24, 0, 2*math.pi); rgb(col); ctx.fill()
    ctx.move_to(12, -12); ctx.curve_to(45, -12, 58, 0, 62, 22); ctx.line_to(50, 34); ctx.curve_to(44, 16, 30, 12, 10, 14); ctx.close_path()
    rgb(CREAM if col != CREAM else hx("F3E3D6")); ctx.fill()
    ctx.move_to(44, 2); ctx.curve_to(56, 6, 62, 14, 62, 22); ctx.line_to(50, 34); ctx.curve_to(48, 24, 44, 14, 38, 8); ctx.close_path(); rgb(BLACK); ctx.fill()
    ctx.arc(2, -6, 5, 0, 2*math.pi); rgb(hx("F5C542")); ctx.fill(); ctx.arc(2, -6, 2.5, 0, 2*math.pi); rgb(BLACK); ctx.fill()
    ctx.restore()
    ctx.restore()
    return hd

def shrimp(x, y, s=1.0, a=1.0, ph=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(7):
        ang = -0.9+i*0.3; r = 40
        cx, cy = math.cos(ang)*r, math.sin(ang)*r*0.6
        ctx.arc(cx, cy, 13-i*1.2, 0, 2*math.pi); rgb(SHRIMP, a); ctx.fill()
    ctx.set_line_width(3); rgb(SHRIMP, a)
    for i in range(5):
        ctx.move_to(-10+i*12, 10); ctx.line_to(-14+i*12+4*math.sin(ph*8+i), 30); ctx.stroke()
    ctx.move_to(26, -30); ctx.curve_to(50, -60, 70, -60, 90, -50); ctx.stroke()
    ctx.arc(28, -26, 4, 0, 2*math.pi); rgb(BLACK, a); ctx.fill()
    ctx.restore()

def algae(x, y, t, a=1.0):
    for i in range(12):
        ang = i*2.4; r = 18+i*4
        cx, cy = x+math.cos(ang+t*0.5)*r, y+math.sin(ang+t*0.5)*r*0.8
        ctx.arc(cx, cy, 9+(i % 3)*3, 0, 2*math.pi); rgb(mix(ALGA, SHRIMP, (i % 4)/8), a); ctx.fill()

def arrow(x1, y1, x2, y2, a=1.0, col=PLUM):
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgb(col, a)
    ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ang = math.atan2(y2-y1, x2-x1)
    ctx.move_to(x2, y2); ctx.line_to(x2-24*math.cos(ang-0.5), y2-24*math.sin(ang-0.5))
    ctx.move_to(x2, y2); ctx.line_to(x2-24*math.cos(ang+0.5), y2-24*math.sin(ang+0.5)); ctx.stroke()

def countdown(t, cx, cy):
    # cuenta atrás 5→1 en el sol recortado, con la escena en marcha
    k = int(cl((t-1.2)/1.0, 0, 4.999)); v = 5-k; ph = (t-1.2) % 1.0
    sc = 1+0.25*(1-ease(ph/0.25))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    for i in range(12):
        a = i/12*2*math.pi+t*0.6
        ctx.move_to(math.cos(a)*62, math.sin(a)*62); ctx.line_to(math.cos(a+0.13)*86, math.sin(a+0.13)*86); ctx.line_to(math.cos(a-0.13)*86, math.sin(a-0.13)*86); ctx.close_path()
        rgb(hx("FFC857")); ctx.fill()
    ctx.arc(0, 0, 62, 0, 2*math.pi); rgb(hx("FFD77A")); ctx.fill()
    ctx.set_line_width(6); ctx.arc(0, 0, 62, -math.pi/2, -math.pi/2+2*math.pi*(1-ph)); rgb(PLUM, 0.7); ctx.stroke()
    text(str(v), 0, 30, 84, PLUM)
    ctx.restore()

def header(l1, l2, a=1.0, y=230, col2=PINK2, size=92):
    shadow_text(l1, 490, y+size, size, CREAM, a=a)
    if l2: shadow_text(l2, 490, y+size*2+14, size, col2, a=a)

def subtitle(lines, y, a=1.0, size=46, col=PLUM, card=True):
    font("DM Sans", size, True)
    wmax = max(ctx.text_extents(l)[4] for l in lines)+70
    h = len(lines)*size*1.32+30
    if card: paper_card(490-wmax/2, y, wmax, h, CREAM, a*0.95, r=22)
    for i, l in enumerate(lines):
        text(l, 490, y+24+size*0.95+i*size*1.32, size, col, "DM Sans", a, bold=True, maxw=800)

# ---------------- ESCENAS
NX, NY = 470, 1330     # nido

SC = 1.28
def stage_on():
    ctx.save(); ctx.translate(490, 1440); ctx.scale(SC, SC); ctx.translate(-490, -1440)

def frame(t):
    ctx.set_operator(cairo.OPERATOR_OVER)
    pan = 0.0
    if 10.2 <= t < 19.5: pan = ease(seg(t, 10.2, 11.0))*200
    background(t, pan)

    # ===== 0 – 6.5: gancho con huevo que cae, grietas y cuenta atrás
    if t < 6.5 or t >= 30.6:
        loop = t >= 30.6
        tt = t if not loop else (t-30.6)*0.45/0.9
        stage_on()
        nest(NX, NY)
        # adulto rosa que entra andando (no revela la cría)
        if not loop and t > 1.0:
            fx = 1150-ease(seg(t, 1.0, 3.4))*380
            flamingo(fx, NY+40, 0.95, PINK, 0, walk=(t*7 if t < 3.4 else None), flip=True)
        fall = ease(seg(tt, 0.0, 0.42)) if not loop else seg(tt, 0, 0.45)
        ey = 830+(NY-230-830)*fall
        sq = 1.0
        if tt > 0.42 and not loop:
            k = tt-0.42; sq = 1-0.12*math.exp(-k*8)*math.cos(k*30)
        wob = 0.0
        if t > 1.5 and not loop:
            wob = math.sin(t*(9+4*seg(t, 1.5, 6)))*0.06*(0.5+seg(t, 1.5, 6))
        ctx.save(); ctx.translate(NX, ey+110); ctx.scale(1/sq**0.5, sq); ctx.translate(-NX, -(ey+110))
        cr = 0 if loop else (0.33*(t > 1.6)+0.33*(t > 3.1)+0.34*(t > 4.6))*1.0
        if not loop and t > 1.6: cr = min(1.0, 0.33*ease(seg(t, 1.6, 1.8))+0.33*ease(seg(t, 3.1, 3.3))+0.34*ease(seg(t, 4.6, 4.8)))
        egg(NX, ey, wob, cr)
        ctx.restore()
        if tt < 0.5 and not loop:
            for i in range(6):  # salpicón de barro
                if tt > 0.42:
                    k = (tt-0.42)/0.08
                    ctx.arc(NX-120+i*48, NY-130-20*k*(1+i % 2), 8, 0, 2*math.pi); rgb(MUD2, 1-k*0.5); ctx.fill()
        if tt > 0.42 and not loop and t < 1.4:
            k = seg(t, 0.42, 1.0)
            for i in range(8):
                a = math.pi+i/7*math.pi
                ctx.arc(NX+math.cos(a)*(110+160*k), NY-120+math.sin(a)*(30+60*k), 9*(1-k), 0, 2*math.pi); rgb(MUD2, 1-k); ctx.fill()
        ctx.restore()
        # pregunta y opciones desde el fotograma 0
        a = 1.0
        header("¿EL FLAMENCO NACE…", None, a, y=180, size=96)
        pill("ROSA", 330, 330, 88, CREAM, PINK2, a)
        text("o", 490, 425, 64, PLUM, a=a)
        pill("GRIS", 650, 330, 88, CREAM, GREYD, a)
        if not loop and t > 1.2: countdown(t, 180, 600)
        if not loop and t > 3.8:
            aa = ease(seg(t, 3.8, 4.2))
            pill("¿TÚ QUÉ DICES?", 470, 560, 50, PLUM, hx("FFD77A"), aa)
        if loop:
            pass
    # ===== 6.5 – 10.2: respuesta: ¡GRIS!
    elif t < 10.2:
        k = t-6.5
        stage_on()
        nest(NX, NY)
        flamingo(770, NY+40, 0.95, PINK, 0, flip=True, bob=math.sin(t*2)*3)
        top = (-60*ease(k/0.6)-40, -260*ease(k/0.6)+120*max(0, k-0.6)**2*4, -1.2*ease(k/0.7))
        if top[1] < 400:
            egg(NX, NY-230, 0, 0, top_off=top)
        s = 0.2+0.8*back(seg(k, 0.05, 0.6))
        chick(NX, NY-135, 0.95*s, GREY, t, bob=math.sin(t*6)*4)
        egg(NX, NY-230, 0, 0, top_off=(0, 2000, 0))   # mitad inferior delante
        ctx.restore()
        header("¿EL FLAMENCO NACE…", None, 1, y=180, size=96)
        if k < 1.9:
            pill("ROSA", 330, 330, 88, CREAM, PINK2, 0.35)
            text("o", 490, 425, 64, PLUM, a=0.5)
            sc = 1+0.35*(1-ease(seg(k, 0.0, 0.35)))
            pill("GRIS", 650, 330, 88, CREAM, GREYD, 1, scale=sc)
        a2 = ease(seg(k, 0.3, 0.7))
        shadow_text("¡GRIS!", 490, 620, 150, CREAM, a=a2)
        subtitle(["Nace con plumón gris", "y el pico recto"], 680, ease(seg(k, 0.8, 1.2)))
        if k > 1.9:
            pill("Y EL ROSA, ¿DE DÓNDE SALE?", 490, 335, 56, CREAM, PINK2, ease(seg(k, 1.9, 2.3)), scale=1+0.2*(1-ease(seg(k, 1.9, 2.2))))
    # ===== 10.2 – 16.2: cadena algas → artemia → flamenco
    elif t < 16.2:
        k = t-10.2
        header("DE LO QUE COME", None, 1, y=185, size=90)
        a1 = ease(seg(k, 0.2, 0.6)); a2 = ease(seg(k, 1.0, 1.4)); a3 = ease(seg(k, 1.8, 2.2))
        # tarjetas de la cadena
        ys = 470
        paper_card(80, ys, 220, 240, CREAM, a1); algae(190, ys+105, t, a1); text("ALGAS", 190, ys+222, 40, PLUM, a=a1)
        arrow(310, ys+120, 368, ys+120, a2)
        paper_card(380, ys, 220, 240, CREAM, a2); shrimp(475, ys+110, 1.2, a2, t); text("ARTEMIAS", 490, ys+222, 40, PLUM, a=a2)
        arrow(610, ys+120, 668, ys+120, a3)
        paper_card(680, ys, 220, 240, PINKL, a3)
        if a3 > 0.01:
            flamingo(790, ys+200, 0.42, PINK, 0)
        text("FLAMENCO", 790, ys+222, 38, PLUM, a=a3)
        # flamenco comiendo del revés en la laguna, se tiñe con los puntos de pigmento
        tint = ease(seg(k, 2.5, 5.8))
        col = mix(GREY, PINK, tint)
        hd = flamingo(380, 1470, 1.05, col, pose=ease(seg(k, 0.3, 1.2)), bob=math.sin(t*3)*3)
        # partículas naranjas que suben por el cuello
        if k > 2.3:
            for i in range(16):
                u = ((t*0.8+i/16) % 1.0)
                px = 380+(140+(90-140)*u)*1.05; py = 1470+(-30+(-320+30)*u)*1.05
                ctx.arc(px+math.sin(u*9+i)*12, py, 9, 0, 2*math.pi); rgb(SHRIMP, 0.9*(1-u)); ctx.fill()
        # artemias nadando cerca del pico
        for i in range(4):
            sx = 560+i*70+math.sin(t*2+i)*20; sy = 1430+i % 2*30
            if k < 4.5 or i > 1: shrimp(sx, sy, 0.45, 0.9)
        if k > 2.6:
            subtitle(["Pigmentos CAROTENOIDES,", "como los de la zanahoria"], 760, ease(seg(k, 2.6, 3.0)), size=44)
        if k > 4.2:
            pill("EL HÍGADO LOS VUELVE TINTE", 490, 930, 46, CREAM, PINK2, ease(seg(k, 4.2, 4.6)))
    # ===== 16.2 – 19.5: fila de edades
    elif t < 19.5:
        k = t-16.2
        header("Y TARDA EN TEÑIRSE", None, 1, y=185, size=86)
        a0 = ease(seg(k, 0.1, 0.4)); a1 = ease(seg(k, 0.7, 1.0)); a2 = ease(seg(k, 1.3, 1.6))
        # línea del tiempo
        ctx.set_line_width(10); rgb(PLUM, 0.8); ctx.move_to(130, 1490); ctx.line_to(130+700*ease(seg(k, 0, 1.6)), 1490); ctx.stroke()
        if a0 > 0:
            ctx.save(); ctx.translate(0, (1-a0)*80); chick(210, 1460, 0.75, GREY, t); ctx.restore()
            text("AL NACER", 210, 1560, 40, PLUM, a=a0)
        if a1 > 0:
            ctx.save(); ctx.translate(0, (1-a1)*80); flamingo(470, 1470, 0.62, mix(GREY, PINKL, 0.35), 0); ctx.restore()
            text("1 AÑO", 470, 1560, 40, PLUM, a=a1)
        if a2 > 0:
            ctx.save(); ctx.translate(0, (1-a2)*80); flamingo(730, 1470, 0.85, PINK, 0); ctx.restore()
            text("2-3 AÑOS", 730, 1560, 40, PLUM, a=a2)
        if k > 1.8:
            shadow_text("¡2 O 3 AÑOS!", 490, 520, 110, PINK2, a=ease(seg(k, 1.8, 2.2)))
            subtitle(["para lucir el rosa de adulto"], 560, ease(seg(k, 2.0, 2.4)), size=44)
    # ===== 19.5 – 25.6: giro: leche de buche roja que destiñe a los padres
    elif t < 25.6:
        k = t-19.5
        header("¿Y SABES QUÉ LE", "DAN DE COMER?", 1, y=170, size=80, col2=RED)
        fade = ease(seg(k, 1.5, 5.2))
        pc = mix(PINK, CREAM, fade)
        stage_on()
        nest(NX, NY)
        chick(NX+20, NY-120, 0.8, mix(GREY, PINKL, fade*0.6), t)
        hd = flamingo(NX-260, NY+40, 0.95, pc, pose=0.42, bob=math.sin(t*2)*3)
        flamingo(NX+350, NY+40, 0.82, pc, 0.25, flip=True, tuck=True)
        # gotas rojas del pico del padre a la cría
        bx, by = NX-260+hd[0]*0.95+40, NY+40+hd[1]*0.95+40
        if k > 0.8:
            for i in range(5):
                u = ((t*1.2+i/5) % 1.0)
                gx = bx+(NX+60-bx)*u; gy = by+(NY-260-by)*u+math.sin(u*math.pi)*-40
                ctx.save(); ctx.translate(gx, gy)
                ctx.move_to(0, -14); ctx.curve_to(10, 0, 10, 12, 0, 12); ctx.curve_to(-10, 12, -10, 0, 0, -14); rgb(RED); ctx.fill(); ctx.restore()
        ctx.restore()
        if k > 0.6:
            pill("LECHE DE BUCHE", 490, 420, 66, CREAM, RED, ease(seg(k, 0.6, 1.0)), scale=1+0.2*(1-ease(seg(k, 0.6, 0.9))))
        if k > 1.2:
            subtitle(["¡ROJA! La hacen papá y mamá", "con su propio pigmento"], 540, ease(seg(k, 1.2, 1.6)), size=42)
        if k > 3.4:
            a = ease(seg(k, 3.4, 3.8))
            shadow_text("LOS PADRES", 490, 770, 84, PLUM, CREAM, a)
            shadow_text("SE QUEDAN BLANCOS", 490, 860, 84, PLUM, CREAM, a)
    # ===== 25.6 – 28.2: en el zoo, pienso con pigmento
    elif t < 28.2:
        k = t-25.6
        header("POR ESO EN EL ZOO…", None, 1, y=190, size=84)
        flamingo(300, 1470, 1.15, PINK, pose=0.9*ease(seg(k, 0.6, 1.2)), bob=math.sin(t*3)*2)
        # comedero con pienso
        ctx.move_to(520, 1400); ctx.line_to(860, 1400); ctx.line_to(820, 1480); ctx.line_to(560, 1480); ctx.close_path(); rgb(hx("6C7A89")); ctx.fill()
        for i in range(22):
            fall = ease(seg(k, 0.1+i*0.03, 0.5+i*0.03))
            px = 560+(i*37) % 260; py = 1000+(395-(i % 3)*12)*fall
            ctx.arc(px, py, 11, 0, 2*math.pi); rgb(mix(SHRIMP, RED, (i % 3)/3)); ctx.fill()
        subtitle(["su pienso lleva pigmento", "para que sigan rosas"], 470, ease(seg(k, 0.3, 0.7)), size=46)
    # ===== 28.2 – 30.6: llamada final
    else:
        k = t-28.2
        stage_on()
        nest(NX, NY)
        chick(NX, NY-120, 0.95, GREY, t, bob=math.sin(t*6)*4)
        flamingo(770, NY+40, 0.95, PINK, 0, flip=True)
        ctx.restore()
        shadow_text("¿QUÉ HABÍAS DICHO?", 490, 300, 92, CREAM)
        pill("ROSA", 330, 360, 88, CREAM, PINK2, 1, scale=1+0.06*math.sin(t*6))
        text("o", 490, 455, 64, PLUM)
        pill("GRIS", 650, 360, 88, CREAM, GREYD, 1, scale=1+0.06*math.sin(t*6+math.pi))
        subtitle(["Escríbelo en comentarios:", "solo una palabra"], 560, ease(seg(k, 0.2, 0.6)), size=46)
    grain()
    # marca
    text("EN 30 SEGUNDOS", 490, 1660, 32, PLUM, "DM Sans", 0.75, bold=True)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
only = [float(x) for x in sys.argv[2:]]
if only:
    for tt in only:
        frame(tt); surf.flush(); surf.write_to_png(f"{OUT}_{tt:05.1f}.png")
    ff.stdin.close(); ff.kill(); sys.exit()
for i in range(int(DUR*FPS)):
    frame(i/FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
