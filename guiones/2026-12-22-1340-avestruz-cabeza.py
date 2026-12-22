"""En 30 Segundos — ¿El avestruz esconde la cabeza bajo tierra? (mito vs realidad)
Programa propio: dibuja un avestruz animado en la sabana (cairo) y sintetiza una
música original de marimba pentatónica. Uso: python3 este.py salida.mp4
Fuentes: Live Science, McGill OSS, Discover Wildlife (mito; Plinio; nido; tumbarse; 70 km/h),
IFLScience / World Animal Protection (ojo ~5 cm, mayor que su cerebro)."""
import sys, math, subprocess, wave, random
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "avestruz.mp4"
WAV = OUT + ".wav"

# Paleta sabana al atardecer
SKY1 = (0.99, 0.80, 0.55); SKY2 = (0.96, 0.55, 0.38)
SAND = (0.93, 0.78, 0.52); SAND2 = (0.84, 0.66, 0.40)
INK = (0.18, 0.11, 0.08); CREAM = (1.0, 0.97, 0.90)
TEAL = (0.05, 0.45, 0.47); RED = (0.80, 0.16, 0.14)
FEATH = (0.16, 0.12, 0.11); SKIN = (0.80, 0.62, 0.58); SKIN2 = (0.70, 0.50, 0.47)
GROUND = 1260

ESC = [  # (inicio, fin)
    (0.0, 4.5), (4.5, 9.5), (9.5, 16.0), (16.0, 22.0), (22.0, 27.5), (27.5, 31.5), (31.5, 34.5)]
DUR = ESC[-1][1]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ música
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
BPM = 100; beat = 60 / BPM
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
penta = [62, 64, 66, 69, 71, 74, 76, 78, 81]  # Re mayor pentatónica
random.seed(22)
def pluck(t0, f, amp, dec=4.0, length=1.2):
    s = int(t0 * SR); e = min(n, s + int(length * SR))
    if s >= n: return
    tt = t[s:e] - t0
    env = np.exp(-dec * tt) * np.minimum(1, tt / 0.004)
    out[s:e] += amp * env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-12 * tt))
bajos = [50, 47, 43, 45]  # D B G A
k = 0; tb = 0.0; idx = 4
while tb < DUR - 0.5:
    bar = int(tb / (4 * beat)) % 4
    if k % 4 == 0: pluck(tb, nota(bajos[bar] - 12 + 12), 0.30, dec=2.2, length=2.0)
    if k % 4 == 2: pluck(tb, nota(bajos[bar] + 7), 0.14, dec=3, length=1.5)
    # melodía: paseo pentatónico, silencios ocasionales
    if random.random() < 0.72:
        idx = max(0, min(len(penta) - 1, idx + random.choice([-2, -1, -1, 1, 1, 2])))
        pluck(tb, nota(penta[idx]), 0.17)
    if random.random() < 0.3:
        pluck(tb + beat / 2, nota(penta[max(0, idx - 1)]), 0.10)
    tb += beat; k += 1
# shaker suave en corcheas
rng = np.random.default_rng(5); noise = rng.standard_normal(n)
noise = noise - np.convolve(noise, np.ones(8) / 8, mode="same")  # paso alto
sh = np.zeros(n); tt0 = 0.0
while tt0 < DUR:
    s = int(tt0 * SR); e = min(n, s + int(0.07 * SR)); x = t[s:e] - tt0
    sh[s:e] += np.exp(-60 * x) * (0.05 if int(round(tt0 / (beat / 2))) % 2 else 0.03); tt0 += beat / 2
out += noise * sh
# golpe del sello MITO (2.6 s): bombo grave
s = int(2.6 * SR); x = t[s:s + int(0.5 * SR)] - 2.6
out[s:s + len(x)] += 0.5 * np.exp(-9 * x) * np.sin(2 * np.pi * (55 + 60 * np.exp(-30 * x)) * x)
out *= np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.85
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def font(name, size, bold=False):
    ctx.select_font_face(name, 0, 1 if bold else 0); ctx.set_font_size(size)

