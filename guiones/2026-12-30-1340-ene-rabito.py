"""¿De dónde sale el rabito de la Ñ?
Short «En 30 Segundos» · idiomas/palabras · quiz A/B/C con cuenta atrás → mecanismo animado (ANNO → AÑO a mano)
→ metamorfosis de la virgulilla (n pequeña → raya ondulada) → no solo NN (ANNUS, SOMNUS, VINEA) → giro: el mismo
sonido con otras letras en las lenguas vecinas → CTA de una palabra → final en bucle.
Diseño propio: escritorio de nogal de noche a la luz de una vela, pergamino grande, tinta negra, bermellón, lapislázuli
y oro; Ñ gigante que cae sobre el pergamino; pluma que escribe; lupa; sello de lacre como cuenta atrás; fichas que giran.
Datos verificados:
- En la Edad Media los copistas abreviaban la «nn» con una n con una virgulilla encima, para ahorrar tiempo, tinta y
  pergamino; la virgulilla era una n pequeña que con los siglos derivó en una raya (La Nación, «¿Cuál es el origen de la
  letra ñ?», 24-05-2023; escritores.org, «Historia de la Ñ»).
- Alfonso X (s. XIII) fue clave para fijar la ñ como grafía de ese sonido; la adoptaron el castellano y el gallego (La Nación).
- ANNUS → año; SOMNU(S) → sueño; VINEA → viña, vinha (portugués), vinya (catalán), vigna (italiano), vigne (francés):
  el portugués usa nh, el catalán ny, el italiano y el francés gn (La Nación; escritores.org).
Uso: python3 guiones/2026-12-30-1340-ene-rabito.py videos/2026-12-30-ene-rabito.mp4 [t1 t2 … para PNG]
"""
import sys, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.5
OUT = sys.argv[1]
WAV = "/tmp/_ene_rabito.wav"
CX = 487
SR = 44100

# ---------- paleta: nogal de noche + vela + pergamino + bermellón + lapislázuli + oro
NIGHT = (0.10, 0.06, 0.05); WALNUT = (0.24, 0.14, 0.08)
FLAME = (1.0, 0.66, 0.25)
PARCH = (0.95, 0.88, 0.72); PARCH_D = (0.84, 0.73, 0.53)
INK = (0.11, 0.09, 0.13); VERM = (0.84, 0.20, 0.11); LAPIS = (0.14, 0.29, 0.68)
GOLD = (0.96, 0.73, 0.20); LIGHT = (1.0, 0.95, 0.84)

T1, T2, T3, T4, T5 = 6.6, 12.6, 17.6, 23.2, 28.6

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def fade(t, a, b, d=0.35): return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))
def bounce(x):
    x = cl(x)
    if x < 0.6: return (x / 0.6) ** 2
    y = (x - 0.6) / 0.4
    return 1 - 0.16 * math.sin(math.pi * y) * (1 - y)

