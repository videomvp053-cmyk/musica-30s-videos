"""En 30 Segundos — ¿Qué acelera más: un deportivo o la lengua de un camaleón? (animales, A vs B + mecanismo por dentro)
Programa propio: fondo de asfalto gris carbón con bordillos de circuito (primer vídeo con esta paleta), dos carriles
de carrera: un deportivo genérico naranja y un camaleón lima en una rama; semáforo de salida con cuenta atrás;
carrera 0 -> 97 km/h con cronómetros (lengua 0,01 s frente a 1,74 s); corte anatómico de la «catapulta»
(hueso entogloso, muelles de colágeno helicoidales que se estiran, músculo acelerador que aprieta, suelta);
cifra 264 g con regla que mide la lengua (2,5 veces el cuerpo); lupa sobre la punta pegajosa con un grillo y
gotas espesas; cierre que vuelve al principio con dos botones COCHE / LENGUA.
Música original: synth de carreras en Mi menor a 124 ppm (bajo en corcheas, bombo, charles, acordes), pitidos de
salida, «zip» de la lengua, motor que sube y muelle que suena al soltarse.
Uso: python3 este.py salida.mp4   |   FDIR=dir python3 este.py --frames 1 5 9 ...
Fuentes: Brown University (4-1-2016, Anderson, Scientific Reports): Rhampholeon spinosus, unos 5 cm, aceleración
máxima 264 g, «de 0 a 60 mph (97 km/h) en una centésima de segundo», lengua de 2,5 veces su cuerpo, 14.040 W/kg,
la mayor aceleración y potencia por kilo de músculo de reptiles, aves y mamíferos; energía precargada en tejidos
elásticos (catapulta). De Groot y van Leeuwen (2004) Proc. R. Soc. B: vainas de colágeno helicoidal alrededor del
proceso entogloso que el músculo acelerador estira y que se liberan al deslizarse por la punta del hueso.
Brau et al. (2016) Nature Physics / ScienceDaily: moco de la punta 400 veces más viscoso que la saliva humana;
presas de hasta el 30 % de su peso. Rimac Nevera: récord de coche de serie 0-60 mph en 1,74 s (Yahoo Autos / Motor1).
"""
import sys, os, math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
CX = 488                       # centro de la zona segura (75..900)
ASF0 = (0.16, 0.17, 0.19); ASF1 = (0.10, 0.10, 0.12)
LIME = (0.62, 0.90, 0.20); LIME_D = (0.30, 0.58, 0.12); LIME_L = (0.85, 0.98, 0.55)
ORANGE = (1.0, 0.50, 0.12); ORANGE_D = (0.72, 0.28, 0.05)
MAGENTA = (1.0, 0.27, 0.55); PINK = (0.98, 0.55, 0.66); PINK_D = (0.78, 0.30, 0.45)
BONE = (0.96, 0.92, 0.80); BONE_D = (0.75, 0.68, 0.52)
WHITE = (1, 1, 1); GREY = (0.62, 0.63, 0.66); DARK = (0.06, 0.06, 0.07)
YEL = (1.0, 0.86, 0.20); BROWN = (0.50, 0.33, 0.18); BROWN_D = (0.32, 0.20, 0.10)
RED = (0.95, 0.20, 0.18); GREEN_L = (0.25, 0.95, 0.40)

ESC = [(0.0, 5.4), (5.4, 11.6), (11.6, 19.8), (19.8, 24.6), (24.6, 29.4), (29.4, 33.6)]
DUR = ESC[-1][1]
GO = 5.9          # salida de la carrera
CAR_T = 1.74      # s que tarda el coche en llegar a 97 km/h

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def fade(tm, a, b, f=0.35): return ease((tm - a) / f) * (1 - ease((tm - (b - f)) / f))

# ------------------------------------------------------------------ texto
def font(ctx, name, size, bold=False):
    ctx.select_font_face(name, 0, 1 if bold else 0); ctx.set_font_size(size)
def text(ctx, s, x, y, size, name, col, a=1.0, align="c", maxw=800, bold=False):
    font(ctx, name, size, bold); ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 3; ctx.set_font_size(size); ex = ctx.text_extents(s)
    if align == "c": x0 = x - ex[4] / 2 - ex[0]
    elif align == "r": x0 = x - ex[4] - ex[0]
    else: x0 = x - ex[0]
    ctx.move_to(x0, y); ctx.set_source_rgba(*col, a); ctx.show_text(s)
    return ex[4]
def outlined(ctx, s, x, y, size, col, a=1.0, maxw=800, lw=10, name="Anton"):
    font(ctx, name, size); ex = ctx.text_extents(s)
    while ex[4] > maxw and size > 20:
        size -= 3; ctx.set_font_size(size); ex = ctx.text_extents(s)
    ctx.move_to(x - ex[4] / 2 - ex[0], y); ctx.text_path(s)
    ctx.set_source_rgba(*DARK, a); ctx.set_line_width(lw); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill()
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path()
def pill(ctx, s, x, y, size, bg, fg, a=1.0, name="Anton"):
    font(ctx, name, size); ex = ctx.text_extents(s); w = ex[4] + size * 0.9; h = size * 1.45
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2); ctx.set_source_rgba(*bg, a); ctx.fill()
    ctx.move_to(x - ex[4] / 2 - ex[0], y + size * 0.36); ctx.set_source_rgba(*fg, a); ctx.show_text(s)