def text_c(s, x, y, size, name="Anton", col=INK, a=1.0, maxw=820, bold=False):
    font(name, size, bold)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 3; font(name, size, bold); ex = ctx.text_extents(s)
    ctx.move_to(x - ex[4] / 2 - ex[0], y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def wrap(s, size, name, maxw):
    font(name, size); lines, cur = [], ""
    for wd in s.split():
        tt = (cur + " " + wd).strip()
        if ctx.text_extents(tt)[4] > maxw and cur: lines.append(cur); cur = wd
        else: cur = tt
    return lines + ([cur] if cur else [])

def sub_block(s, y, a, size=42, col=INK, maxw=800):
    for i, ln in enumerate(wrap(s, size, "DM Sans", maxw)):
        text_c(ln, W / 2, y + i * size * 1.3, size, "DM Sans", col, a, maxw=maxw + 40)

def title(lines, y, a, slide, size=104, accent_last=True):
    for i, ln in enumerate(lines):
        col = TEAL if (accent_last and i == len(lines) - 1 and len(lines) > 1) else INK
        text_c(ln, W / 2 + (1 - slide) * 60 * (1 if i % 2 else -1), y + i * size * 1.08, size, "Anton", col, a)

def rrect(x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def background(tm, scroll=0.0):
    g = cairo.LinearGradient(0, 0, 0, GROUND); g.add_color_stop_rgb(0, *SKY1); g.add_color_stop_rgb(1, *SKY2)
    ctx.set_source(g); ctx.rectangle(0, 0, W, GROUND); ctx.fill()
    # sol que baja muy despacio
    sy = 900 + tm * 4
    rg = cairo.RadialGradient(780, sy, 0, 780, sy, 260)
    rg.add_color_stop_rgba(0, 1, 0.93, 0.7, 0.9); rg.add_color_stop_rgba(0.45, 1, 0.85, 0.55, 0.55); rg.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    ctx.set_source(rg); ctx.arc(780, sy, 260, 0, 2 * math.pi); ctx.fill()
    # colinas lejanas
    ctx.set_source_rgb(0.86, 0.52, 0.40); ctx.move_to(0, GROUND)
    for x in range(0, W + 41, 40):
        ctx.line_to(x, GROUND - 70 - 30 * math.sin((x + scroll * 0.2) / 170) - 15 * math.sin((x + scroll * 0.2) / 61))
    ctx.line_to(W, GROUND); ctx.close_path(); ctx.fill()
    # acacias (se desplazan con scroll)
    for base in (130, 640, 1150):
        ax = (base - scroll * 0.5) % 1500 - 200
        acacia(ax, GROUND - 40, 0.75)
    # suelo
    g2 = cairo.LinearGradient(0, GROUND, 0, H); g2.add_color_stop_rgb(0, *SAND); g2.add_color_stop_rgb(1, *SAND2)
    ctx.set_source(g2); ctx.rectangle(0, GROUND - 2, W, H); ctx.fill()
    ctx.set_source_rgba(*SAND2, 0.7)
    for i in range(14):
        gx = ((i * 157 + 40) - scroll) % (W + 100) - 50; gy = GROUND + 40 + (i * 73) % 400
        ctx.move_to(gx, gy); ctx.line_to(gx + 30, gy); ctx.set_line_width(4); ctx.stroke()

def acacia(x, y, s):
    ctx.set_source_rgb(0.55, 0.30, 0.24)
    ctx.set_line_width(10 * s); ctx.move_to(x, y); ctx.line_to(x + 8 * s, y - 120 * s); ctx.stroke()
    ctx.set_line_width(6 * s); ctx.move_to(x + 5 * s, y - 80 * s); ctx.line_to(x - 40 * s, y - 130 * s); ctx.stroke()
    ctx.save(); ctx.translate(x, y - 145 * s); ctx.scale(1, 0.28)
    ctx.arc(0, 0, 120 * s, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def ostrich(x, ground, sc=1.0, head=None, leg_phase=None, lie=0.0, blink=False, eye_big=1.0):
    """Avestruz mirando a la derecha. head=(dx,dy) relativo a (x,ground) a escala 1."""
    ctx.save(); ctx.translate(x, ground); ctx.scale(sc, sc)
    hip_y = lerp(-310, -95, lie)
    by = hip_y - 40  # centro del cuerpo
    # patas
    if lie < 0.9:
        ctx.set_source_rgb(*SKIN2); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        for side, off in ((0, 0.0), (1, math.pi)):
            ph = (leg_phase + off) if leg_phase is not None else 0
            sw = math.sin(ph) if leg_phase is not None else (0.12 if side else -0.12)
            lift = max(0, math.cos(ph)) * 70 if leg_phase is not None else 0
            hx, hy = (-10 + side * 30), hip_y + 20
            foot_x = hx + sw * 110; foot_y = -lift * (1 - lie)
            foot_y = lerp(foot_y, hip_y + 20, lie)
            kx = (hx + foot_x) / 2 + 45; ky = (hy + foot_y) / 2 - 10
            ctx.set_line_width(20 if side == 0 else 18)
            ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.stroke()
            ctx.set_line_width(14); ctx.move_to(kx, ky); ctx.line_to(foot_x, foot_y); ctx.stroke()
            ctx.set_line_width(10); ctx.move_to(foot_x - 6, foot_y); ctx.line_to(foot_x + 34, foot_y); ctx.stroke()
            # muslo emplumado
            if side == 0:
                ctx.set_source_rgb(*SKIN); ctx.save(); ctx.translate(hx, hy - 5); ctx.scale(1, 1.4)
                ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.restore(); ctx.fill(); ctx.set_source_rgb(*SKIN2)
    # cola blanca
    ctx.set_source_rgb(*CREAM)
    ctx.move_to(-130, by - 30); ctx.curve_to(-230, by - 110, -250, by - 10, -215, by + 30)
    ctx.curve_to(-190, by + 10, -170, by + 20, -130, by + 20); ctx.close_path(); ctx.fill()
    # cuerpo
    ctx.set_source_rgb(*FEATH); ctx.save(); ctx.translate(0, by); ctx.scale(1, 0.62)
    ctx.arc(0, 0, 160, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # plumas de ala (onduladas, puntas blancas)
    ctx.set_source_rgba(*CREAM, 0.9)
    for i in range(5):
        ax = -90 + i * 34
        ctx.move_to(ax, by + 30); ctx.curve_to(ax - 10, by + 70, ax + 25, by + 85, ax + 30, by + 55); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.10); ctx.save(); ctx.translate(-20, by - 40); ctx.scale(1, 0.4)
    ctx.arc(0, 0, 100, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # cuello
    bx, bny = 120, by - 50
    if head is None: head = (230, -620)
    hx, hy = head
    k = clamp((bny - hy) / 220, -1, 1)
    c1 = (bx + 50, bny - 130 * (0.4 + 0.6 * abs(k)) if k > -0.3 else bny - 140)
    c2 = (hx - 20 * k, hy + 140 * k)
    ctx.set_source_rgb(*SKIN); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(30); ctx.move_to(bx, bny); ctx.curve_to(*c1, *c2, hx, hy); ctx.stroke()
    ctx.set_line_width(44); ctx.move_to(bx - 10, bny + 10); ctx.line_to(bx + 6, bny - 14); ctx.stroke()
    # cabeza
    ang = 0.0 if k > -0.3 else 0.9
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.set_source_rgb(*SKIN); ctx.save(); ctx.scale(1, 0.75); ctx.arc(0, 0, 36, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(0.90, 0.72, 0.52)
    ctx.move_to(22, -10); ctx.curve_to(60, -12, 78, -2, 80, 6); ctx.curve_to(60, 14, 40, 14, 22, 12); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(2.5); ctx.move_to(30, 4); ctx.line_to(76, 5); ctx.stroke()
    er = 13 * eye_big
    if blink:
        ctx.set_line_width(4); ctx.move_to(-er, -6); ctx.line_to(er, -6); ctx.stroke()
    else:
        ctx.set_source_rgb(1, 1, 1); ctx.arc(2, -6, er, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*INK); ctx.arc(5, -6, er * 0.62, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(1, 1, 1); ctx.arc(8, -10, er * 0.22, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3)
        for j in range(4):
            a = -2.4 + j * 0.35
            ctx.move_to(2 + math.cos(a) * er, -6 + math.sin(a) * er); ctx.line_to(2 + math.cos(a) * (er + 9), -6 + math.sin(a) * (er + 9)); ctx.stroke()
    ctx.restore(); ctx.restore()

def stamp(s, x, y, a, sc, col=RED, rot=-0.18):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc)
    font("Anton", 120); ex = ctx.text_extents(s); w = ex[4] + 70; h = 160
    ctx.set_source_rgba(*col, a); ctx.set_line_width(12); rrect(-w / 2, -h / 2, w, h, 22); ctx.stroke()
    ctx.move_to(-ex[4] / 2 - ex[0], 45); ctx.show_text(s); ctx.new_path(); ctx.restore()

def egg(x, y, r=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(r, r)
    ctx.set_source_rgb(0.98, 0.95, 0.84); ctx.save(); ctx.scale(1, 0.8); ctx.arc(0, 0, 38, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(0.6, 0.5, 0.35, 0.35); ctx.set_line_width(3); ctx.save(); ctx.scale(1, 0.8); ctx.arc(0, 0, 38, 0.2, 2.2); ctx.restore(); ctx.stroke()
    ctx.restore()

def tag(s, x, y, a, col=TEAL):
    if a <= 0: return
    font("DM Sans", 38, True); ex = ctx.text_extents(s)
    ctx.set_source_rgba(*col, a); rrect(x - ex[4] / 2 - 26, y - 46, ex[4] + 52, 66, 33); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - ex[4] / 2 - ex[0], y); ctx.show_text(s); ctx.new_path()

def card(y, h, a):
    ctx.set_source_rgba(1, 0.97, 0.90, 0.82 * a); rrect(70, y, W - 140, h, 36); ctx.fill()

def scene_alpha(tm, i):
    a0, a1 = ESC[i]
    return ease((tm - a0) / 0.5) * (1 - smooth((tm - (a1 - 0.35)) / 0.35)) if i < len(ESC) - 1 else ease((tm - a0) / 0.5)

def frame(tm):
    sc = next(i for i, (a, b) in enumerate(ESC) if tm < b or i == len(ESC) - 1)
    a0, a1 = ESC[sc]; lt = tm - a0; A = scene_alpha(tm, sc) if sc > 0 else min(1, 1 - smooth((tm - (a1 - 0.35)) / 0.35))
    scroll = 0.0
    if sc == 4: scroll = (tm - a0) * 900
    background(tm, scroll)

    if sc == 0:  # gancho: avestruz con la cabeza "en un hoyo"
        hole_x, hole_y = 700, GROUND + 60
        ctx.set_source_rgb(0.35, 0.22, 0.14); ctx.save(); ctx.translate(hole_x, hole_y); ctx.scale(1, 0.32); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        dip = 0.6 + 0.4 * smooth(lt / 1.2)
        ostrich(430, GROUND + 70, 1.0, head=(lerp(260, 270, dip), lerp(-580, -5, dip)))
        ctx.set_source_rgb(0.35, 0.22, 0.14); ctx.save(); ctx.translate(hole_x, hole_y); ctx.scale(1, 0.32)
        ctx.arc(0, 0, 90, 0, math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgb(*SAND2); ctx.set_line_width(6); ctx.save(); ctx.translate(hole_x, hole_y); ctx.scale(1, 0.32); ctx.arc(0, 0, 92, 0, math.pi); ctx.restore(); ctx.stroke()
        card(190, 470, 1)
        title(["¿ESCONDE LA", "CABEZA BAJO", "TIERRA?"], 330, A, 1, size=110)
        sub_block("El avestruz y el mito animal más famoso", 610, A * ease((lt - 0.5) / 0.5), size=38)
        stamp("MITO", 790, 820, A * ease((lt - 2.5) / 0.15), lerp(1.6, 1.0, ease((lt - 2.5) / 0.25)))

    elif sc == 1:  # nunca lo hace + Plinio
        look = math.sin(lt * 2.2) * 40
        ostrich(470, GROUND + 70, 1.0, head=(240 + look, -600 + abs(look) * 0.4), blink=(1.9 < lt < 2.05 or 3.9 < lt < 4.05))
        card(190, 520, A)
        title(["NUNCA", "LO HACE"], 320, A, ease(lt / 0.6), size=120)
        sub_block("La idea es antiquísima: hace casi 2.000 años, Plinio el Viejo ya escribió que escondía la cabeza (¡en un arbusto!).", 530, A * ease((lt - 0.6) / 0.5), size=38)
        # pergamino
        pa = A * ease((lt - 1.4) / 0.5); py = 1060
        if pa > 0:
            ctx.save(); ctx.translate(830, py); ctx.rotate(0.12)
            ctx.set_source_rgba(0.99, 0.93, 0.78, pa); rrect(-110, -80, 220, 160, 14); ctx.fill()
            ctx.set_source_rgba(*INK, pa); font("Anton", 46); ctx.move_to(-78, -8); ctx.show_text("SIGLO I")
            ctx.set_line_width(4)
            for j in range(3): ctx.move_to(-80, 25 + j * 18); ctx.line_to(80 - j * 30, 25 + j * 18); ctx.stroke()
            ctx.restore()

    elif sc == 2:  # pista 1: el nido
        ctx.set_source_rgb(*SAND2); ctx.save(); ctx.translate(720, GROUND + 90); ctx.scale(1, 0.25); ctx.arc(0, 0, 210, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgb(0.74, 0.56, 0.33); ctx.save(); ctx.translate(720, GROUND + 95); ctx.scale(1, 0.22); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        cyc = (lt % 2.4) / 2.4; d = smooth(min(1, cyc * 3)) * (1 - smooth((cyc - 0.6) * 3))
        rot = (lt // 2.4)
        for j, (ex_, ey_) in enumerate([(640, GROUND + 90), (720, GROUND + 100), (800, GROUND + 88), (690, GROUND + 70), (760, GROUND + 72)]):
            wob = math.sin(lt * 9 + j) * 4 * d
            egg(ex_ + wob, ey_, 0.9)
        ostrich(360, GROUND + 60, 0.95, head=(lerp(250, 380, d), lerp(-600, -40, d)))
        card(190, 560, A)
        tag("PISTA 1", W / 2, 270, A)
        title(["EL NIDO"], 400, A, ease(lt / 0.6), size=120)
        sub_block("No construye nido: cava un hoyo poco profundo en la arena y mete la cabeza para girar los huevos varias veces al día.", 500, A * ease((lt - 0.5) / 0.5), size=38)
        ctx.set_source_rgba(*TEAL, A * ease((lt - 1.5) / 0.5)); ctx.set_line_width(6); ctx.set_dash([14, 10])
        ctx.move_to(900, 900); ctx.curve_to(930, 1050, 880, 1180, 810, 1260); ctx.stroke(); ctx.set_dash([])
        tag("girando huevos", 820, 880, A * ease((lt - 1.5) / 0.5), col=INK)

    elif sc == 3:  # pista 2: camuflaje
        lie = smooth((lt - 0.4) / 1.4)
        ostrich(330, GROUND + 70, 1.0, head=(lerp(240, 470, lie), lerp(-600, -30, lie)), lie=lie)
        card(190, 560, A)
        tag("PISTA 2", W / 2, 270, A)
        title(["EL CAMUFLAJE"], 400, A, ease(lt / 0.6), size=120)
        sub_block("Si no puede huir, se tumba con el cuello estirado sobre el suelo. De lejos, ¡parece que no tiene cabeza!", 500, A * ease((lt - 0.5) / 0.5), size=38)
        # visor de prismáticos
        va = A * ease((lt - 2.6) / 0.6)
        if va > 0:
            ctx.set_source_rgba(*INK, va); ctx.set_line_width(8)
            for cx in (280, 410):
                ctx.new_sub_path(); ctx.arc(cx, 1180, 120, 0, 2 * math.pi); ctx.stroke()
            tag("¿una roca?", 345, 1450, va, col=INK)

    elif sc == 4:  # realidad: correr
        ostrich(450, GROUND + 70, 0.95, head=(330, -560 + math.sin(lt * 14) * 10), leg_phase=lt * 14)
        ctx.set_source_rgba(*CREAM, 0.8); ctx.set_line_width(6)
        for j in range(5):
            yy = 920 + j * 70; xx = 140 - ((lt * 700 + j * 90) % 160)
            ctx.move_to(xx, yy); ctx.line_to(xx + 120, yy); ctx.stroke()
        card(190, 400, A)
        tag("REALIDAD", W / 2, 270, A, col=RED)
        title(["SU DEFENSA", "ES CORRER"], 380, A, ease(lt / 0.6), size=104)
        # velocímetro
        gx, gy = 260, 800; ctx.new_path(); v = 70 * ease((lt - 0.8) / 2.2)
        ctx.set_source_rgba(1, 0.97, 0.9, 0.9 * A); ctx.arc(gx, gy, 150, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*INK, A); ctx.set_line_width(5); ctx.arc(gx, gy, 150, math.pi, 2 * math.pi); ctx.stroke()
        for j in range(8):
            a = math.pi + j * math.pi / 7
            ctx.move_to(gx + math.cos(a) * 130, gy + math.sin(a) * 130); ctx.line_to(gx + math.cos(a) * 148, gy + math.sin(a) * 148); ctx.stroke()
        a = math.pi + (v / 80) * math.pi
        ctx.set_source_rgba(*RED, A); ctx.set_line_width(9); ctx.move_to(gx, gy); ctx.line_to(gx + math.cos(a) * 120, gy + math.sin(a) * 120); ctx.stroke()
        ctx.arc(gx, gy, 12, 0, 2 * math.pi); ctx.fill()
        text_c(f"{int(round(v))} km/h", gx, gy + 90, 84, "Anton", RED, A, maxw=360)
        sub_block("El ave más rápida en tierra.", 1440, A * ease((lt - 2.5) / 0.5), size=40)

    elif sc == 5:  # bonus ojo
        z = ease(lt / 1.2)
        ostrich(lerp(450, 260, z), GROUND + lerp(70, 760, z), lerp(1.0, 2.0, z), head=(250, -560), eye_big=lerp(1.0, 1.6, z), blink=(2.5 < lt < 2.65))
        card(190, 540, A)
        title(["Y UN EXTRA:", "SU OJO"], 320, A, ease(lt / 0.6), size=104)
        sub_block("Cada ojo mide unos 5 cm: más grande que su cerebro. Así detecta el peligro desde muy lejos.", 530, A * ease((lt - 0.6) / 0.5), size=38)
        ra = A * ease((lt - 1.4) / 0.4)
        if ra > 0:
            ex_ = 260 + 250 * 2 + 2 * 2; ey_ = GROUND + 760 - 560 * 2 - 12
            ctx.set_source_rgba(*RED, ra); ctx.set_line_width(6)
            ctx.arc(ex_, ey_, 52, 0, 2 * math.pi); ctx.stroke()
            ctx.move_to(ex_ + 60, ey_ - 30); ctx.line_to(ex_ + 140, ey_ - 120); ctx.stroke()
            text_c("≈5 cm", ex_ + 160, ey_ - 140, 70, "Anton", RED, ra, maxw=300)

    else:  # llamada final
        ostrich(330, GROUND + 70, 1.0, head=(250 + math.sin(lt * 3) * 25, -560), blink=(1.0 < lt < 1.15))
        card(190, 540, A)
        title(["¿QUÉ MITO", "ANIMAL", "DESMONTAMOS?"], 330, A, ease(lt / 0.6), size=104)
        sub_block("Escríbelo en comentarios", 690, A * ease((lt - 0.5) / 0.4), size=40)
        # bocadillo
        ba = A * ease((lt - 0.8) / 0.5)
        if ba > 0:
            ctx.set_source_rgba(1, 1, 1, ba); rrect(640, 820, 290, 160, 40); ctx.fill()
            ctx.move_to(680, 975); ctx.line_to(640, 1040); ctx.line_to(730, 978); ctx.fill()
            text_c("¿...?", 785, 930, 90, "Anton", TEAL, ba, maxw=250)

only = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
if only:
    for tm in only:
        frame(tm); surf.write_to_png(f"{OUT}_{tm:05.1f}.png")
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    frame(i / FPS); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
import os; os.remove(WAV)