# =====================================================================  AUDIO
def build_audio():
    n = int(DUR * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    # zanfona: bordón re-la con vibrato lento, filtrado suave
    for f, a in ((73.42, 0.07), (110.0, 0.05), (146.83, 0.03)):
        ph = 2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 5.1 * t)
        saw = sum(np.sin(k * ph) / k for k in range(1, 7))
        out += a * saw * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t))
    # laúd: punteos en re mixolidio a 100 ppm (corchea = 0.3 s)
    scale = [293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 523.25, 587.33]
    patt = [0, 2, 4, 7, 6, 4, 3, 1, 0, 4, 5, 7, 6, 5, 4, 2]
    step = 0.3
    k = 0
    tt = 0.15
    while tt < DUR - 0.4:
        if not (T1 - 0.3 < tt < T1 + 0.6):           # silencio para el «ding» de la respuesta
            f = scale[patt[k % len(patt)]] * (0.5 if (k // 16) % 2 else 1.0)
            i0 = int(tt * SR); L = int(1.1 * SR); i1 = min(n, i0 + L)
            tl = np.arange(i1 - i0) / SR
            env = np.exp(-tl * 5.5) * (1 - np.exp(-tl * 400))
            tone = sum(np.sin(2 * np.pi * f * h * tl) * (0.5 ** (h - 1)) for h in range(1, 6))
            out[i0:i1] += 0.10 * env * tone * (1.0 if k % 2 == 0 else 0.7)
        k += 1; tt += step
    rng = np.random.default_rng(7)
    def add(at, sig):
        i0 = int(at * SR); i1 = min(n, i0 + len(sig)); out[i0:i1] += sig[: i1 - i0]
    # golpe de la Ñ al caer
    tl = np.arange(int(0.5 * SR)) / SR
    add(0.42, 0.55 * np.sin(2 * np.pi * (70 + 60 * np.exp(-tl * 30)) * tl) * np.exp(-tl * 9))
    add(T5 + 0.42, 0.45 * np.sin(2 * np.pi * (70 + 60 * np.exp(-tl * 30)) * tl) * np.exp(-tl * 9))
    # tic de lacre en la cuenta atrás
    for s in range(5):
        tl = np.arange(int(0.08 * SR)) / SR
        add(1.6 + s, 0.25 * np.sin(2 * np.pi * 1500 * tl) * np.exp(-tl * 60))
    # campanilla de la respuesta
    tl = np.arange(int(1.6 * SR)) / SR
    add(T1, 0.22 * (np.sin(2 * np.pi * 1174.7 * tl) + 0.5 * np.sin(2 * np.pi * 1760 * tl)) * np.exp(-tl * 3))
    # rasgueo de pluma (ruido filtrado en ráfagas) mientras se escribe
    def scratch(a, b, amp=0.10):
        L = int((b - a) * SR); nz = rng.standard_normal(L)
        nz = np.convolve(nz, np.ones(6) / 6, mode="same") - np.convolve(nz, np.ones(40) / 40, mode="same")
        tl = np.arange(L) / SR
        env = (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tl)) ** 2
        add(a, amp * nz * env)
    scratch(T1 + 0.2, T1 + 1.0); scratch(T2 + 0.3, T2 + 2.6, 0.07)
    for r in range(3): scratch(T3 + 0.4 + r * 1.6, T3 + 1.0 + r * 1.6, 0.08)
    # fichas que giran (papel)
    for j in range(5):
        L = int(0.12 * SR); nz = rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 30)
        add(T4 + 0.6 + j * 0.65, 0.12 * nz)
    fadeo = np.clip((DUR - t) / 0.6, 0, 1); fadei = np.clip(t / 0.05, 0, 1)
    out *= fadeo * fadei
    out = np.tanh(out * 1.4) * 0.8
    w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()

# =====================================================================  DIBUJO
def text(ctx, s, x, y, size, font="Anton", col=INK, a=1.0, bold=False, maxw=800, anchor="c"):
    ctx.select_font_face(font, 0, 1 if bold else 0); ctx.set_font_size(size)
    ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 18:
        size -= 2; ctx.set_font_size(size); ex = ctx.text_extents(s)
    if anchor == "c": x0 = x - ex[4] / 2 - ex[0]
    elif anchor == "l": x0 = x - ex[0]
    else: x0 = x - ex[4] - ex[0]
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s)
    return ex

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def background(ctx, t):
    ctx.set_source_rgb(*NIGHT); ctx.paint()
    # vetas del nogal
    ctx.set_line_width(3)
    for i in range(16):
        y0 = 120 * i + 30
        ctx.move_to(0, y0)
        for x in range(0, W + 60, 60):
            ctx.line_to(x, y0 + 14 * math.sin(x / 170 + i * 1.3) + 6 * math.sin(x / 47 + i))
        ctx.set_source_rgba(*WALNUT, 0.55); ctx.stroke()
    # luz de vela (parpadeo lento, sin destellos)
    fl = 0.85 + 0.08 * math.sin(t * 5.3) + 0.05 * math.sin(t * 8.1 + 1)
    rg = cairo.RadialGradient(880, 260, 0, 880, 260, 1300)
    rg.add_color_stop_rgba(0, *FLAME, 0.38 * fl); rg.add_color_stop_rgba(1, *FLAME, 0)
    ctx.set_source(rg); ctx.paint()
    # vela en la esquina (fuera del texto importante)
    ctx.set_source_rgb(0.93, 0.88, 0.76); ctx.rectangle(930, 170, 70, 230); ctx.fill()
    ctx.set_source_rgba(0.75, 0.68, 0.55, 1); ctx.rectangle(988, 170, 12, 230); ctx.fill()
    fx = 965 + 4 * math.sin(t * 3.7)
    ctx.move_to(965, 170); ctx.curve_to(935, 150, 950, 115, fx, 95); ctx.curve_to(980, 115, 995, 150, 965, 170)
    ctx.set_source_rgba(1.0, 0.80, 0.35, 0.95); ctx.fill()
    ctx.move_to(965, 165); ctx.curve_to(952, 150, 958, 132, fx, 122); ctx.curve_to(972, 132, 978, 150, 965, 165)
    ctx.set_source_rgba(1.0, 0.97, 0.80, 1); ctx.fill()