# ------------------------------------------------------------------ fondo: asfalto con grano y bordillos
rng = np.random.default_rng(27)
GRAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3), rng.uniform(0.03, 0.09)) for _ in range(700)]
def fondo(ctx, tm):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *ASF0); g.add_color_stop_rgb(1, *ASF1)
    ctx.set_source(g); ctx.paint()
    for x, y, r, a in GRAIN:
        ctx.set_source_rgba(1, 1, 1, a); ctx.rectangle(x, y, r, r); ctx.fill()
    # bordillos rojo/blanco arriba y abajo, deslizándose despacio
    off = (tm * 40) % 120
    for yb in (120, 1580):
        for k in range(-1, 11):
            x = k * 120 - off
            ctx.set_source_rgb(*(RED if k % 2 == 0 else (0.92, 0.92, 0.92)))
            ctx.move_to(x, yb); ctx.line_to(x + 120, yb); ctx.line_to(x + 100, yb + 26); ctx.line_to(x - 20, yb + 26); ctx.close_path(); ctx.fill()

# ------------------------------------------------------------------ dibujos
def car(ctx, x, y, s, wheel_ang, a=1.0, blur=0.0):
    """Deportivo genérico de perfil, mirando a la derecha. (x,y)= centro de la base."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if blur > 0:
        for k in range(1, 5):
            ctx.set_source_rgba(*ORANGE, 0.10 * a * blur); ctx.set_line_width(6)
            ctx.move_to(-150 - k * 40, -60 + k * 8); ctx.line_to(-110 - k * 40 - 90 * blur, -60 + k * 8); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.save(); ctx.scale(1, 0.18); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # carrocería
    ctx.move_to(-165, -18); ctx.line_to(-170, -55); ctx.line_to(-150, -70); ctx.line_to(-60, -78)
    ctx.curve_to(-30, -118, 40, -122, 70, -86); ctx.line_to(150, -66); ctx.curve_to(172, -60, 176, -40, 168, -18); ctx.close_path()
    g = cairo.LinearGradient(0, -120, 0, -18); g.add_color_stop_rgba(0, 1, 0.66, 0.30, a); g.add_color_stop_rgba(1, *ORANGE_D, a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*DARK, a); ctx.set_line_width(5); ctx.stroke()
    # cristal
    ctx.move_to(-48, -80); ctx.curve_to(-24, -110, 34, -112, 58, -86); ctx.close_path()
    ctx.set_source_rgba(0.55, 0.80, 0.95, a); ctx.fill_preserve(); ctx.set_source_rgba(*DARK, a); ctx.set_line_width(4); ctx.stroke()
    # franja y alerón
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.rectangle(-150, -52, 300, 8); ctx.fill()
    ctx.set_source_rgba(*DARK, a); ctx.rectangle(-172, -82, 34, 8); ctx.fill(); ctx.rectangle(-160, -76, 6, 10); ctx.fill()
    ctx.set_source_rgba(1, 0.95, 0.6, a); ctx.arc(160, -50, 7, 0, 2 * math.pi); ctx.fill()
    for wx in (-100, 105):
        ctx.set_source_rgba(*DARK, a); ctx.arc(wx, -18, 34, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.75, 0.76, 0.80, a); ctx.arc(wx, -18, 18, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*DARK, a); ctx.set_line_width(4)
        for k in range(5):
            an = wheel_ang + k * 2 * math.pi / 5
            ctx.move_to(wx, -18); ctx.line_to(wx + 17 * math.cos(an), -18 + 17 * math.sin(an)); ctx.stroke()
    ctx.restore()

def branch(ctx, x0, x1, y, a=1.0):
    ctx.set_source_rgba(*BROWN, a); ctx.set_line_width(26); ctx.set_line_cap(1)
    ctx.move_to(x0, y + 6); ctx.curve_to(x0 + (x1 - x0) * 0.3, y - 6, x0 + (x1 - x0) * 0.6, y + 10, x1, y); ctx.stroke()
    ctx.set_source_rgba(*BROWN_D, a); ctx.set_line_width(4)
    ctx.move_to(x0 + 20, y + 4); ctx.curve_to(x0 + (x1 - x0) * 0.3, y - 4, x0 + (x1 - x0) * 0.6, y + 8, x1 - 10, y + 2); ctx.stroke()
    ctx.set_line_cap(0)
    # hojas
    for lx, ang in ((x0 + 40, -0.9), (x1 - 30, -2.2), (x0 + (x1 - x0) * 0.55, 0.9)):
        ctx.save(); ctx.translate(lx, y); ctx.rotate(ang)
        ctx.move_to(0, 0); ctx.curve_to(20, -22, 60, -22, 80, 0); ctx.curve_to(60, 22, 20, 22, 0, 0)
        ctx.set_source_rgba(0.20, 0.55, 0.25, a); ctx.fill(); ctx.restore()

def chameleon(ctx, x, y, s, a=1.0, eye=0.0, mouth_open=0.0):
    """Camaleón sobre rama, mirando a la derecha. (x,y)= punto de apoyo central. Devuelve la boca en coords absolutas."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # cola enroscada
    ctx.set_line_cap(1); ctx.set_source_rgba(*LIME_D, a); ctx.set_line_width(22)
    ctx.move_to(-70, -60); ctx.curve_to(-130, -50, -170, -10, -160, 30)
    ctx.stroke()
    ctx.set_line_width(14); ctx.new_sub_path()
    for k in range(60):
        th = k / 59 * 4.2
        r = 34 * (1 - k / 75)
        px, py = -130 - r * math.cos(th), 30 + r * math.sin(th) - 0 * k
        (ctx.move_to if k == 0 else ctx.line_to)(px - 30 + 30, py)
    ctx.stroke()
    # patas
    ctx.set_line_width(14); ctx.set_source_rgba(*LIME_D, a)
    for px in (-55, 45):
        ctx.move_to(px, -40); ctx.line_to(px + 8, -4); ctx.stroke()
        ctx.arc(px + 2, -2, 9, 0, 2 * math.pi); ctx.fill(); ctx.arc(px + 18, -2, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_cap(0)
    # cuerpo
    ctx.move_to(-95, -62); ctx.curve_to(-80, -140, 40, -150, 80, -100); ctx.curve_to(100, -78, 90, -40, 60, -34)
    ctx.curve_to(10, -26, -60, -26, -95, -62); ctx.close_path()
    g = cairo.LinearGradient(0, -150, 0, -30); g.add_color_stop_rgba(0, *LIME_L, a); g.add_color_stop_rgba(1, *LIME, a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*DARK, a); ctx.set_line_width(4); ctx.stroke()
    # franjas y cresta
    ctx.set_source_rgba(*LIME_D, 0.7 * a); ctx.set_line_width(7)
    for k in range(4):
        bx = -60 + k * 34
        ctx.move_to(bx, -120 + abs(k - 1.5) * 6); ctx.curve_to(bx + 6, -95, bx - 2, -70, bx + 4, -40); ctx.stroke()
    ctx.set_source_rgba(*LIME_D, a)
    for k in range(9):
        bx = -80 + k * 18; by = -128 - math.sin(k / 8 * math.pi) * 16
        ctx.move_to(bx, by + 8); ctx.line_to(bx + 6, by - 6); ctx.line_to(bx + 12, by + 8); ctx.fill()
    # cabeza con casco
    ctx.move_to(60, -108); ctx.line_to(78, -150); ctx.curve_to(110, -130, 150, -100, 165, -80)
    ctx.curve_to(150, -55 + 10 * mouth_open, 110, -48, 70, -52); ctx.close_path()
    ctx.set_source_rgba(*LIME, a); ctx.fill_preserve(); ctx.set_source_rgba(*DARK, a); ctx.set_line_width(4); ctx.stroke()
    # boca
    ctx.move_to(100, -66); ctx.line_to(165, -78 + 8 * mouth_open); ctx.stroke()
    # ojo torreta
    ctx.set_source_rgba(*LIME_L, a); ctx.arc(110, -98, 24, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgba(*DARK, a); ctx.stroke()
    ctx.set_source_rgba(*LIME_D, a); ctx.arc(110, -98, 16, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*DARK, a); ctx.arc(110 + 8 * math.cos(eye), -98 + 8 * math.sin(eye), 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    return x + 165 * s, y - 76 * s

def cricket(ctx, x, y, s, a=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgba(*BROWN_D, a); ctx.set_line_width(3)
    ctx.move_to(18, -6); ctx.curve_to(50, -40, 70, -40, 80, -20); ctx.stroke()
    ctx.move_to(18, -4); ctx.curve_to(50, -30, 66, -20, 78, -6); ctx.stroke()
    ctx.set_line_width(5)
    ctx.move_to(-10, 2); ctx.line_to(-30, -24); ctx.line_to(-42, 14); ctx.stroke()
    ctx.move_to(4, 6); ctx.line_to(0, 18); ctx.stroke(); ctx.move_to(12, 6); ctx.line_to(16, 18); ctx.stroke()
    ctx.save(); ctx.scale(1, 0.55); ctx.arc(-4, 0, 26, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*BROWN, a); ctx.fill_preserve(); ctx.set_source_rgba(*BROWN_D, a); ctx.set_line_width(3); ctx.stroke()
    ctx.set_source_rgba(*BROWN_D, a); ctx.arc(20, -2, 10, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def tongue(ctx, x0, y0, x1, y1, a=1.0, w=12, tip=22):
    ctx.set_line_cap(1); ctx.set_source_rgba(*PINK_D, a); ctx.set_line_width(w + 6)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    ctx.set_source_rgba(*PINK, a); ctx.set_line_width(w); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    ctx.set_line_cap(0)
    ctx.set_source_rgba(*PINK_D, a); ctx.arc(x1, y1, tip + 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*PINK, a); ctx.arc(x1, y1, tip, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.arc(x1 - tip * 0.3, y1 - tip * 0.35, tip * 0.3, 0, 2 * math.pi); ctx.fill()

def lights(ctx, x, y, n_on, green, a=1.0):
    """Semáforo de salida horizontal con 3 luces."""
    rrect(ctx, x - 170, y - 60, 340, 120, 30); ctx.set_source_rgba(*DARK, a); ctx.fill()
    for k in range(3):
        cx = x - 105 + k * 105
        if green: col = GREEN_L
        elif k < n_on: col = RED
        else: col = (0.25, 0.10, 0.10)
        ctx.set_source_rgba(*col, a); ctx.arc(cx, y, 38, 0, 2 * math.pi); ctx.fill()

def stopwatch(ctx, x, y, label, val, col, a=1.0):
    rrect(ctx, x - 150, y - 50, 300, 100, 22); ctx.set_source_rgba(*DARK, 0.85 * a); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4); rrect(ctx, x - 150, y - 50, 300, 100, 22); ctx.stroke()
    text(ctx, val, x, y + 26, 70, "Anton", col, a)
    text(ctx, label, x, y - 64, 30, "DM Sans", GREY, a, bold=True)

# ------------------------------------------------------------------ escenas
def lanes(ctx, tm, a):
    # carril coche
    for yl in (840, 1290):
        ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.set_line_width(6); ctx.set_dash([40, 30], 0)
        ctx.move_to(75, yl); ctx.line_to(905, yl); ctx.stroke(); ctx.set_dash([], 0)
    # línea de salida a cuadros
    for k in range(16):
        for j in range(2):
            ctx.set_source_rgba(*((0.95, 0.95, 0.95) if (k + j) % 2 else DARK), a)
            ctx.rectangle(110 + j * 16, 560 + k * 46, 16, 46); ctx.fill()

def scene_race(ctx, tm):
    """Escenas 1 y 2: carriles, cuenta atrás y carrera."""
    a = 1 - ease((tm - 11.25) / 0.35)
    lanes(ctx, tm, a)
    # cabecera
    if tm < 5.4:
        k = back(tm / 0.4) if tm > 0.0 else 1
        outlined(ctx, "¿QUÉ ACELERA MÁS?", CX, 300, 118, WHITE, 1.0)
        text(ctx, "UN DEPORTIVO", CX - 200, 430, 62, "Anton", ORANGE, 1, maxw=380)
        text(ctx, "o", CX, 425, 48, "DM Sans", GREY, 1, bold=True)
        text(ctx, "UNA LENGUA", CX + 190, 430, 62, "Anton", LIME, 1, maxw=380)
    else:
        ha = fade(tm, 5.4, 11.6)
        outlined(ctx, "DE 0 A 97 km/h", CX, 300, 110, YEL, ha)
        text(ctx, "¿Quién llega antes?", CX, 400, 46, "DM Sans", GREY, ha, bold=True)
    # coche: x(t) con aceleración constante
    tc = clamp((tm - GO) / CAR_T)
    cx = 250 + 560 * tc * tc
    wheel = -(tm - GO) * 25 * tc if tm > GO else 0
    car(ctx, cx, 790, 0.82, -wheel, a, blur=tc if tm < GO + CAR_T + 0.2 else 0)
    # camaleón en rama
    branch(ctx, 75, 470, 1225, a)
    mx, my = chameleon(ctx, 290, 1212, 0.95, a, eye=0.3 * math.sin(tm * 2), mouth_open=1.0 if tm > GO else 0.0)
    # grillo al final del carril
    gx, gy = 820, 1080
    if tm < GO:
        cricket(ctx, gx, gy + 6 * math.sin(tm * 6), 1.0, a)
        ctx.set_source_rgba(*DARK, 0.4 * a); ctx.set_line_width(2); ctx.move_to(gx - 4, 920); ctx.line_to(gx - 4, gy - 10); ctx.stroke()
    else:
        # la lengua sale en 1/3 de fotograma y vuelve con el grillo
        rt = clamp((tm - GO - 0.6) / 0.5)
        ex_ = lerp(gx - 10, mx + 20, ease(rt)); ey_ = lerp(gy, my, ease(rt))
        if rt < 1:
            tongue(ctx, mx, my, ex_, ey_, a)
            cricket(ctx, ex_ + 18, ey_ - 4, 1.0, a, ang=0.4)
        # chispas de impacto
        if tm < GO + 0.4:
            k = (tm - GO) / 0.4
            ctx.set_source_rgba(*YEL, (1 - k) * a); ctx.set_line_width(5)
            for j in range(8):
                an = j * math.pi / 4
                ctx.move_to(gx + 50 * k * math.cos(an), gy + 50 * k * math.sin(an))
                ctx.line_to(gx + (50 * k + 30) * math.cos(an), gy + (50 * k + 30) * math.sin(an)); ctx.stroke()
    # etiquetas de carril
    if tm < GO:
        la = ease(tm / 0.4)
        pill(ctx, "COCHE DEPORTIVO", 640, 600, 40, ORANGE, DARK, la)
        pill(ctx, "LENGUA DE CAMALEÓN", 610, 930, 40, LIME, DARK, la)
    # cuenta atrás: ¿tú qué dices? + semáforo
    if 1.6 < tm < GO + 0.6:
        qa = ease((tm - 1.6) / 0.4) * (1 - ease((tm - GO - 0.2) / 0.4))
        pulse = 1 + 0.04 * math.sin(tm * 9)
        ctx.save(); ctx.translate(CX, 1440); ctx.scale(pulse, pulse)
        outlined(ctx, "¿TÚ QUÉ DICES?", 0, 22, 84, MAGENTA, qa)
        ctx.restore()
        n_on = 1 if tm > 2.9 else 0
        n_on = 2 if tm > 3.9 else n_on
        n_on = 3 if tm > 4.9 else n_on
        lights(ctx, 640, 1185, n_on, tm >= GO, qa) if tm > 2.4 else None
    # cronómetros
    if tm >= GO - 0.3:
        sa = ease((tm - GO + 0.3) / 0.3) * a
        tcar = min(tm - GO, CAR_T) if tm > GO else 0
        val = f"{tcar:0.2f} s".replace(".", ",")
        stopwatch(ctx, 700, 520 + 0, "COCHE", val, ORANGE, sa) if tm > GO + 0.05 else None
        stopwatch(ctx, 700, 1000, "LENGUA", "0,01 s" if tm > GO else "0,00 s", LIME, sa)
        if tm > GO + CAR_T:
            text(ctx, "el coche de serie más rápido", 700, 600, 28, "DM Sans", GREY, sa)
    # veredicto
    if tm > 7.9:
        va = ease((tm - 7.9) / 0.3) * a
        k = back((tm - 7.9) / 0.45)
        ctx.save(); ctx.translate(CX, 1440); ctx.rotate(-0.06); ctx.scale(k, k)
        rrect(ctx, -380, -95, 760, 190, 26); ctx.set_source_rgba(*LIME, va); ctx.fill()
        text(ctx, "GANA LA LENGUA", 0, 2, 92, "Anton", DARK, va)
        text(ctx, "unas 170 veces más rápida", 0, 62, 40, "DM Sans", DARK, va, bold=True)
        ctx.restore()

def coil(ctx, x0, x1, y, rad, turns, a, col=LIME, lw=6):
    """Muelle helicoidal (vista lateral) entre x0 y x1."""
    n = 220
    ctx.set_line_width(lw)
    # tramo trasero (oscuro) y delantero (claro)
    for front in (False, True):
        ctx.set_source_rgba(*(col if front else LIME_D), a)
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            th0 = u0 * turns * 2 * math.pi; th1 = u1 * turns * 2 * math.pi
            if (math.cos(th0) > 0) != front: continue
            ctx.move_to(lerp(x0, x1, u0), y + rad * math.sin(th0)); ctx.line_to(lerp(x0, x1, u1), y + rad * math.sin(th1)); ctx.stroke()

def scene_inside(ctx, tm):
    a = fade(tm, 11.6, 19.8)
    t = tm - 11.6
    outlined(ctx, "¿CÓMO LO HACE?", CX, 300, 110, WHITE, a)
    text(ctx, "Una catapulta dentro de la boca", CX, 380, 46, "DM Sans", LIME, a * ease((t - 0.3) / 0.4), bold=True)
    # corte de la cabeza (silueta grande a la izquierda)
    ctx.save()
    ctx.move_to(75, 560); ctx.curve_to(160, 470, 300, 500, 380, 640); ctx.line_to(400, 860)
    ctx.curve_to(320, 900, 200, 920, 75, 900); ctx.close_path()
    ctx.set_source_rgba(*LIME, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*LIME, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgba(*LIME_L, a); ctx.arc(250, 620, 40, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*DARK, a); ctx.arc(262, 622, 14, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    yb = 780
    # fases: carga (1.0-4.2), deslizamiento (4.2-5.2), disparo (5.2-6.0) y repetición suave
    load = smooth((t - 1.0) / 2.6)
    slide = smooth((t - 4.3) / 0.9)
    shot = ease((t - 5.3) / 0.35)
    # hueso (proceso entogloso)
    ctx.set_line_cap(1); ctx.set_source_rgba(*BONE_D, a); ctx.set_line_width(30)
    ctx.move_to(130, yb); ctx.line_to(560, yb); ctx.stroke()
    ctx.set_source_rgba(*BONE, a); ctx.set_line_width(22); ctx.move_to(130, yb); ctx.line_to(560, yb); ctx.stroke(); ctx.set_line_cap(0)
    # muelle + músculo: posición y longitud
    base_x0, base_x1 = 300, 540
    stretch = 1 + 0.45 * load                        # el músculo estira el muelle
    length = (base_x1 - base_x0) * stretch
    x0 = base_x0 - (length - (base_x1 - base_x0)) * 0.5 + slide * 160 + shot * 420
    x1 = x0 + length * (1 - 0.35 * shot)
    rad = 52 * (1 - 0.30 * load)                     # el músculo aprieta (más fino)
    if x0 < 905:
        if shot > 0:
            ctx.set_source_rgba(*PINK, 0.35 * a * (1 - shot)); ctx.set_line_width(8)
            for j in range(3):
                yy = yb - 40 + j * 40
                ctx.move_to(x0 - 220 * shot, yy); ctx.line_to(x0 - 30, yy); ctx.stroke()
        # músculo acelerador (anillo exterior)
        rrect(ctx, x0 - 10, yb - rad - 22, (x1 - x0) + 20, 2 * (rad + 22), rad + 22)
        ctx.set_source_rgba(0.85, 0.25, 0.30, 0.55 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*DARK, a); ctx.set_line_width(4); ctx.stroke()
        # estrías del músculo que aprietan
        ctx.set_source_rgba(1, 0.6, 0.6, 0.5 * a); ctx.set_line_width(3)
        nstr = 10
        for j in range(nstr + 1):
            xx = lerp(x0, x1, j / nstr)
            ctx.move_to(xx, yb - rad - 18); ctx.line_to(xx, yb + rad + 18); ctx.stroke()
        coil(ctx, x0 + 6, x1 - 6, yb, rad, 7, a)
        # punta pegajosa
        ctx.set_source_rgba(*PINK, a); ctx.arc(x1 + 20, yb, rad + 12, -math.pi / 2, math.pi / 2); ctx.fill()
    # medidor de energía
    ex, ey = 150, 1010
    text(ctx, "ENERGÍA GUARDADA", ex, ey - 16, 32, "DM Sans", GREY, a, align="l", bold=True)
    rrect(ctx, ex, ey, 700, 40, 20); ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.fill()
    lvl = load * (1 - shot)
    if lvl > 0.01:
        rrect(ctx, ex, ey, 700 * lvl, 40, 20); ctx.set_source_rgba(*YEL, a); ctx.fill()
    # pasos
    steps = [(0.8, "1", "El músculo aprieta la lengua y estira", "unos muelles de colágeno enrollados"),
             (4.2, "2", "Los muelles resbalan por la punta", "del hueso, como un tirachinas…"),
             (5.3, "3", "…y se sueltan de golpe:", "10 veces más potencia que el músculo")]
    cur = None
    for st in steps:
        if t >= st[0]: cur = st
    if cur:
        k = ease((t - cur[0]) / 0.35) * a
        ctx.set_source_rgba(*LIME, k); ctx.arc(140, 1180, 48, 0, 2 * math.pi); ctx.fill()
        text(ctx, cur[1], 140, 1208, 70, "Anton", DARK, k)
        text(ctx, cur[2], 210, 1170, 42, "DM Sans", WHITE, k, align="l", maxw=690, bold=True)
        text(ctx, cur[3], 210, 1225, 42, "DM Sans", WHITE, k, align="l", maxw=690)
    # etiquetas del dibujo
    la = a * ease((t - 0.5) / 0.4) * (1 - shot)
    text(ctx, "hueso", 170, yb - 30, 34, "DM Sans", BONE, la, align="l", bold=True)
    if load > 0.05:
        text(ctx, "muelles", 560 + 100 * load, yb + rad + 70, 34, "DM Sans", LIME, la, bold=True)
        text(ctx, "músculo", 520, yb - rad - 40, 34, "DM Sans", (1, 0.55, 0.55), la, bold=True)
    if shot > 0.5:
        outlined(ctx, "¡ZAS!", 700, 640, 120, YEL, a * (1 - ease((t - 7.0) / 0.5)) * (1 - 0 * shot))

def scene_numbers(ctx, tm):
    a = fade(tm, 19.8, 24.6)
    t = tm - 19.8
    k = back(t / 0.5)
    ctx.save(); ctx.translate(CX, 470); ctx.scale(k, k)
    outlined(ctx, "264 g", 0, 0, 250, YEL, a, lw=14)
    ctx.restore()
    text(ctx, "264 veces la aceleración de la gravedad", CX, 560, 42, "DM Sans", WHITE, a * ease((t - 0.4) / 0.4), bold=True)
    text(ctx, "Récord de reptiles, aves y mamíferos", CX, 625, 40, "DM Sans", GREY, a * ease((t - 0.8) / 0.4))
    # camaleón diminuto con regla: lengua = 2,5 cuerpos
    s = 0.62
    branch(ctx, 75, 360, 900, a)
    mx, my = chameleon(ctx, 215, 888, s, a, mouth_open=1)
    x_body0 = 215 - 95 * s; body = 260 * s          # del lomo al hocico
    grow = ease((t - 1.2) / 1.0)
    tl = 2.5 * body * grow
    tongue(ctx, mx, my, mx + tl, my, a, w=9, tip=16)
    # regla
    ry = 1010
    rrect(ctx, 120, ry, 760, 60, 8); ctx.set_source_rgba(*YEL, 0.9 * a); ctx.fill()
    ctx.set_source_rgba(*DARK, a); ctx.set_line_width(3)
    for j in range(39):
        xx = 130 + j * 19.5
        ctx.move_to(xx, ry); ctx.line_to(xx, ry + (26 if j % 5 == 0 else 14)); ctx.stroke()
    # marcas de cuerpos
    marks = [(x_body0, ""), (mx, "")] + [(mx + j * body, str(j)) for j in (1, 2)] + [(mx + 2.5 * body, "2,5")]
    for j, (xx, lab) in enumerate(marks):
        if j < 2 or (xx - mx) <= tl + 1:
            ctx.set_source_rgba(*(MAGENTA if j < 2 else LIME), a); ctx.set_line_width(5)
            ctx.move_to(xx, ry - 20); ctx.line_to(xx, ry + 60); ctx.stroke()
            if lab: text(ctx, lab, xx, ry + 105, 40, "Anton", LIME, a)
    ctx.set_source_rgba(*MAGENTA, 0.35 * a); ctx.rectangle(x_body0, ry, body, 60); ctx.fill()
    lab_a = a * ease((t - 2.3) / 0.4)
    text(ctx, "cuerpo", x_body0 + body / 2, ry + 100, 34, "DM Sans", MAGENTA, a, bold=True)
    outlined(ctx, "LENGUA = 2,5 CUERPOS", CX, 1250, 80, LIME, lab_a)
    text(ctx, "Y el campeón mide unos 5 cm", CX, 1330, 40, "DM Sans", WHITE, lab_a, bold=True)
    text(ctx, "(Rhampholeon spinosus)", CX, 1385, 34, "DM Sans", GREY, lab_a)

DROPS = [(rng.uniform(-60, 60), rng.uniform(0, 1)) for _ in range(6)]
def scene_sticky(ctx, tm):
    a = fade(tm, 24.6, 29.4)
    t = tm - 24.6
    outlined(ctx, "Y LA PUNTA, PEGAJOSA", CX, 300, 100, PINK, a)
    # lupa
    lx, ly, R = CX, 700, 270
    z = ease(t / 0.6)
    ctx.save(); ctx.arc(lx, ly, R * z, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(0.22, 0.24, 0.28, a); ctx.paint()
    # lengua gruesa que entra por la izquierda y envuelve al grillo
    wrap = smooth((t - 0.5) / 1.0)
    ctx.set_source_rgba(*PINK_D, a); ctx.rectangle(lx - R, ly - 60, R + 20 * wrap - 60, 120); ctx.fill()
    ctx.set_source_rgba(*PINK, a); ctx.rectangle(lx - R, ly - 50, R + 20 * wrap - 60, 100); ctx.fill()
    cricket(ctx, lx + 70, ly, 3.0, a)
    # copa de la punta que se deforma y abraza
    ctx.set_source_rgba(*PINK, 0.92 * a)
    ctx.move_to(lx - 80, ly - 60); ctx.curve_to(lx + 40 * wrap, ly - 150 * wrap - 60, lx + 120 * wrap, ly - 110 * wrap, lx + 90 * wrap - 40, ly - 30 * wrap - 20)
    ctx.line_to(lx + 90 * wrap - 40, ly + 30 * wrap + 20)
    ctx.curve_to(lx + 120 * wrap, ly + 110 * wrap, lx + 40 * wrap, ly + 150 * wrap + 60, lx - 80, ly + 60); ctx.close_path(); ctx.fill()
    # gotas espesas que cuelgan despacio
    for dx, ph in DROPS:
        d = ((t * 0.25 + ph) % 1)
        x = lx - 60 + dx; y0 = ly + 80
        ctx.set_source_rgba(1, 0.80, 0.86, 0.8 * a); ctx.set_line_width(6)
        ctx.move_to(x, y0); ctx.line_to(x, y0 + 120 * d); ctx.stroke()
        ctx.arc(x, y0 + 120 * d, 10, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(14); ctx.arc(lx, ly, R * z, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_cap(1); ctx.set_line_width(36); ctx.move_to(lx + R * 0.72 * z, ly + R * 0.72 * z); ctx.line_to(lx + R * 1.05 * z, ly + R * 1.05 * z); ctx.stroke(); ctx.set_line_cap(0)
    # datos
    d1 = ease((t - 1.3) / 0.4) * a
    outlined(ctx, "400 VECES", CX, 1090, 110, YEL, d1)
    text(ctx, "más espesa que tu saliva", CX, 1150, 44, "DM Sans", WHITE, d1, bold=True)
    d2 = ease((t - 2.6) / 0.4) * a
    # barra de peso: presa de hasta el 30 % de su peso
    text(ctx, "Caza presas de hasta el 30 % de su peso", CX, 1260, 42, "DM Sans", WHITE, d2, bold=True)
    rrect(ctx, 130, 1300, 720, 50, 25); ctx.set_source_rgba(*LIME, 0.25 * d2); ctx.fill()
    w30 = 720 * 0.30 * ease((t - 2.8) / 0.6)
    if w30 > 1:
        rrect(ctx, 130, 1300, w30, 50, 25); ctx.set_source_rgba(*PINK, d2); ctx.fill()
    text(ctx, "camaleón = 100 %", 840, 1395, 30, "DM Sans", GREY, d2, align="r")
    text(ctx, "presa 30 %", 135, 1395, 30, "DM Sans", PINK, d2, align="l", bold=True)

def scene_end(ctx, tm):
    a = ease((tm - 29.4) / 0.4)
    t = tm - 29.4
    outlined(ctx, "¿QUÉ HABÍAS DICHO TÚ?", CX, 330, 96, WHITE, a)
    car(ctx, 280, 730, 0.85, t * 2, a)
    branch(ctx, 520, 905, 730, a)
    chameleon(ctx, 690, 718, 0.85, a, eye=math.sin(t * 2), mouth_open=0)
    text(ctx, "Escríbelo en los comentarios:", CX, 960, 46, "DM Sans", GREY, a, bold=True)
    bump = 1 + 0.05 * math.sin(t * 6)
    for xx, lab, col, ph in ((290, "COCHE", ORANGE, 0), (690, "LENGUA", LIME, math.pi)):
        s = (1 + 0.05 * math.sin(t * 6 + ph)) * back((t - 0.3) / 0.5)
        ctx.save(); ctx.translate(xx, 1110); ctx.scale(s, s)
        rrect(ctx, -170, -75, 340, 150, 36); ctx.set_source_rgba(*col, a); ctx.fill()
        text(ctx, lab, 0, 32, 92, "Anton", DARK, a)
        ctx.restore()
    # flecha hacia abajo (comentarios)
    ya = 1290 + 14 * math.sin(t * 5)
    ctx.set_source_rgba(*MAGENTA, a)
    ctx.move_to(CX - 50, ya); ctx.line_to(CX + 50, ya); ctx.line_to(CX, ya + 60); ctx.close_path(); ctx.fill()
    text(ctx, "0,01 segundos. Ni un parpadeo.", CX, 1440, 44, "DM Sans", YEL, a * ease((t - 1.2) / 0.4), bold=True)

def frame(ctx, tm):
    fondo(ctx, tm)
    if tm < 11.6: scene_race(ctx, tm)
    elif tm < 19.8: scene_inside(ctx, tm)
    elif tm < 24.6: scene_numbers(ctx, tm)
    elif tm < 29.4: scene_sticky(ctx, tm)
    else: scene_end(ctx, tm)
    # barra de progreso y marca
    ctx.set_source_rgba(1, 1, 1, 0.15); ctx.rectangle(75, 1655, 830, 8); ctx.fill()
    ctx.set_source_rgb(*LIME); ctx.rectangle(75, 1655, 830 * tm / DUR, 8); ctx.fill()
    text(ctx, "EN 30 SEGUNDOS", CX, 1720, 32, "DM Sans", GREY, 0.8, bold=True)

# ------------------------------------------------------------------ música original
def music(path):
    SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; out = np.zeros(n)
    nota = lambda m: 440 * 2 ** ((m - 69) / 12)
    bpm = 124; beat = 60 / bpm; eighth = beat / 2
    prog = [40, 36, 43, 38]     # Mi, Do, Sol, Re (bajo)
    chords = [[64, 67, 71], [60, 64, 67], [62, 67, 71], [62, 66, 69]]
    bar = 4 * beat
    def add(start, sig):
        s = int(start * SR); e = min(n, s + len(sig))
        if s < n and e > s: out[s:e] += sig[:e - s]
    def env(L, a=0.005, d=0.15):
        tt = np.arange(int(L * SR)) / SR; return np.minimum(1, tt / a) * np.exp(-tt / d), tt
    quiet = lambda x: 0.35 if 1.6 < x < GO else (0.6 if 11.6 < x < 13.0 else 1.0)
    k = 0; x = 0.0
    while x < DUR:
        b = int(x / bar) % 4
        q = quiet(x)
        # bajo synth en corcheas (diente de sierra suave por armónicos)
        e_, tt = env(eighth * 0.95, d=0.12); f = nota(prog[b] + (12 if k % 4 == 3 else 0))
        sig = sum((0.5 / h) * np.sin(2 * np.pi * f * h * tt) for h in range(1, 6)) * e_
        add(x, 0.20 * q * sig)
        # charles
        if k % 2 == 1:
            e2, tt2 = env(0.05, a=0.001, d=0.015)
            add(x, 0.05 * q * rng.standard_normal(len(tt2)) * e2)
        # bombo en cada pulso
        if k % 2 == 0:
            e3, tt3 = env(0.25, a=0.002, d=0.08)
            fk = 50 + 90 * np.exp(-tt3 / 0.03)
            add(x, 0.45 * q * np.sin(2 * np.pi * np.cumsum(fk) / SR) * e3)
        # acorde a contratiempo cada pulso 2 y 4
        if k % 8 in (2, 6):
            e4, tt4 = env(0.30, a=0.01, d=0.18)
            add(x, 0.05 * q * sum(np.sin(2 * np.pi * nota(m) * tt4) + 0.3 * np.sin(4 * np.pi * nota(m) * tt4) for m in chords[b]) * e4)
        # arpegio agudo desde la escena 3
        if x > 11.6 and k % 2 == 0:
            m = chords[b][(k // 2) % 3] + 12
            e5, tt5 = env(0.22, d=0.10)
            add(x, 0.045 * np.sin(2 * np.pi * nota(m) * tt5) * e5)
        k += 1; x = k * eighth
    # efectos: pitidos de salida
    for bt, f in ((2.9, 660), (3.9, 660), (4.9, 660), (GO, 1320)):
        L = 0.35 if f > 1000 else 0.18
        e_, tt = env(L, a=0.005, d=L); add(bt, 0.20 * np.sin(2 * np.pi * f * tt) * e_)
    # «zip» de la lengua
    e_, tt = env(0.12, a=0.001, d=0.05); sw = 400 + 4000 * tt / 0.12
    add(GO, 0.25 * np.sin(2 * np.pi * np.cumsum(sw) / SR) * e_)
    # motor que sube durante 1,74 s
    L = CAR_T; tt = np.arange(int(L * SR)) / SR; fm = 70 + 160 * (tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(fm) / SR
    eng = (np.sign(np.sin(ph)) * 0.3 + np.sin(ph)) * np.minimum(1, tt / 0.05) * np.minimum(1, (L - tt) / 0.1)
    add(GO, 0.10 * eng)
    # golpe del sello
    e_, tt = env(0.4, a=0.002, d=0.12); add(7.9, 0.4 * np.sin(2 * np.pi * (60 + 60 * np.exp(-tt / 0.02)) * tt) * e_)
    # muelle al soltarse (11.6 + 5.3)
    t0 = 11.6 + 5.3; e_, tt = env(0.6, a=0.002, d=0.25)
    add(t0, 0.18 * np.sin(2 * np.pi * (300 * tt + 40 * np.sin(2 * np.pi * 14 * tt) / (2 * np.pi * 14) * 60)) * e_)
    out *= np.minimum(1, (DUR - t) / 1.2) * np.minimum(1, t / 0.05)
    out = out / np.max(np.abs(out)) * 0.85
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()

def main():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    if "--frames" in sys.argv:
        d = os.environ.get("FDIR", "."); os.makedirs(d, exist_ok=True)
        for s in sys.argv[sys.argv.index("--frames") + 1:]:
            frame(ctx, float(s)); surf.flush(); surf.write_to_png(os.path.join(d, f"f_{float(s):05.2f}.png"))
        return
    out = sys.argv[1]; wav = out + ".wav"; music(wav)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(ctx, i / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait(); os.remove(wav)

if __name__ == "__main__":
    main()
