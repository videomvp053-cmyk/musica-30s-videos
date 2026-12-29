# «Los ojos del búho: ¿BOLAS o TUBOS?» — En 30 Segundos
# Cuaderno de naturalista: papel cuadriculado crema, tinta azul marino, mostaza y tomate.
# Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 0 1.5 3 ...
import sys, os, math, subprocess, wave
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 32.5
PAPER = (0.96, 0.93, 0.85); GRID = (0.80, 0.84, 0.86); INK = (0.11, 0.16, 0.30)
MUST = (0.91, 0.66, 0.13); TOMA = (0.88, 0.30, 0.22); OWL = (0.55, 0.42, 0.30)
OWL_D = (0.36, 0.26, 0.18); BELLY = (0.90, 0.82, 0.66); DISC = (0.93, 0.87, 0.74)
BONE = (0.97, 0.95, 0.90); XR = (0.12, 0.20, 0.36); XR_L = (0.62, 0.80, 0.95)
BLOOD = (0.80, 0.16, 0.20); LEAF = (0.36, 0.55, 0.32)
SR = 44100

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def win(tm, a, b, f=0.35):  # visibilidad con fundido
    return clamp((tm - a) / f) * clamp((b - tm) / f)

# ------------------------------------------------------------ música
BPM = 112; BEAT = 60 / BPM
def note(m): return 440 * 2 ** ((m - 69) / 12)