def parchment(ctx, x, y, w, h):
    ctx.save()
    ctx.move_to(x + 10, y)
    for i in range(1, 11): ctx.line_to(x + w * i / 10, y + 6 * math.sin(i * 2.1))
    for i in range(1, 11): ctx.line_to(x + w + 5 * math.sin(i * 1.7), y + h * i / 10)
    for i in range(9, -1, -1): ctx.line_to(x + w * i / 10, y + h + 6 * math.sin(i * 1.3))
    for i in range(9, 0, -1): ctx.line_to(x + 5 * math.sin(i * 2.6), y + h * i / 10)
    ctx.close_path()
    g = cairo.RadialGradient(x + w / 2, y + h / 2, 50, x + w / 2, y + h / 2, max(w, h) * 0.75)
    g.add_color_stop_rgb(0, *PARCH); g.add_color_stop_rgb(1, *PARCH_D)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(0.45, 0.30, 0.15, 0.5); ctx.set_line_width(3); ctx.stroke()
    # renglones pautados muy tenues
    ctx.set_line_width(1.5)
    for yy in range(int(y + 60), int(y + h - 30), 64):
        ctx.move_to(x + 40, yy); ctx.line_to(x + w - 40, yy)
    ctx.set_source_rgba(0.55, 0.40, 0.25, 0.16); ctx.stroke()
    ctx.restore()

def n_shape(s):
    """Puntos de una n minúscula (pierna, arco, pierna) a lo largo de s∈[0,1], en un cuadro 0..1 × 0..1."""
    if s < 0.25: u = s / 0.25; return (0.0, 1.0 - u)                # pierna izquierda sube
    if s < 0.75:
        u = (s - 0.25) / 0.5; ang = math.pi - math.pi * u            # arco
        return (0.5 + 0.5 * math.cos(ang), 0.45 - 0.45 * math.sin(ang) + 0.0)
    u = (s - 0.75) / 0.25; return (1.0, 0.45 + 0.55 * u)            # pierna derecha baja

def wave_shape(s):
    return (s, 0.5 - 0.42 * math.sin(2 * math.pi * s))

def tilde(ctx, cx, cy, w, h, morph, col, lw, a=1.0, wiggle=0.0):
    """Virgulilla: morph=0 → n pequeña; morph=1 → raya ondulada."""
    pts = []
    for i in range(61):
        s = i / 60
        nx, ny = n_shape(s); wx, wy = wave_shape(s)
        # en la n, el cuadro es más estrecho y más alto
        nx = 0.2 + 0.6 * nx; ny = -0.4 + 1.6 * ny
        x = nx + (wx - nx) * morph; y = ny + (wy - ny) * morph
        y += wiggle * 0.25 * math.sin(2 * math.pi * s * 2)
        pts.append((cx - w / 2 + x * w, cy - h / 2 + y * h))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(lw); ctx.stroke()

