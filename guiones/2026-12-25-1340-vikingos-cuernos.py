"""En 30 Segundos — ¿Los vikingos llevaban cascos con cuernos? (historia, mito vs realidad)
Programa propio: dibuja un casco con cuernos que pierde los cuernos y se transforma en el casco de
Gjermundbu (casquete de hierro remachado con «gafas» protectoras), sus 9 fragmentos encajando; después
un escenario de ópera de 1876 con telón rojo que se abre y un casco de atrezo bajo un foco; una línea
del tiempo que se desplaza (Edad del Bronce -> vikingos -> 1876) y un cierre con veredicto sellado.
Paleta verde pino noche + pergamino + óxido; música original: bordón en La eólico, lira pulsada
(Karplus-Strong) y tambor de marco a 76 ppm.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: History.com «Did Vikings really wear horned helmets?» (Gjermundbu, 1943, Noruega: único casco
completo que se puede llamar vikingo, siglo X, casquete redondo de hierro con protección de ojos y nariz, sin
cuernos; Doepler diseñó cascos con cuernos para el Anillo del nibelungo de Wagner en la década de 1870; los
cascos con cuernos antiguos son anteriores a los vikingos); lex.dk «MYTE: Havde vikingernes hjelme horn?»
(figurín de Doepler para el estreno de 1876; cascos de Veksø, Edad del Bronce, ceremoniales; ningún casco
vikingo conocido tiene cuernos); USC Scalar «Gjermundbu Helmet» (h. 970 d. C., placas de hierro remachadas,
reconstruido a partir de 9 fragmentos).
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "vikingos.mp4"
WAV = OUT + ".wav"

BG0 = (0.05, 0.11, 0.10); BG1 = (0.10, 0.20, 0.17)
PARCH = (0.95, 0.89, 0.74); RUST = (0.85, 0.36, 0.18); IRON = (0.55, 0.58, 0.60)
IRON_D = (0.30, 0.33, 0.35); HORN = (0.92, 0.84, 0.66); HORN_D = (0.62, 0.52, 0.36)
GOLD = (0.98, 0.76, 0.30); RED = (0.62, 0.08, 0.10); MINT = (0.55, 0.85, 0.72); WHITE = (0.98, 0.97, 0.93)

ESC = [(0.0, 3.6), (3.6, 11.0), (11.0, 17.5), (17.5, 24.5), (24.5, 29.0), (29.0, 33.0)]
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
rng = np.random.default_rng(1876)
BEAT = 60 / 76
# bordón (La + Mi) con vibrato lento
for m, a in ((45, 0.10), (52, 0.06), (57, 0.03)):
    f = nota(m); out += a * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.2 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t))
def pluck(t0, m, amp, dur=1.6):
    s = int(t0 * SR); N = min(n - s, int(dur * SR))
    if N <= 0: return
    p = int(SR / nota(m)); buf = rng.uniform(-1, 1, p); y = np.zeros(N)
    for i in range(N):
        y[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    out[s:s + N] += amp * y
def drum(t0, amp, low=True):
    s = int(t0 * SR); N = min(n - s, int(0.5 * SR))
    if N <= 0: return
    tt = np.arange(N) / SR; f0 = 70 if low else 140
    y = np.sin(2 * np.pi * (f0 * tt + 40 * (1 - np.exp(-tt * 30)) / 30)) * np.exp(-tt * 7)
    y += 0.25 * rng.standard_normal(N) * np.exp(-tt * 40)
    out[s:s + N] += amp * y
mel = [69, 72, 74, 76, 74, 72, 71, 69, 67, 69, 72, 71]
for b in range(int(DUR / BEAT)):
    tb = b * BEAT
    if tb > DUR - 1.2: break
    if b % 4 == 0: drum(tb, 0.45)
    elif b % 4 == 2 and tb > 3.6: drum(tb, 0.25, False)
    if b % 2 == 0 or 17.5 < tb < 29: pluck(tb + 0.02, mel[(b // (1 if tb > 17.5 else 2)) % len(mel)], 0.22)
out *= np.minimum(1, (DUR - t) / 1.8) * np.minimum(1, t / 0.05)
out = out / np.max(np.abs(out)) * 0.8
wv = wave.open(WAV, "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((out * 32767).astype('<i2').tobytes()); wv.close()

# ------------------------------------------------------------------ dibujo
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)

def text(s, x, y, size, font="Anton", col=WHITE, a=1.0, bold=False, maxw=880, shadow=True):
    if a <= 0: return
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    xx = x - ex[4] / 2 - ex[0]
    if shadow:
        ctx.move_to(xx + 4, y + 5); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.show_text(s)
    ctx.move_to(xx, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()

def background(tm):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *BG0); g.add_color_stop_rgb(1, *BG1)
    ctx.set_source(g); ctx.paint()
    # cenefa de nudos (trenzado) arriba y abajo que se desliza
    for yb in (150, 1600):
        ctx.set_line_width(5); ctx.set_source_rgba(*PARCH, 0.18)
        for ph in (0, math.pi):
            ctx.new_path()
            for x in range(-20, W + 21, 8):
                y = yb + 16 * math.sin((x + tm * 30) / 40 + ph)
                ctx.line_to(x, y)
            ctx.stroke()

def horn(cx, cy, side, s, a, off=(0, 0), rot=0.0):
    """cuerno curvo cónico; side = -1 izquierda, +1 derecha"""
    ctx.save(); ctx.translate(cx + off[0], cy + off[1]); ctx.rotate(rot); ctx.scale(side * s, s)
    ctx.new_path(); ctx.move_to(0, -40); ctx.curve_to(110, -60, 170, -150, 150, -290)
    ctx.curve_to(120, -170, 70, -110, 0, 30); ctx.close_path()
    g = cairo.LinearGradient(0, 0, 150, -290); g.add_color_stop_rgba(0, *HORN_D, a); g.add_color_stop_rgba(1, *HORN, a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(0.25, 0.18, 0.1, a); ctx.set_line_width(4); ctx.stroke()
    for k in range(1, 5):  # anillos del cuerno
        u = k / 5; x1, y1 = lerp(10, 150, u ** 1.2), lerp(-20, -270, u)
        ctx.move_to(x1 - 22 * (1 - u), y1 + 10); ctx.line_to(x1 + 26 * (1 - u) + 4, y1 - 6)
        ctx.set_source_rgba(0.35, 0.26, 0.15, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def helmet(cx, cy, s, a, guard=0.0, pieces=1.0, tm=0.0):
    """casquete de hierro; guard = 0..1 aparición de las gafas; pieces < 1: fragmentos sueltos"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    R = 230
    # 4 placas del casquete (separadas si pieces < 1)
    for q in range(4):
        a0 = math.pi + q * math.pi / 4; a1 = a0 + math.pi / 4; mid = (a0 + a1) / 2
        d = (1 - ease(pieces)) * 140; ox, oy = d * math.cos(mid), d * math.sin(mid) - (1 - ease(pieces)) * 60
        ctx.new_path(); ctx.move_to(ox, oy); ctx.arc(ox, oy, R, a0, a1); ctx.close_path()
        g = cairo.RadialGradient(-70, -150, 20, 0, -60, 300)
        g.add_color_stop_rgba(0, 0.85, 0.87, 0.88, a); g.add_color_stop_rgba(1, *IRON_D, a)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(0.12, 0.13, 0.14, a); ctx.set_line_width(5); ctx.stroke()
    pk = ease(pieces)
    # aro inferior
    ctx.new_path(); ctx.rectangle(-R - 8, -10 + (1 - pk) * 90, 2 * R + 16, 38)
    ctx.set_source_rgba(*IRON, a); ctx.fill_preserve(); ctx.set_source_rgba(0.12, 0.13, 0.14, a); ctx.set_line_width(5); ctx.stroke()
    # tiras cruzadas (cresta)
    ctx.set_source_rgba(*IRON, a * pk); ctx.set_line_width(30)
    ctx.arc(0, 0, R - 14, math.pi * 1.06, math.pi * 1.94); ctx.stroke()
    ctx.move_to(0, -R + 2); ctx.line_to(0, 0); ctx.stroke()
    # remaches
    for k in range(9):
        an = math.pi + (k + 0.5) * math.pi / 9
        ctx.arc((R - 14) * math.cos(an), (R - 14) * math.sin(an), 7, 0, 6.29)
        ctx.set_source_rgba(0.9, 0.9, 0.9, a * pk); ctx.fill()
    for k in range(10):
        ctx.arc(-R + 20 + k * (2 * R - 40) / 9, 9 + (1 - pk) * 90, 6, 0, 6.29); ctx.set_source_rgba(0.92, 0.92, 0.9, a); ctx.fill()
    # pico superior
    ctx.arc(0, -R - 6, 16, 0, 6.29); ctx.set_source_rgba(*IRON, a * pk); ctx.fill()
    # gafas (protección de ojos y nariz)
    if guard > 0:
        ga = a * ease(guard); dy = (1 - ease(guard)) * 60
        ctx.set_line_width(22); ctx.set_source_rgba(*IRON, ga)
        for sx in (-1, 1):
            ctx.new_path(); ctx.arc(sx * 70, 78 + dy, 54, math.pi, 2 * math.pi); ctx.stroke()
            ctx.new_path(); ctx.arc(sx * 70, 78 + dy, 54, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        ctx.move_to(0, 28 + dy); ctx.line_to(0, 150 + dy); ctx.stroke()
        ctx.set_line_width(4); ctx.set_source_rgba(0.12, 0.13, 0.14, ga)
        for sx in (-1, 1):
            ctx.new_path(); ctx.arc(sx * 70, 78 + dy, 65, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def stamp(word, x, y, col, a, k, rot=-0.12, size=120):
    if a <= 0: return
    sc = lerp(1.8, 1.0, back(k))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.select_font_face("Anton"); ctx.set_font_size(size); ex = ctx.text_extents(word)
    w, h = ex[4] + 60, size + 30
    ctx.rectangle(-w / 2, -h / 2, w, h); ctx.set_source_rgba(*col, a * ease(k)); ctx.set_line_width(10); ctx.stroke()
    ctx.move_to(-ex[4] / 2 - ex[0], size * 0.36); ctx.show_text(word); ctx.restore()

def scene_fade(tm, si):
    a0, b0 = ESC[si]; lt = tm - a0
    fin = 1 if si == len(ESC) - 1 else 1 - smooth((tm - (b0 - 0.35)) / 0.35)
    fi = 1 if si == 0 else ease(lt / 0.4)
    return lt, fi * fin

def frame(tm):
    si = next((i for i, (a, b) in enumerate(ESC) if a <= tm < b), len(ESC) - 1)
    lt, fa = scene_fade(tm, si)
    background(tm)

    if si == 0:  # gancho: casco con cuernos + pregunta
        bob = 8 * math.sin(tm * 2.2)
        cx, cy = 540, 1050 + bob
        horn(cx - 200, cy - 40, -1, 1.15, fa, rot=0.05 * math.sin(tm * 3))
        horn(cx + 200, cy - 40, 1, 1.15, fa, rot=-0.05 * math.sin(tm * 3))
        helmet(cx, cy, 1.0, fa)
        text("¿LOS VIKINGOS LLEVABAN", 540, 330, 92, col=PARCH, a=fa)
        text("CASCOS CON CUERNOS?", 540, 450, 112, col=GOLD, a=fa)
        text("mito o realidad", 540, 1330, 58, "DM Sans", MINT, fa * (0.7 + 0.3 * math.sin(tm * 4)), bold=True)
    elif si == 1:  # realidad: Gjermundbu
        cx, cy = 540, 1000
        fly = ease((lt - 0.3) / 1.4)
        if fly < 1:
            horn(cx - 200, cy - 40, -1, 1.15, fa * (1 - fly), off=(-500 * fly, -300 * fly + 600 * fly * fly), rot=-2.5 * fly)
            horn(cx + 200, cy - 40, 1, 1.15, fa * (1 - fly), off=(500 * fly, -300 * fly + 600 * fly * fly), rot=2.5 * fly)
        # fragmentos que se separan y se vuelven a juntar (9 piezas reconstruidas)
        pieces = 1 - 0.8 * smooth((lt - 1.4) / 0.7) * (1 - smooth((lt - 2.6) / 1.2))
        helmet(cx, cy, 1.0, fa, guard=(lt - 3.3) / 0.9, pieces=pieces)
        text("REALIDAD", 540, 300, 120, col=MINT, a=fa)
        text("1943 · GJERMUNDBU, NORUEGA", 540, 390, 54, "DM Sans", PARCH, fa * ease((lt - 0.6) / 0.5), bold=True)
        text("9 fragmentos reconstruidos", 540, 470, 46, "DM Sans", IRON, fa * ease((lt - 1.6) / 0.5) * (1 - ease((lt - 3.6) / 0.4)), bold=True)
        text("hierro + gafas protectoras", 540, 470, 46, "DM Sans", GOLD, fa * ease((lt - 3.8) / 0.5), bold=True)
        text("El único casco vikingo completo", 540, 1330, 60, col=WHITE, a=fa * ease((lt - 4.4) / 0.5))
        text("siglo X · y SIN CUERNOS", 540, 1420, 70, col=GOLD, a=fa * ease((lt - 5.0) / 0.5))
    elif si == 2:  # ópera de 1876
        # escenario
        ctx.set_source_rgba(0.04, 0.03, 0.03, fa); ctx.rectangle(80, 560, 920, 820); ctx.fill()
        ctx.set_source_rgba(0.35, 0.22, 0.12, fa); ctx.rectangle(80, 1260, 920, 120); ctx.fill()
        for k in range(12):
            ctx.set_source_rgba(0.25, 0.15, 0.08, fa); ctx.rectangle(80 + k * 77, 1260, 3, 120); ctx.fill()
        # foco
        sp = ease((lt - 1.0) / 0.8)
        g = cairo.RadialGradient(540, 1180, 20, 540, 1180, 360)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.45 * sp * fa); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        ctx.set_source(g); ctx.move_to(470, 560); ctx.line_to(610, 560); ctx.line_to(860, 1300); ctx.line_to(220, 1300); ctx.close_path(); ctx.fill()
        # casco de atrezo sobre un pedestal: le vuelven a crecer los cuernos
        ctx.set_source_rgba(*PARCH, 0.7 * fa); ctx.rectangle(490, 1110, 100, 160); ctx.fill()
        grow = ease((lt - 1.6) / 1.0)
        hs = 0.42
        if grow > 0:
            horn(540 - 200 * hs, 1070 - 40 * hs, -1, 1.15 * hs * grow, fa)
            horn(540 + 200 * hs, 1070 - 40 * hs, 1, 1.15 * hs * grow, fa)
        helmet(540, 1070, hs, fa)
        # telón que se abre
        op = ease((lt - 0.2) / 1.2)
        for side in (-1, 1):
            w = lerp(460, 120, op)
            x0 = 80 if side < 0 else 1000 - w
            g = cairo.LinearGradient(x0, 0, x0 + w, 0)
            for k in range(9):
                g.add_color_stop_rgba(k / 8, *(RED if k % 2 else (0.80, 0.14, 0.15)), fa)
            ctx.set_source(g); ctx.rectangle(x0, 560, w, 820); ctx.fill()
        ctx.set_source_rgba(0.80, 0.14, 0.15, fa); ctx.rectangle(60, 520, 960, 70); ctx.fill()
        ctx.set_source_rgba(*GOLD, fa); ctx.rectangle(60, 584, 960, 8); ctx.fill()
        text("¿Y LOS CUERNOS?", 540, 300, 116, col=GOLD, a=fa)
        text("Se popularizaron con una ópera de 1876", 540, 390, 54, "DM Sans", PARCH, fa * ease((lt - 0.8) / 0.5), bold=True)
        text("«El anillo del nibelungo», de Wagner", 540, 1460, 48, "DM Sans", WHITE, fa * ease((lt - 2.4) / 0.5), bold=True)
        text("El figurinista C. E. Doepler les puso cuernos", 540, 1530, 44, "DM Sans", MINT, fa * ease((lt - 3.4) / 0.5), bold=True, maxw=900)
    elif si == 3:  # línea del tiempo que se desplaza
        text("LA LÍNEA DEL TIEMPO", 540, 300, 104, col=PARCH, a=fa)
        pan = 0.5 * smooth((lt - 1.5) / 1.1) + 0.5 * smooth((lt - 3.9) / 1.1)
        # posiciones en un «mundo» de 2400 px; cámara de 1080
        marks = [(300, "EDAD DEL BRONCE", "cascos con cuernos", "de ceremonia (Veksø, Dinamarca)", True),
                 (1200, "VIKINGOS", "años 793 - 1066", "cascos de hierro, sin cuernos", False),
                 (2100, "1876", "ópera de Wagner", "cuernos de teatro", True)]
        camx = lerp(300, 2100, pan) - 540
        y = 900
        ctx.set_source_rgba(*PARCH, fa); ctx.set_line_width(8)
        ctx.move_to(-camx, y); ctx.line_to(2400 - camx, y); ctx.stroke()
        for k in range(0, 2400, 100):
            ctx.move_to(k - camx, y - 14); ctx.line_to(k - camx, y + 14); ctx.set_line_width(3); ctx.stroke()
        for wx, t1, t2, t3, has_h in marks:
            x = wx - camx
            if x < -400 or x > W + 400: continue
            near = clamp(1 - abs(x - 540) / 520)
            col = RUST if has_h else MINT
            ctx.arc(x, y, 26 + 10 * near, 0, 6.29); ctx.set_source_rgba(*col, fa); ctx.fill()
            hs = 0.42 + 0.12 * near
            if has_h:
                horn(x - 200 * hs, y - 230 - 40 * hs, -1, 1.15 * hs, fa)
                horn(x + 200 * hs, y - 230 - 40 * hs, 1, 1.15 * hs, fa)
            helmet(x, y - 230, hs, fa, guard=0 if has_h else 1)
            text(t1, x, y + 120, 80, col=col, a=fa * (0.4 + 0.6 * near), maxw=700)
            text(t2, x, y + 190, 48, "DM Sans", WHITE, fa * (0.4 + 0.6 * near), bold=True, maxw=700)
            text(t3, x, y + 255, 42, "DM Sans", PARCH, fa * near, bold=True, maxw=760)
        text("Cuernos: siglos antes… y siglos después", 540, 1450, 56, "DM Sans", GOLD, fa * ease((lt - 5.2) / 0.5), bold=True, maxw=900)
    elif si == 4:  # veredicto
        cx, cy = 540, 1000
        horn(cx - 200 * 0.8, cy - 40 * 0.8, -1, 1.15 * 0.8, fa * 0.35)
        horn(cx + 200 * 0.8, cy - 40 * 0.8, 1, 1.15 * 0.8, fa * 0.35)
        helmet(cx, cy, 0.8, fa, guard=1)
        # cuernos tachados
        k = ease((lt - 0.6) / 0.6)
        ctx.set_source_rgba(*RUST, fa); ctx.set_line_width(16); ctx.set_line_cap(1)
        for sx in (-1, 1):
            x0, y0 = cx + sx * 235, cy - 175
            ctx.move_to(x0 - 85, y0 - 85); ctx.line_to(x0 - 85 + 170 * k, y0 - 85 + 170 * k); ctx.stroke()
            k2 = ease((lt - 0.9) / 0.6)
            if k2 > 0: ctx.move_to(x0 + 85, y0 - 85); ctx.line_to(x0 + 85 - 170 * k2, y0 - 85 + 170 * k2); ctx.stroke()
        stamp("MITO", 540, 470, RUST, fa, (lt - 0.2) / 0.5, size=150)
        text("Ningún casco vikingo hallado tiene cuernos", 540, 1330, 52, "DM Sans", WHITE, fa * ease((lt - 1.2) / 0.5), bold=True, maxw=920)
        text("La imagen la popularizó el teatro", 540, 1410, 52, "DM Sans", GOLD, fa * ease((lt - 1.8) / 0.5), bold=True)
    else:  # cierre: pregunta
        sw = math.sin(tm * 1.5) * 0.06
        ctx.save(); ctx.translate(540, 980); ctx.rotate(sw); ctx.translate(-540, -980)
        helmet(540, 980, 0.75, fa, guard=1); ctx.restore()
        text("¿QUÉ OTRO MITO", 540, 380, 120, col=PARCH, a=fa)
        text("DE LA HISTORIA", 540, 510, 120, col=GOLD, a=fa * ease((lt - 0.3) / 0.5))
        text("desmontamos ahora?", 540, 1320, 76, col=MINT, a=fa * ease((lt - 0.8) / 0.5))
        text("Propónlo en los comentarios", 540, 1420, 50, "DM Sans", WHITE, fa * ease((lt - 1.4) / 0.5), bold=True)

    # marca: barra de progreso con forma de remo/runa
    p = tm / DUR
    ctx.set_source_rgba(*PARCH, 0.25); ctx.set_line_width(6); ctx.move_to(110, 1760); ctx.line_to(970, 1760); ctx.stroke()
    ctx.set_source_rgba(*RUST, 0.95); ctx.move_to(110, 1760); ctx.line_to(110 + 860 * p, 1760); ctx.stroke()
    x = 110 + 860 * p
    ctx.move_to(x, 1735); ctx.line_to(x + 16, 1760); ctx.line_to(x, 1785); ctx.line_to(x - 16, 1760); ctx.close_path()
    ctx.set_source_rgba(*GOLD, 1); ctx.fill()
    text("EN 30 SEGUNDOS", 540, 1840, 34, "DM Sans", PARCH, 0.85, bold=True, shadow=False)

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