def build_audio():
    n = int(DUR * SR); t = np.arange(n) / SR; out = np.zeros(n)
    def add(t0, sig):
        s = int(t0 * SR); e = min(n, s + len(sig))
        if s < n: out[s:e] += sig[:e - s]
    def pizz(f, amp, dur=0.9):
        tt = np.arange(int(dur * SR)) / SR
        env = np.exp(-tt * 6) * np.minimum(1, tt * 400)
        return amp * env * (np.sin(2*np.pi*f*tt) + 0.45*np.sin(4*np.pi*f*tt) + 0.2*np.sin(6*np.pi*f*tt))
    def flute(f, amp, dur):
        tt = np.arange(int(dur * SR)) / SR
        env = np.minimum(1, tt / 0.08) * np.minimum(1, (dur - tt) / 0.15)
        vib = 1 + 0.006 * np.sin(2*np.pi*5.2*tt) * np.minimum(1, tt / 0.4)
        ph = 2*np.pi*f*np.cumsum(vib)/SR
        breath = np.random.default_rng(3).normal(0, 1, len(tt)) * 0.02
        return amp * env * (np.sin(ph) + 0.12*np.sin(2*ph) + breath)
    def block(amp, f=1250):
        tt = np.arange(int(0.08 * SR)) / SR
        return amp * np.exp(-tt * 70) * np.sin(2*np.pi*f*tt)
    def hoot(t0, amp=0.35):
        for k, (st, d, f) in enumerate([(0, 0.22, 390), (0.32, 0.5, 360)]):
            tt = np.arange(int(d * SR)) / SR
            env = np.sin(np.pi * tt / d) ** 1.5
            fm = f * (1 + 0.04 * np.sin(np.pi * tt / d))
            ph = 2*np.pi*np.cumsum(fm)/SR
            add(t0 + st, amp * env * (np.sin(ph) + 0.08*np.sin(2*ph)))
    # bajo pizzicato en re dórico: Dm - C - G - Am
    prog = [(38, [62, 65, 69]), (36, [60, 64, 67]), (43, [62, 67, 71]), (45, [60, 64, 69])]
    nb = int(DUR / BEAT)
    for b in range(nb):
        root, ch = prog[(b // 4) % 4]
        tb = b * BEAT
        add(tb, pizz(note(root), 0.30))
        if b % 2 == 1: add(tb, pizz(note(root + 12), 0.14))
        add(tb + BEAT/2, pizz(note(ch[(b) % 3]), 0.10, 0.5))
        if b % 4 == 3: add(tb + BEAT*0.75, block(0.10))
        add(tb, block(0.05, 2100))
    # melodía de flauta (frases que cambian por escena)
    mel = [(0, 74, 1), (1, 77, 1), (2, 76, 0.5), (2.5, 74, 0.5), (3, 72, 1),
           (4, 74, 1.5), (5.5, 69, 0.5), (6, 72, 2),
           (8, 81, 1), (9, 79, 0.5), (9.5, 77, 0.5), (10, 76, 1), (11, 74, 1),
           (12, 77, 1), (13, 76, 1), (14, 74, 2)]
    for loop in range(int(DUR / (16 * BEAT)) + 1):
        for st, m, d in mel:
            t0 = 1.6 + (loop * 16 + st) * BEAT
            if t0 + d * BEAT < DUR - 0.5 and not (5.6 < t0 < 6.3):
                add(t0, flute(note(m), 0.11, d * BEAT * 0.95))
    hoot(0.45); hoot(28.4, 0.28)
    # «tac» al revelar, clics del dial (cada 30º) y caída de vértebras
    add(6.0, pizz(note(50), 0.5, 1.4)); add(6.0, block(0.3, 900))
    for k in range(10):
        a = 30 * k
        add(rot_time(a), block(0.16, 1500 + 60 * k))
    for i in range(14): add(20.3 + i * 0.12, block(0.12, 700 + 25 * i))
    for i in range(7): add(20.3 + i * 0.24, block(0.12, 520))
    fade = np.minimum(1, (DUR - t) / 1.2) * np.minimum(1, t / 0.03)
    out *= fade; out = out / np.max(np.abs(out)) * 0.85
    path = "/tmp/_buho.wav"
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
    return path

# ángulo de la cabeza en la vista cenital (escena 3)
R0, R1 = 13.4, 17.2
def rot_angle(tm): return 270 * smooth((tm - R0) / (R1 - R0))
def rot_time(a):  # inversa aproximada para los clics
    lo, hi = R0, R1
    for _ in range(30):
        mid = (lo + hi) / 2
        if rot_angle(mid) < a: lo = mid
        else: hi = mid
    return lo

# ------------------------------------------------------------ utilidades de dibujo
def col(ctx, c, a=1.0): ctx.set_source_rgba(*c, a)
def font(ctx, f, size, bold=False):
    ctx.select_font_face(f, 0, 1 if bold else 0); ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def text(ctx, s, x, y, size, f="Anton", c=INK, a=1.0, align="c", bold=False, maxw=820):
    font(ctx, f, size, bold)
    while tw(ctx, s) > maxw and size > 20:
        size -= 2; font(ctx, f, size, bold)
    w_ = tw(ctx, s); xb = ctx.text_extents(s)[0]
    x0 = {"c": x - w_ / 2, "l": x, "r": x - w_}[align] - xb
    ctx.move_to(x0, y); col(ctx, c, a); ctx.show_text(s); ctx.new_path()
    return w_
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); ctx.close_path()
def tape(ctx, x, y, w, ang):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.rectangle(-w/2, -16, w, 32); col(ctx, MUST, 0.55); ctx.fill(); ctx.restore()

def paper(ctx, tm):
    col(ctx, PAPER); ctx.paint()
    ctx.set_line_width(1.5)
    off = (tm * 6) % 54
    for x in range(0, W + 54, 54):
        ctx.move_to(x, 0); ctx.line_to(x, H)
    for y in range(-54, H + 54, 54):
        ctx.move_to(0, y + off); ctx.line_to(W, y + off)
    col(ctx, GRID, 0.55); ctx.stroke()
    ctx.move_to(120, 0); ctx.line_to(120, H); col(ctx, TOMA, 0.25); ctx.set_line_width(3); ctx.stroke()
    text(ctx, "EN 30 SEGUNDOS · cuaderno de campo", W/2, 1585, 30, "DM Sans", INK, 0.45, bold=True)

# ------------------------------------------------------------ el búho (vista frontal)
def owl_front(ctx, cx, cy, s, turn=0.0, blink=0.0, look=(0, 0), xray=0.0):
    """turn en [-1,1]: giro de la cabeza (los ojos se desplazan juntos con la cara)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # cuerpo
    ctx.save(); ctx.scale(1, 1.25); ctx.arc(0, 120, 175, 0, 2*math.pi); ctx.restore()
    col(ctx, OWL); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    ctx.save(); ctx.scale(1, 1.3); ctx.arc(0, 135, 115, 0, 2*math.pi); ctx.restore(); col(ctx, BELLY); ctx.fill()
    ctx.set_line_width(4); col(ctx, OWL_D, 0.7)
    for r in range(5):
        for k in range(-2, 3):
            x = k * 42 + (r % 2) * 21; y = 90 + r * 48
            if abs(x) < 95 - r * 3:
                ctx.move_to(x - 12, y); ctx.line_to(x, y + 10); ctx.line_to(x + 12, y); ctx.stroke()
    # alas
    for sg in (-1, 1):
        ctx.save(); ctx.translate(sg * 150, 150); ctx.rotate(sg * 0.12); ctx.scale(0.42, 1)
        ctx.arc(0, 0, 150, 0, 2*math.pi); ctx.restore()
        col(ctx, OWL_D); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    # patas
    for sg in (-1, 1):
        for k in (-1, 0, 1):
            ctx.move_to(sg * 55 + k * 16, 330); ctx.line_to(sg * 55 + k * 22, 372)
    col(ctx, MUST); ctx.set_line_width(12); ctx.set_line_cap(1); ctx.stroke()
    # cabeza
    hx = turn * 18
    ctx.save(); ctx.translate(hx, -150)
    ctx.save(); ctx.scale(1.08, 0.92); ctx.arc(0, 0, 175, 0, 2*math.pi); ctx.restore()
    col(ctx, OWL); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    # penachos
    for sg in (-1, 1):
        bx = sg * 120 + turn * 30
        ctx.move_to(bx - sg * 45, -125); ctx.line_to(bx + sg * 30, -215); ctx.line_to(bx + sg * 25, -110); ctx.close_path()
        col(ctx, OWL_D); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    fx = turn * 70; sq = 1 - 0.28 * abs(turn)
    if xray < 1:
        ctx.push_group()
        for sg in (-1, 1):  # disco facial
            ex = fx + sg * 72 * sq
            ctx.arc(ex, 5, 88 * (sq if sg * turn < 0 else 1), 0, 2*math.pi); col(ctx, DISC); ctx.fill()
        for sg in (-1, 1):
            ex = fx + sg * 72 * sq; rx = 58 * (sq if sg * turn < 0 else 1)
            ctx.save(); ctx.translate(ex, 5); ctx.scale(rx / 58, 1)
            ctx.arc(0, 0, 58, 0, 2*math.pi); col(ctx, MUST); ctx.fill_preserve()
            col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
            ctx.arc(look[0] * 8, look[1] * 8, 32, 0, 2*math.pi); col(ctx, INK); ctx.fill()
            ctx.arc(look[0] * 8 - 11, look[1] * 8 - 12, 9, 0, 2*math.pi); col(ctx, BONE); ctx.fill()
            if blink > 0:
                ctx.rectangle(-62, -62, 124, 124 * blink); col(ctx, OWL); ctx.fill()
                ctx.move_to(-60, -62 + 124 * blink); ctx.line_to(60, -62 + 124 * blink)
                col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            ctx.restore()
        ctx.move_to(fx - 20, 45); ctx.line_to(fx + 20, 45); ctx.line_to(fx, 95); ctx.close_path()
        col(ctx, MUST); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - xray)
    ctx.restore(); ctx.restore()

def branch(ctx, y, a=1.0):
    ctx.move_to(60, y + 12); ctx.curve_to(300, y - 10, 700, y + 30, 1020, y - 5)
    col(ctx, OWL_D, a); ctx.set_line_width(34); ctx.set_line_cap(1); ctx.stroke()
    for (lx, ly, an) in [(180, y - 10, -0.6), (830, y + 5, 0.5), (920, y, -0.3)]:
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(an); ctx.scale(1, 0.45)
        ctx.arc(0, -40, 40, 0, 2*math.pi); ctx.restore(); col(ctx, LEAF, a); ctx.fill()

# ------------------------------------------------------------ cráneo en rayos X (escena 2)
def skull_xray(ctx, cx, cy, s, k, jig=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # placa radiográfica
    rrect(ctx, -330, -260, 660, 500, 34); col(ctx, XR, k); ctx.fill()
    ctx.set_line_width(4)
    ctx.save(); ctx.scale(1.15, 0.9); ctx.arc(0, -10, 230, 0, 2*math.pi); ctx.restore()
    col(ctx, XR_L, 0.55 * k); ctx.stroke()
    for sg in (-1, 1):
        ex = sg * 118 + jig * sg * 0  # el tubo no se mueve: solo tiembla todo el ojo
        ctx.save(); ctx.translate(ex + jig, -10)
        # tubo: córnea abombada delante, cuerpo estrecho, fondo ancho
        ctx.move_to(-62, -150); ctx.curve_to(-30, -185, 30, -185, 62, -150)   # córnea (arriba = delante)
        ctx.line_to(48, -70); ctx.curve_to(110, -20, 115, 60, 95, 110)
        ctx.curve_to(60, 160, -60, 160, -95, 110); ctx.curve_to(-115, 60, -110, -20, -48, -70)
        ctx.close_path(); col(ctx, XR_L, 0.22 * k); ctx.fill_preserve()
        col(ctx, XR_L, 0.95 * k); ctx.set_line_width(5); ctx.stroke()
        # anillo de huesecillos escleróticos (placas)
        for i in range(7):
            y0 = -140 + i * 12
            for side in (-1, 1):
                x0 = side * (60 - i * 1.8)
                rrect(ctx, x0 - 11, y0, 22, 12, 3); col(ctx, BONE, 0.95 * k); ctx.fill()
        # cristalino
        ctx.arc(0, -105, 30, 0, 2*math.pi); col(ctx, XR_L, 0.6 * k); ctx.fill()
        ctx.restore()
    ctx.restore()

# ------------------------------------------------------------ vista cenital (escena 3)
def owl_top(ctx, cx, cy, ang, k):
    ctx.save(); ctx.translate(cx, cy)
    # dial
    ctx.set_line_width(4)
    for d in range(0, 360, 10):
        r1 = 300 if d % 90 else 280
        a = math.radians(d - 90)
        ctx.move_to(r1 * math.cos(a), r1 * math.sin(a)); ctx.line_to(318 * math.cos(a), 318 * math.sin(a))
    col(ctx, INK, 0.5 * k); ctx.stroke()
    for d in (90, 180, 270):
        a = math.radians(d - 90)
        text(ctx, f"{d}°", 360 * math.cos(a), 360 * math.sin(a) + 16, 44, "Anton", INK, 0.7 * k)
    # arco recorrido
    if ang > 0.5:
        ctx.arc(0, 0, 250, math.radians(-90), math.radians(ang - 90))
        col(ctx, TOMA, k); ctx.set_line_width(26); ctx.set_line_cap(1); ctx.stroke()
    # cuerpo visto desde arriba
    ctx.save(); ctx.scale(1, 1.25); ctx.arc(0, 40, 150, 0, 2*math.pi); ctx.restore()
    col(ctx, OWL, k); ctx.fill_preserve(); col(ctx, INK, k); ctx.set_line_width(6); ctx.stroke()
    ctx.save(); ctx.translate(0, 120); ctx.move_to(-60, 0); ctx.line_to(0, 140); ctx.line_to(60, 0); ctx.close_path()
    col(ctx, OWL_D, k); ctx.fill(); ctx.restore()
    # cabeza que gira
    ctx.save(); ctx.rotate(math.radians(ang))
    ctx.arc(0, -10, 110, 0, 2*math.pi); col(ctx, OWL_D, k); ctx.fill_preserve(); col(ctx, INK, k); ctx.stroke()
    ctx.move_to(-18, -112); ctx.line_to(18, -112); ctx.line_to(0, -150); ctx.close_path(); col(ctx, MUST, k); ctx.fill()
    # cono de visión
    ctx.move_to(-30, -150); ctx.line_to(-110, -250); ctx.line_to(110, -250); ctx.line_to(30, -150); ctx.close_path()
    col(ctx, MUST, 0.35 * k); ctx.fill()
    for sg in (-1, 1):
        ctx.arc(sg * 45, -80, 22, 0, 2*math.pi); col(ctx, MUST, k); ctx.fill()
    ctx.restore(); ctx.restore()

# ------------------------------------------------------------ cuello (escena 4)
def vert_stack(ctx, x, ybot, n, total_h, tm, t0, dt, c, label, sub):
    h = total_h / n
    shown = 0
    for i in range(n):
        ti = t0 + i * dt
        kk = ease((tm - ti) / 0.25)
        if kk <= 0: continue
        shown += 1
        y = ybot - (i + 1) * h - (1 - kk) * 200
        rrect(ctx, x - 70, y + 4, 140, h - 8, 10); col(ctx, c, kk); ctx.fill_preserve()
        col(ctx, INK, kk); ctx.set_line_width(4); ctx.stroke()
    text(ctx, label, x, ybot + 70, 52, "Anton", INK)
    text(ctx, f"{shown} {sub}", x, ybot + 115, 34, "DM Sans", INK, 0.8, bold=True)

def artery_hole(ctx, cx, cy, tm, k):
    ctx.save(); ctx.translate(cx, cy)
    ctx.arc(0, 0, 175, 0, 2*math.pi); col(ctx, BONE, k); ctx.fill_preserve()
    col(ctx, INK, k); ctx.set_line_width(6); ctx.stroke()
    ctx.arc(0, 0, 130, 0, 2*math.pi); col(ctx, PAPER, k); ctx.fill_preserve()
    col(ctx, INK, 0.6 * k); ctx.set_line_width(3); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
    # la arteria (13 px de radio ~ 1/10 del hueco) se mueve libre al girar
    a = tm * 3.2; ax = 70 * math.sin(a); ay = 40 * math.sin(a * 1.7)
    ctx.arc(ax, ay, 14, 0, 2*math.pi); col(ctx, BLOOD, k); ctx.fill()
    ctx.restore()

def reservoir(ctx, cx, cy, tm, k):
    # perfil de cabeza y cuello con dos depósitos bajo la mandíbula que se hinchan
    ctx.save(); ctx.translate(cx, cy)
    ctx.arc(0, -60, 150, 0, 2*math.pi); col(ctx, OWL, k); ctx.fill_preserve(); col(ctx, INK, k); ctx.set_line_width(6); ctx.stroke()
    ctx.rectangle(-60, 60, 120, 260); col(ctx, OWL_D, k); ctx.fill()
    ctx.move_to(-10, -40); ctx.line_to(-10, 320); ctx.move_to(10, -40); ctx.line_to(10, 320)
    col(ctx, BLOOD, k); ctx.set_line_width(8); ctx.stroke()
    sw = 1 + 0.35 * (0.5 + 0.5 * math.sin(tm * 4))
    for sg in (-1, 1):
        ctx.save(); ctx.translate(sg * 34, 85); ctx.scale(sw, sw)
        ctx.arc(0, 0, 26, 0, 2*math.pi); ctx.restore(); col(ctx, BLOOD, k); ctx.fill_preserve()
        col(ctx, INK, k); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------ fotograma
def chips(ctx, tm, reveal):
    y = 470
    for i, (lab, cc) in enumerate([("BOLAS", MUST), ("TUBOS", TOMA)]):
        x = 300 + i * 480
        win_ = reveal > 0 and i == 1; lose = reveal > 0 and i == 0
        pop = 1 + 0.12 * math.sin(clamp(reveal) * math.pi) if win_ else 1
        ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop)
        rrect(ctx, -190, -60, 380, 120, 60)
        col(ctx, cc, 0.35 if lose else 1); ctx.fill_preserve(); col(ctx, INK, 0.4 if lose else 1); ctx.set_line_width(5); ctx.stroke()
        # icono
        if i == 0:
            ctx.arc(-120, 0, 30, 0, 2*math.pi); col(ctx, BONE); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
        else:
            ctx.save(); ctx.translate(-120, 0); ctx.rectangle(-18, -32, 36, 64); col(ctx, BONE); ctx.fill_preserve()
            col(ctx, INK); ctx.set_line_width(4); ctx.stroke(); ctx.restore()
        text(ctx, lab, 30, 24, 66, "Anton", INK, 0.5 if lose else 1)
        if lose and reveal > 0.3:
            ctx.move_to(-150, 0); ctx.line_to(-150 + 300 * ease((reveal - 0.3) / 0.4), 0)
            col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        ctx.restore()

def frame(ctx, tm):
    paper(ctx, tm)
    # ---------------- ESCENA 1 (0-6): pregunta, búho que cae y vigila
    if tm < 6.6:
        k = 1 - clamp((tm - 6.0) / 0.6)
        drop = back(tm / 0.5)
        oy = lerp(780, 1040, drop); osz = lerp(0.55, 1.0, ease(tm / 0.5))
        bob = 10 * math.sin(tm * 9) * math.exp(-tm * 2) if tm > 0.5 else 0
        turn = 0.0
        if tm > 0.7: turn = math.sin((tm - 0.7) * 1.9) * 1.0
        blink = max(0.0, 1 - abs(tm - 2.3) / 0.12) + max(0.0, 1 - abs(tm - 4.6) / 0.12)
        branch(ctx, 1450, k)
        ctx.push_group()
        owl_front(ctx, 540, oy + bob, osz, turn, clamp(blink), (turn * 0.5, 0))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
        # hojas que caen al aterrizar
        for i in range(6):
            t0 = 0.45 + i * 0.07
            if tm > t0:
                d = tm - t0
                x = 200 + i * 130 + 40 * math.sin(d * 3 + i)
                y = 1430 + d * 120
                if y < 1520:
                    ctx.save(); ctx.translate(x, y); ctx.rotate(d * 2 + i); ctx.scale(1, 0.45)
                    ctx.arc(0, 0, 22, 0, 2*math.pi); ctx.restore(); col(ctx, LEAF, k * clamp(1 - d / 3)); ctx.fill()
        # título
        kt = 1 - clamp((tm - 5.85) / 0.25)
        ctx.push_group()
        text(ctx, "LOS OJOS DEL BÚHO, ¿SON…", W/2, 270, 72, "Anton", INK)
        chips(ctx, tm, 0)
        if tm > 2.6:
            a = clamp((tm - 2.6) / 0.3) * k
            text(ctx, "¿Tú qué dices?", W/2, 610, 46, "DM Sans", TOMA, a, bold=True)
            # cuenta atrás con la escena en marcha
            rem = 6.0 - tm
            if rem > 0:
                n = int(math.ceil(rem / 1.15))
                ctx.new_path(); ctx.arc(900, 610 - 16, 40, -math.pi/2, -math.pi/2 + 2*math.pi*(rem / 3.4))
                col(ctx, TOMA, a); ctx.set_line_width(9); ctx.stroke()
                text(ctx, str(min(3, n)), 900, 610 + 2, 46, "Anton", INK, a)
        tape(ctx, 170, 180, 160, -0.3); tape(ctx, 910, 180, 160, 0.25)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kt)
    # ---------------- ESCENA 2 (6-13): TUBOS, anillo de hueso, no se mueven
    if 5.8 < tm < 13.6:
        k = clamp((tm - 5.95) / 0.3) * (1 - clamp((tm - 13.1) / 0.5))
        rv = clamp((tm - 6.0) / 0.6)
        text(ctx, "TUBOS", W/2, 300, 150, "Anton", TOMA, k)
        text(ctx, "y están clavados en el cráneo", W/2, 380, 50, "DM Sans", INK, k, bold=True)
        # escáner que barre el búho y deja ver los tubos
        sc = ease((tm - 6.0) / 0.8)
        jig = 0
        if tm > 9.8: jig = 7 * math.sin(tm * 38) * clamp((tm - 9.8) / 0.2) * clamp((12.0 - tm) / 0.3)
        skull_xray(ctx, 540, 760, 1.0, k * sc, jig)
        if tm < 7.2:
            yy = lerp(500, 1020, sc)
            ctx.rectangle(200, yy - 6, 680, 12); col(ctx, XR_L, 0.9 * k * (1 - clamp((tm - 6.8) / 0.4))); ctx.fill()
        if tm > 7.2:
            a = clamp((tm - 7.2) / 0.4) * k
            # flecha al anillo
            ctx.move_to(840, 1080); ctx.curve_to(860, 960, 780, 820, 720, 690)
            col(ctx, MUST, a); ctx.set_line_width(7); ctx.stroke()
            ctx.move_to(706, 672); ctx.line_to(740, 690); ctx.line_to(714, 712); col(ctx, MUST, a); ctx.fill()
            text(ctx, "Un anillo de huesecillos", 520, 1110, 46, "DM Sans", INK, a, bold=True)
            text(ctx, "(el anillo esclerótico) los sujeta", 520, 1165, 40, "DM Sans", INK, a * 0.85)
        if tm > 9.6:
            a = clamp((tm - 9.6) / 0.4) * k
            # tu ojo gira / el suyo no
            y = 1340
            rrect(ctx, 95, y - 95, 390, 210, 26); col(ctx, BONE, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, 510, y - 95, 390, 210, 26); col(ctx, BONE, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.stroke()
            # ojo humano: bola cuya pupila se mueve
            ctx.arc(230, y, 55, 0, 2*math.pi); col(ctx, (1, 1, 1), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.stroke()
            px = 28 * math.sin(tm * 3.5)
            ctx.arc(230 + px, y, 22, 0, 2*math.pi); col(ctx, (0.3, 0.5, 0.75), a); ctx.fill()
            ctx.arc(230 + px, y, 10, 0, 2*math.pi); col(ctx, INK, a); ctx.fill()
            text(ctx, "TU OJO", 380, y - 10, 40, "Anton", INK, a)
            text(ctx, "gira", 380, y + 40, 38, "DM Sans", (0.2, 0.55, 0.3), a, bold=True)
            # ojo de búho: tubo fijo
            ctx.save(); ctx.translate(600 + jig * 0.6, y)
            ctx.move_to(-40, -60); ctx.line_to(40, -60); ctx.line_to(55, 60); ctx.line_to(-55, 60); ctx.close_path()
            col(ctx, MUST, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.stroke()
            ctx.arc(0, -60, 24, math.pi, 0); col(ctx, INK, a); ctx.fill()
            ctx.restore()
            text(ctx, "EL SUYO", 770, y - 10, 40, "Anton", INK, a, maxw=230)
            text(ctx, "no se mueve", 770, y + 40, 36, "DM Sans", TOMA, a, bold=True, maxw=230)
    # ---------------- ESCENA 3 (13-19.6): por eso gira la cabeza
    if 12.9 < tm < 20.0:
        k = clamp((tm - 12.9) / 0.4) * (1 - clamp((tm - 19.5) / 0.5))
        text(ctx, "POR ESO GIRA", W/2, 290, 110, "Anton", INK, k)
        text(ctx, "LA CABEZA", W/2, 400, 110, "Anton", TOMA, k)
        ang = rot_angle(tm)
        owl_top(ctx, 540, 900, ang, k)
        text(ctx, f"{int(round(ang))}°", 540, 1340, 120, "Anton", TOMA, k)
        if tm > R1 + 0.1:
            a = clamp((tm - R1 - 0.1) / 0.3) * k
            text(ctx, "hasta ¾ de vuelta", 540, 1420, 50, "DM Sans", INK, a, bold=True)
        if tm > 18.3:
            a = clamp((tm - 18.3) / 0.3) * k
            rrect(ctx, 150, 1450, 780, 90, 45); col(ctx, INK, a); ctx.fill()
            text(ctx, "¿Y no se le corta la sangre?", 540, 1510, 46, "DM Sans", PAPER, a, bold=True)
    # ---------------- ESCENA 4 (19.6-28): el cuello por dentro
    if 19.4 < tm < 28.4:
        k = clamp((tm - 19.4) / 0.4) * (1 - clamp((tm - 27.9) / 0.5))
        if tm < 23.4:
            kk = k * (1 - clamp((tm - 23.0) / 0.4))
            text(ctx, "1 · EL DOBLE DE VÉRTEBRAS", W/2, 280, 80, "Anton", INK, kk)
            ctx.push_group()
            vert_stack(ctx, 330, 1250, 7, 840, tm, 20.3, 0.24, BONE, "TÚ", "en el cuello")
            vert_stack(ctx, 750, 1250, 14, 840, tm, 20.3, 0.12, MUST, "BÚHO", "en el cuello")
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kk)
        elif tm < 25.9:
            kk = clamp((tm - 23.2) / 0.4) * (1 - clamp((tm - 25.5) / 0.4)) * k
            text(ctx, "2 · ARTERIAS CON HOLGURA", W/2, 280, 80, "Anton", INK, kk)
            artery_hole(ctx, 540, 800, tm, kk)
            text(ctx, "pasan por un hueco de hueso", W/2, 1100, 48, "DM Sans", INK, kk, bold=True)
            text(ctx, "unas 10 veces más ancho", W/2, 1180, 70, "Anton", TOMA, kk)
            text(ctx, "y se mueven sin estirarse", W/2, 1250, 44, "DM Sans", INK, kk * 0.85, bold=True)
        else:
            kk = clamp((tm - 25.7) / 0.4) * k
            text(ctx, "3 · SANGRE DE RESERVA", W/2, 280, 80, "Anton", INK, kk)
            reservoir(ctx, 540, 760, tm, kk)
            text(ctx, "bajo la mandíbula, unos depósitos", W/2, 1180, 46, "DM Sans", INK, kk, bold=True)
            text(ctx, "se llenan mientras gira", W/2, 1260, 66, "Anton", BLOOD, kk)
    # ---------------- ESCENA 5 (28-32.5): pregunta final, vuelve el búho
    if tm > 27.9:
        k = clamp((tm - 27.9) / 0.5)
        lt = tm - 27.9
        turn = 1.0 * math.cos(clamp(lt / 1.2) * math.pi / 2) if lt < 1.2 else 0.0
        blink = clamp(1 - abs(tm - 30.6) / 0.12)
        branch(ctx, 1450, k)
        ctx.push_group()
        owl_front(ctx, 540, 1040, 1.0, turn, blink, (0, 0.2))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
        text(ctx, "¿QUÉ HABÍAS DICHO?", W/2, 260, 92, "Anton", INK, k)
        chips(ctx, tm, 0)
        text(ctx, "Escríbelo: BOLAS o TUBOS", W/2, 610, 46, "DM Sans", TOMA, k, bold=True)
        text(ctx, "Fuente: Johns Hopkins, revista Science (2013)", W/2, 1505, 28, "DM Sans", INK, 0.55 * k)

def render(out=None, times=None, fdir="."):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if times is not None:
        for tt in times:
            frame(ctx, tt); surf.write_to_png(os.path.join(fdir, f"f_{tt:05.2f}.png"))
        return
    wav = build_audio()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(ctx, i / FPS); surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    if "--frames" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1:]]
        render(times=ts, fdir=os.environ.get("FDIR", "."))
    else:
        render(sys.argv[1])