def big_enye(ctx, cx, base_y, size, col, a=1.0, morph=1.0, wiggle=0.0, tcol=None):
    ctx.select_font_face("Anton"); ctx.set_font_size(size)
    ex = ctx.text_extents("N")
    ctx.move_to(cx - ex[4] / 2 - ex[0], base_y); ctx.set_source_rgba(*col, a); ctx.show_text("N")
    top = base_y + ex[1]
    tilde(ctx, cx, top - size * 0.13, ex[4] * 0.9, size * 0.12, morph, tcol or col, size * 0.055, a, wiggle)
    return ex

def quill(ctx, x, y, ang=-0.9, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.move_to(0, 0); ctx.line_to(14, -30); ctx.line_to(-14, -30); ctx.close_path()
    ctx.set_source_rgba(*INK, a); ctx.fill()
    ctx.move_to(0, -28); ctx.curve_to(60, -120, 40, -260, 8, -340); ctx.curve_to(-50, -250, -55, -120, 0, -28)
    ctx.set_source_rgba(0.97, 0.95, 0.90, a); ctx.fill_preserve()
    ctx.set_source_rgba(0.5, 0.45, 0.4, a); ctx.set_line_width(2); ctx.stroke()
    ctx.move_to(0, -30); ctx.line_to(6, -330); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def seal(ctx, x, y, r, label, a=1.0):
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(r, 0)
    for i in range(1, 25):
        ang = 2 * math.pi * i / 24; rr = r * (1 + 0.06 * math.sin(i * 2.3))
        ctx.line_to(rr * math.cos(ang), rr * math.sin(ang))
    ctx.close_path(); ctx.set_source_rgba(*VERM, a); ctx.fill()
    ctx.arc(0, 0, r * 0.72, 0, 2 * math.pi); ctx.set_source_rgba(0.6, 0.10, 0.05, a * 0.7); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    text(ctx, label, x, y + r * 0.36, r * 1.0, col=LIGHT, a=a)

def option(ctx, x, y, w, letter, label, hi, a, dim=0.0, ok=False):
    h = 96
    ctx.save()
    rrect(ctx, x, y, w, h, 18)
    ctx.set_source_rgba(*(GOLD if ok else PARCH), a * (1 - 0.55 * dim)); ctx.fill_preserve()
    ctx.set_source_rgba(*(VERM if hi > 0 else INK), a * (0.35 + 0.65 * hi) * (1 - 0.6 * dim))
    ctx.set_line_width(4 + 4 * hi); ctx.stroke()
    ctx.arc(x + 52, y + h / 2, 32, 0, 2 * math.pi); ctx.set_source_rgba(*(LAPIS if not ok else INK), a * (1 - 0.6 * dim)); ctx.fill()
    ctx.restore()
    text(ctx, letter, x + 52, y + h / 2 + 18, 50, col=LIGHT, a=a * (1 - 0.6 * dim))
    text(ctx, label, x + 104, y + h / 2 + 15, 44, "DM Sans", INK, a * (1 - 0.6 * dim), bold=True, maxw=w - 130, anchor="l")

def title(ctx, t, a=1.0):
    text(ctx, "¿DE DÓNDE SALE", CX, 300, 104, col=LIGHT, a=a)
    text(ctx, "EL RABITO DE LA Ñ?", CX, 418, 104, col=GOLD, a=a)

OPTS = [("A", "UN ACENTO TORCIDO"), ("B", "UNA N PEQUEÑA"), ("C", "UNA OLA DE ADORNO")]

def frame(ctx, t):
    background(ctx, t)
    # ---------------------------------------------------------------- 0) gancho + quiz
    if t < T1 + 0.4:
        a_out = 1 - ease((t - T1) / 0.4)
        title(ctx, t, a_out)
        parchment(ctx, 85, 470, 820, 1010)
        # Ñ gigante que cae y rebota (0–0.6 s), luego encoge hacia arriba y la lupa la examina
        fall = bounce(t / 0.6)
        size = 380
        base = 640 + (955 - 640) * fall
        wig = math.sin(t * 9) * math.exp(-max(0, t - 0.6) * 1.2) * 1.6 + 0.35 * math.sin(t * 2.2) * cl(t - 3)
        squash = 1 + 0.10 * math.exp(-max(0, t - 0.6) * 6) * (1 if t > 0.55 else 0)
        ctx.save(); ctx.rectangle(85, 478, 820, 1000); ctx.clip()
        ctx.translate(CX, base); ctx.scale(squash, 1 / squash); ctx.translate(-CX, -base)
        big_enye(ctx, CX, base, size, INK, a_out, morph=1.0, wiggle=wig, tcol=VERM)
        ctx.restore()
        # sombra del golpe
        if t > 0.5 and t < 1.6:
            k = 1 - ease((t - 0.5) / 1.1)
            for j in range(6):
                ang = math.pi * (0.1 + 0.16 * j); r0 = 230 + 120 * (1 - k)
                ctx.move_to(CX + r0 * math.cos(ang) * (1 if j % 2 else -1), 960)
                ctx.line_to(CX + (r0 + 50) * math.cos(ang) * (1 if j % 2 else -1), 960 - 30 * math.sin(ang))
            ctx.set_source_rgba(*INK, 0.5 * k); ctx.set_line_width(6); ctx.stroke()
        # lupa sobre la virgulilla (desde 3 s)
        if t > 3.2:
            la = ease((t - 3.2) / 0.5) * a_out
            lx = CX + 40 * math.sin(t * 1.6); ly = 640 + 10 * math.cos(t * 2.1)
            ctx.arc(lx, ly, 95, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.12 * la); ctx.fill_preserve()
            ctx.set_source_rgba(*WALNUT, la); ctx.set_line_width(14); ctx.stroke()
            ctx.move_to(lx + 68, ly + 68); ctx.line_to(lx + 150, ly + 150); ctx.set_line_width(26); ctx.stroke()
            text(ctx, "?", lx + 150, ly - 40, 90, col=VERM, a=la)
        # opciones legibles desde el primer fotograma; el foco las recorre por igual
        for i, (L, lab) in enumerate(OPTS):
            yy = 1010 + i * 118
            hi = 0.0
            if 1.5 <= t < T1:
                ph = ((t - 1.5) / 0.8) % 3
                hi = fade(ph, i, i + 1, 0.2)
            dim = ease((t - T1) / 0.25) if i != 1 else 0
            option(ctx, 120, yy, 750, L, lab, hi, a_out, dim, ok=(t >= T1 and i == 1))
        # cuenta atrás con sello de lacre (escena en marcha)
        if 1.5 <= t < T1:
            n = 5 - int(t - 1.5)
            p = (t - 1.5) % 1
            seal(ctx, 800, 1385, 52 * (1 + 0.12 * (1 - ease(p / 0.3))), str(max(1, n)))
        if 4.2 <= t < T1:
            text(ctx, "¿TÚ QUÉ DICES?", 380, 1440, 56, col=VERM, a=fade(t, 4.2, T1, 0.3))
        if t < 1.5:
            text(ctx, "A, B o C", 800, 1440, 52, "DM Sans", INK, 0.8, bold=True, maxw=200)
    # ---------------------------------------------------------------- 1) respuesta + mecanismo ANNO → AÑO
    if T1 <= t < T2 + 0.4:
        a = ease((t - T1) / 0.35) * (1 - ease((t - T2) / 0.4))
        text(ctx, "B · UNA N PEQUEÑA", CX, 300, 100, col=GOLD, a=a)
        text(ctx, "que se puso encima", CX, 380, 54, "DM Sans", LIGHT, a, bold=True)
        parchment(ctx, 85, 450, 820, 1030)
        # escribir ANNO
        word = "ANNO"; size = 250
        ctx.select_font_face("Anton"); ctx.set_font_size(size)
        widths = [ctx.text_extents(c)[4] for c in word]; gap = 18
        total = sum(widths) + gap * 3
        x0 = CX - total / 2
        xs = []; xx = x0
        for wdt in widths: xs.append(xx); xx += wdt + gap
        base = 920
        wr = (t - T1 - 0.2) / 0.8                       # cuánto se ha escrito
        lift = eio((t - (T1 + 1.6)) / 1.3)              # la segunda N sube y encoge
        close = eio((t - (T1 + 2.9)) / 0.8)             # la O se acerca
        # posiciones finales: A, N, (n arriba), O
        fx = {0: xs[0] + (widths[2] + gap) / 2 * close, 1: xs[1] + (widths[2] + gap) / 2 * close, 3: xs[3] - (widths[2] + gap) / 2 * close}
        for i, c in enumerate(word):
            vis = cl(wr * 4 - i)
            if vis <= 0: continue
            if i == 2:
                # n pequeña: escala de 1 → 0.32 y sube por encima de la primera N
                sc = 1 - 0.68 * lift
                cxn = xs[2] + widths[2] / 2
                tx = cxn + ((fx[1] + widths[1] / 2) - cxn) * lift
                ty = base - 200 * lift
                ctx.save(); ctx.translate(tx, ty); ctx.scale(sc, sc)
                ctx.set_font_size(size); e = ctx.text_extents("N")
                ctx.move_to(-e[4] / 2 - e[0], 0)
                ctx.set_source_rgba(*(VERM if lift > 0 else INK), a * vis); ctx.show_text("N"); ctx.restore()
            else:
                ctx.set_font_size(size); ctx.move_to(fx[i], base)
                ctx.set_source_rgba(*INK, a * vis); ctx.show_text(c)
        # pluma que acompaña la escritura
        if wr < 1.3:
            qx = x0 + total * cl(wr) + 20; qy = base - 60 + 25 * math.sin(t * 22)
            quill(ctx, qx, qy, -0.5, a * (1 - ease((wr - 1.0) / 0.3)))
        # resultado
        ra = ease((t - (T1 + 3.6)) / 0.4) * a
        text(ctx, "NN  →  Ñ", CX, 1080, 110, col=VERM, a=ra)
        ca = ease((t - (T1 + 0.9)) / 0.4) * a
        text(ctx, "Los copistas medievales", CX, 1200, 52, "DM Sans", INK, ca, bold=True)
        text(ctx, "abreviaban la «nn» así", CX, 1266, 52, "DM Sans", INK, ca, bold=True)
        ca2 = ease((t - (T1 + 2.4)) / 0.4) * a
        text(ctx, "para ahorrar pergamino y tinta", CX, 1360, 50, "DM Sans", LAPIS, ca2, bold=True)
    # ---------------------------------------------------------------- 2) metamorfosis de la virgulilla
    if T2 <= t < T3 + 0.4:
        a = ease((t - T2) / 0.35) * (1 - ease((t - T3) / 0.4))
        text(ctx, "LA n SE FUE APLANANDO", CX, 300, 92, col=LIGHT, a=a)
        parchment(ctx, 85, 420, 820, 1060)
        m = eio((t - (T2 + 0.6)) / 3.0)
        big_enye(ctx, CX, 1010, 380, INK, a, morph=m, tcol=VERM)
        # línea del tiempo
        y = 1180
        ctx.move_to(150, y); ctx.line_to(830, y); ctx.set_source_rgba(*INK, 0.5 * a); ctx.set_line_width(5); ctx.stroke()
        stages = [(0.0, "n pequeña"), (0.35, "se aplana"), (0.7, "se curva"), (1.0, "~")]
        for k, (mm, lab) in enumerate(stages):
            px = 210 + 560 * mm
            on = m >= mm - 0.02
            ctx.arc(px, y, 16 if on else 10, 0, 2 * math.pi)
            ctx.set_source_rgba(*(VERM if on else PARCH_D), a); ctx.fill()
            tilde(ctx, px, y - 70, 70, 24, mm, INK, 6, a * (1 if on else 0.35))
            text(ctx, lab, px, y + 60, 34, "DM Sans", INK, a * (1 if on else 0.4), bold=True, maxw=170)
        mk = 210 + 560 * m
        ctx.move_to(mk, y - 30); ctx.line_to(mk - 14, y - 52); ctx.line_to(mk + 14, y - 52); ctx.close_path()
        ctx.set_source_rgba(*LAPIS, a); ctx.fill()
        text(ctx, "Edad Media", 150, 1300, 34, "DM Sans", LAPIS, a, bold=True, anchor="l", maxw=300)
        text(ctx, "siglo XIII", 810, 1300, 34, "DM Sans", LAPIS, a, bold=True, anchor="r", maxw=300)
        fa = ease((t - (T2 + 3.0)) / 0.5) * a
        text(ctx, "Alfonso X la fijó para ese sonido", CX, 1395, 46, "DM Sans", INK, fa, bold=True)
    # ---------------------------------------------------------------- 3) no solo viene de NN
    if T3 <= t < T4 + 0.4:
        a = ease((t - T3) / 0.35) * (1 - ease((t - T4) / 0.4))
        text(ctx, "Y NO SOLO DE «NN»", CX, 300, 100, col=LIGHT, a=a)
        text(ctx, "del latín al español", CX, 380, 52, "DM Sans", GOLD, a, bold=True)
        parchment(ctx, 85, 450, 820, 1030)
        rows = [("AN", "NU", "S", "AÑO", "NN"), ("SO", "MN", "US", "SUEÑO", "MN"), ("VI", "NE", "A", "VIÑA", "NE")]
        for r, (p1, mid, p2, res, key) in enumerate(rows):
            t0 = T3 + 0.3 + r * 1.6
            ra = ease((t - t0) / 0.4) * a
            if ra <= 0: continue
            y = 650 + r * 270
            # palabra latina: la pieza clave en bermellón
            if key == "NN": parts = [("A", INK), ("NN", VERM), ("US", INK)]
            elif key == "MN": parts = [("SO", INK), ("MN", VERM), ("US", INK)]
            else: parts = [("VI", INK), ("NE", VERM), ("A", INK)]
            ctx.select_font_face("Anton"); ctx.set_font_size(96)
            wsum = sum(ctx.text_extents(s)[4] + 4 for s, _ in parts)
            xx = 285 - wsum / 2
            for s, c in parts:
                ctx.move_to(xx, y); ctx.set_source_rgba(*c, ra); ctx.show_text(s); xx += ctx.text_extents(s)[4] + 4
            text(ctx, "latín", 285, y + 46, 30, "DM Sans", LAPIS, ra, bold=True)
            # flecha que se dibuja
            ar = eio((t - t0 - 0.4) / 0.5)
            ax0, ax1 = 470, 470 + 90 * ar
            ctx.move_to(ax0, y - 34); ctx.line_to(ax1, y - 34); ctx.set_source_rgba(*INK, ra); ctx.set_line_width(7); ctx.stroke()
            if ar > 0.9:
                ctx.move_to(ax1 + 12, y - 34); ctx.line_to(ax1 - 12, y - 50); ctx.line_to(ax1 - 12, y - 18); ctx.close_path(); ctx.fill()
            rb = ease((t - t0 - 0.8) / 0.4) * a
            if rb > 0:
                ctx.save(); sc = 0.8 + 0.2 * rb
                ctx.translate(740, y - 34); ctx.scale(sc, sc); ctx.translate(-740, -(y - 34))
                # resultado con la Ñ dibujada a mano (N + virgulilla bermellón)
                ctx.select_font_face("Anton"); ctx.set_font_size(100)
                pre, post = res.split("Ñ")
                wp = ctx.text_extents(pre)[4] if pre else 0
                wn = ctx.text_extents("N")[4]; wq = ctx.text_extents(post)[4]
                tot = wp + wn + wq + 8
                xx = 740 - tot / 2
                ctx.move_to(xx, y + 4); ctx.set_source_rgba(*INK, rb); ctx.show_text(pre)
                big_enye(ctx, xx + wp + 4 + wn / 2, y + 4, 100, INK, rb, 1.0, tcol=VERM)
                ctx.move_to(xx + wp + wn + 8, y + 4); ctx.set_source_rgba(*INK, rb); ctx.show_text(post)
                ctx.restore()
        fa = ease((t - (T3 + 4.6)) / 0.4) * a
        text(ctx, "NN, MN, NE… → un solo sonido: Ñ", CX, 1400, 44, "DM Sans", VERM, fa, bold=True)
    # ---------------------------------------------------------------- 4) giro: el mismo sonido con otras letras
    if T4 <= t < T5 + 0.4:
        a = ease((t - T4) / 0.35) * (1 - ease((t - T5) / 0.4))
        text(ctx, "GIRO: SUS VECINOS", CX, 300, 100, col=GOLD, a=a)
        text(ctx, "dicen lo mismo con dos letras", CX, 380, 50, "DM Sans", LIGHT, a, bold=True)
        parchment(ctx, 85, 450, 820, 1030)
        tiles = [("VI", "Ñ", "A", "español", True), ("VI", "NH", "A", "portugués", False),
                 ("VI", "NY", "A", "catalán", False), ("VI", "GN", "A", "italiano", False),
                 ("VI", "GN", "E", "francés", False)]
        for j, (p1, mid, p2, lang, ours) in enumerate(tiles):
            t0 = T4 + 0.5 + j * 0.65
            fl = eio((t - t0) / 0.45)
            if t < t0: continue
            y = 520 + j * 170
            sx = abs(math.cos(math.pi * (1 - fl) / 2)) if fl < 1 else 1
            ctx.save(); ctx.translate(CX, y + 70); ctx.scale(max(0.02, sx), 1); ctx.translate(-CX, -(y + 70))
            rrect(ctx, 140, y, 700, 140, 20)
            ctx.set_source_rgba(*(GOLD if ours else LIGHT), a); ctx.fill_preserve()
            ctx.set_source_rgba(*(VERM if ours else INK), a * 0.6); ctx.set_line_width(4); ctx.stroke()
            ctx.select_font_face("Anton"); ctx.set_font_size(96)
            xx = 180
            for s, c in ((p1, INK), (mid, VERM), (p2, INK)):
                if s == "Ñ":
                    wn = ctx.text_extents("N")[4]
                    big_enye(ctx, xx + wn / 2, y + 108, 96, INK, a, 1.0, tcol=VERM); xx += wn + 4
                    ctx.select_font_face("Anton"); ctx.set_font_size(96)
                else:
                    ctx.move_to(xx, y + 108); ctx.set_source_rgba(*c, a); ctx.show_text(s); xx += ctx.text_extents(s)[4] + 4
            text(ctx, lang, 810, y + 88, 46, "DM Sans", LAPIS if not ours else INK, a, bold=True, anchor="r", maxw=330)
            ctx.restore()
        fa = ease((t - (T4 + 4.0)) / 0.4) * a
        text(ctx, "La Ñ la eligieron el castellano y el gallego", CX, 1420, 40, "DM Sans", INK, fa, bold=True, maxw=780)
    # ---------------------------------------------------------------- 5) CTA + vuelta al principio
    if t >= T5:
        a = ease((t - T5) / 0.35)
        title(ctx, t, a)
        parchment(ctx, 85, 470, 820, 1010)
        fall = bounce((t - T5) / 0.6)
        base = 640 + (955 - 640) * fall
        wig = math.sin(t * 9) * math.exp(-max(0, t - T5 - 0.6) * 1.2) * 1.6
        ctx.save(); ctx.rectangle(85, 478, 820, 1000); ctx.clip()
        big_enye(ctx, CX, base, 380, INK, 1.0, morph=1.0, wiggle=wig, tcol=VERM)
        ctx.restore()
        ca = ease((t - (T5 + 0.7)) / 0.4)
        rrect(ctx, 120, 1060, 750, 300, 26); ctx.set_source_rgba(*INK, 0.92 * ca); ctx.fill()
        text(ctx, "ESCRIBE TU PALABRA", CX, 1160, 78, col=LIGHT, a=ca)
        text(ctx, "FAVORITA CON Ñ", CX, 1260, 78, col=GOLD, a=ca)
        text(ctx, "una sola palabra, en comentarios", CX, 1325, 38, "DM Sans", PARCH, ca, bold=True)

def main():
    shots = [float(x) for x in sys.argv[2:]]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if shots:
        for s in shots:
            ctx.save(); frame(ctx, s); ctx.restore()
            surf.write_to_png(f"{OUT}_{s:05.2f}.png")
        return
    build_audio()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
        stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ctx.save(); frame(ctx, i / FPS); ctx.restore()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    main()
