"""Otto's (accesorios para celulares) — Audífonos ArgomTech Ultimate Sound Live: "Que esta Navidad suene al MÁXIMO".

Ciudad futurista de noche estilo Tokio (animada): edificios de vidrio, pantallas gigantes con el logo ORIGINAL de
Otto's, árboles con luces, carros, gente, piso mojado con reflejos y nieve. Los audífonos son la FOTO ORIGINAL
(recortada), nunca dibujados. Nada de personajes de Otto Aleman ni Velto.
Uso:
  VIDEO_BUILD=$PWD/ottos/build_audifonos VO_TRIM=0.15 VO_GAP=0.22 VO_TAIL=1.2 \
    python3 ottos/src/render_audifonos.py --out ottos/build_audifonos/video_mudo.mp4
"""
import math
import os
import sys

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "otto_serie", "src"))
sys.path.insert(0, os.path.join(REPO, "velto", "src"))
import render_nariz as N  # noqa: E402
from render_decant_tarde import (R, P, lin, rad, oval, rrect, clamp, lerp, ease_out, ease_in_out, back_out,  # noqa: E402
                                 prog, rng, glow, W, H, RECT, F, OVER)
from render_nariz import big_text, punch  # noqa: E402

ASSETS = os.path.join(REPO, "ottos", "assets")
RED, GREEN, GOLD, INK = "#e8102a", "#18a84a", "#ffd04a", "#0c0c14"
_IMG = {}


def img(name):
    if name not in _IMG:
        _IMG[name] = skia.Image.open(os.path.join(ASSETS, name))
    return _IMG[name]


def mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))


# ----------------------------------------------------------------------------
# producto y logo (imágenes originales)
# ----------------------------------------------------------------------------


def headphones(c, x, y, w, t, rot=0.0, shine=None, glow_a=0.0, spin=0.0, shadow=True):
    """Foto original de los audífonos. (x, y) = centro de la base. spin: giro falso 3D (escala horizontal)."""
    im = img("audifonos_cut.png")
    h = w * im.height() / im.width()
    sx = 1.0 - 0.18 * abs(math.sin(spin))
    c.save()
    c.translate(x, y)
    if shadow:
        oval(c, 0, 4, w * 0.45, w * 0.06, P("#000000", alpha=0.45, blur=18))
    if glow_a > 0:
        glow(c, R.RES.glow_white, 0, -h * 0.5, w * 0.9, 0.35 * glow_a)
        glow(c, R.RES.glow_gold, 0, -h * 0.5, w * 1.1, 0.35 * glow_a)
    c.rotate(rot)
    c.scale(sx, 1)
    rect = RECT(-w / 2, -h, w / 2, 0)
    c.saveLayer(rect.makeOutset(4, 4), None)
    c.drawImageRect(im, rect, R.SAMP, skia.Paint())
    if shine is not None and 0 <= shine <= 1:
        sx0 = lerp(-w * 0.9, w * 0.9, shine)
        sp = P("#ffffff", shader=lin(sx0 - 70, -h, sx0 + 70, 0, [R.hexc("#ffffff", 0), R.hexc("#ffffff", 0.32), R.hexc("#ffffff", 0)]))
        sp.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(rect, sp)
    c.restore()
    c.restore()


def logo(c, x, y, w, card=True, a=1.0):
    """Logo ORIGINAL de Otto's sobre tarjeta blanca (las letras negras necesitan fondo claro)."""
    im = img("logo_ottos_original.webp")
    h = w * im.height() / im.width()
    if card:
        rrect(c, x - w / 2 - 34, y - h / 2 - 30, x + w / 2 + 34, y + h / 2 + 30, 26, P("#000000", alpha=0.35 * a, blur=16))
        rrect(c, x - w / 2 - 30, y - h / 2 - 26, x + w / 2 + 30, y + h / 2 + 26, 24, P("#ffffff", alpha=a))
    p = skia.Paint()
    p.setAlphaf(a)
    c.drawImageRect(im, RECT(x - w / 2, y - h / 2, x + w / 2, y + h / 2), R.SAMP, p)


# ----------------------------------------------------------------------------
# ciudad futurista de noche (animada)
# ----------------------------------------------------------------------------


def lights_tree(c, x, y, s, t, seed):
    r = rng(seed)
    c.drawLine(x, y, x, y - 260 * s, P("#3a2a20", "stroke", 18 * s))
    for i in range(7):
        a = math.radians(-150 + i * 20)
        c.drawLine(x, y - 200 * s, x + math.cos(a) * 170 * s, y - 200 * s + math.sin(a) * 200 * s, P("#3a2a20", "stroke", 7 * s))
    glow(c, R.RES.glow_gold, x, y - 330 * s, 260 * s, 0.35)
    for i in range(90):
        a = r.random() * 2 * math.pi
        d = math.sqrt(r.random()) * 190 * s
        px, py = x + math.cos(a) * d * 1.05, y - 330 * s + math.sin(a) * d * 0.95
        tw = 0.55 + 0.45 * math.sin(t * 5 + i * 1.3)
        oval(c, px, py, 3.2 * s, 3.2 * s, P("#ffdd88", alpha=tw))


def screen(c, x0, y0, x1, y1, t, kind):
    """Pantalla gigante en un edificio con el logo original de Otto's."""
    rrect(c, x0 - 10, y0 - 10, x1 + 10, y1 + 10, 6, P("#101018"))
    if kind == "red":
        c.drawRect(RECT(x0, y0, x1, y1), P(RED, shader=lin(x0, y0, x1, y1, ["#ff2a3a", "#b8001a"])))
    else:
        c.drawRect(RECT(x0, y0, x1, y1), P("#ffffff"))
    w = (x1 - x0) * 0.8
    logo(c, (x0 + x1) / 2, (y0 + y1) / 2, w, card=(kind == "red"))
    glow(c, R.RES.glow_white, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.8, 0.12 + 0.04 * math.sin(t * 3))
    for yy in range(int(y0), int(y1), 6):  # textura LED
        c.drawLine(x0, yy, x1, yy, P("#000000", "stroke", 1, alpha=0.06))


def building(c, x0, x1, top, t, seed, base="#1a2440", warm=0.6):
    r = rng(seed)
    c.drawRect(RECT(x0, top, x1, 1500), P(base, shader=lin(x0, 0, x1, 0, [mix(base, "#000000", 0.3), base, mix(base, "#ffffff", 0.08)])))
    cw, ch = 44, 54
    for yy in range(int(top) + 30, 1440, ch):
        for xx in range(int(x0) + 16, int(x1) - 30, cw):
            if r.random() < warm:
                c.drawRect(RECT(xx, yy, xx + cw - 12, yy + ch - 18), P(["#ffd890", "#fff0c8", "#ffc070", "#cfe8ff"][int(r.random() * 4)], alpha=0.35 + 0.5 * r.random()))
            else:
                c.drawRect(RECT(xx, yy, xx + cw - 12, yy + ch - 18), P("#0a1020", alpha=0.6))


def car(c, x, y, s, col, t, d=1):
    c.save()
    c.translate(x, y)
    c.scale(s * d, s)
    rrect(c, -120, -70, 120, 0, 24, P(col))
    rrect(c, -70, -115, 60, -60, 22, P(mix(col, "#000000", 0.2)))
    rrect(c, -60, -106, 50, -66, 14, P("#9ab8d8", alpha=0.7))
    oval(c, -70, 0, 26, 26, P("#101010"))
    oval(c, 70, 0, 26, 26, P("#101010"))
    glow(c, R.RES.glow_white, 125, -40, 120, 0.6)
    oval(c, 115, -40, 12, 9, P("#ffffff"))
    oval(c, -118, -40, 9, 8, P("#ff3040"))
    c.restore()


def walker(c, x, y, s, t, coat, seed):
    """Peatón en silueta con abrigo (gente de fondo)."""
    ph = t * 6 + seed
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sd in (-1, 1):
        a = math.sin(ph) * 0.4 * sd
        c.drawLine(0, -90, math.sin(a) * 60, 0, P("#15151c", "stroke", 16, cap=skia.Paint.kRound_Cap))
    p = skia.Path()
    p.moveTo(-30, -210)
    p.lineTo(30, -210)
    p.lineTo(40, -70)
    p.lineTo(-40, -70)
    p.close()
    c.drawPath(p, P(coat))
    oval(c, 0, -236, 22, 26, P("#2a2020"))
    c.restore()


def snow(c, t, n=80, seed=3, speed=110, x0=-700, x1=1800):
    r = rng(seed)
    for i in range(n):
        x = lerp(x0, x1, r.random()) + 30 * math.sin(t * 0.8 + i)
        y = (r.random() * 2600 + t * speed * (0.6 + r.random())) % 2600 - 400
        sz = 3 + 6 * r.random()
        oval(c, x, y, sz, sz, P("#ffffff", alpha=0.8))


def city(c, t, people=True, cars=True):
    c.drawRect(RECT(-900, -900, 2000, 1500), P("#0a1636", shader=lin(0, -900, 0, 1500, ["#030818", "#0c1c48", "#26346a"])))
    # fondo lejano
    r = rng(1)
    for i in range(16):
        x0 = -900 + i * 190
        top = 500 + r.random() * 500
        c.drawRect(RECT(x0, top, x0 + 170, 1500), P("#111a34"))
        for yy in range(int(top) + 20, 1450, 40):
            for k in range(3):
                if r.random() < 0.4:
                    c.drawRect(RECT(x0 + 20 + k * 50, yy, x0 + 44 + k * 50, yy + 20), P("#ffd890", alpha=0.35))
    # torre del centro con pantalla
    building(c, 390, 690, 380, t, 7, "#1c2a50", 0.5)

    # edificios laterales grandes
    building(c, -900, 230, -200, t, 3, "#182440", 0.65)
    building(c, 860, 2000, -100, t, 4, "#1a2848", 0.65)
    screen(c, 20, 560, 330, 760, t, "white")
    screen(c, 750, 600, 1060, 800, t, "red")
    screen(c, -560, 300, -100, 560, t, "red")
    screen(c, 1180, 300, 1640, 560, t, "white")
    # bandera navideña en postes
    for x in (240, 850):
        c.drawLine(x, 1500, x, 1060, P("#2a2a34", "stroke", 10))
        rrect(c, x + 6, 1080, x + 66, 1230, 6, P(RED))
        snowflake(c, x + 36, 1155, 20)
    # piso mojado
    c.drawRect(RECT(-900, 1500, 2000, 2600), P("#141822", shader=lin(0, 1500, 0, 2400, ["#2a2a3a", "#0c0e16"])))
    for i in range(-6, 14):  # paso de cebra
        c.drawLine(-200 + i * 110, 1540, -260 + i * 130, 1600, P("#ffffff", "stroke", 26, alpha=0.18))
    # árboles con luces
    for i, x in enumerate((-300, 120, 960, 1380)):
        lights_tree(c, x, 1520, 1.0, t, 30 + i)
    if cars:
        for i in range(3):
            x = -600 + ((t * (260 + 60 * i) + i * 700) % 2600)
            car(c, x, 1560 + i * 12, 0.7, ["#c8c8d0", "#1a1a22", "#a01020"][i], t)
    if people:
        rr = rng(9)
        for i in range(14):
            d = 1 if i % 2 else -1
            sp = 50 + 40 * rr.random()
            x = (-700 + rr.random() * 2600 + d * t * sp) % 2600 - 700
            y = 1600 + rr.random() * 160
            walker(c, x, y, 0.85 + (y - 1600) / 400, t, ["#3a2a2a", "#d8c8b0", "#2a3040", "#5a1a20", "#202020"][i % 5], i)
    # reflejos de las pantallas en el piso
    for (x0, x1, col) in ((20, 330, "#ffffff"), (750, 1060, RED)):
        c.drawRect(RECT(x0, 1620, x1, 2100), P(col, shader=lin(0, 1620, 0, 2100, [R.hexc(col, 0.18), R.hexc(col, 0)])))


def snowflake(c, x, y, r):
    for i in range(3):
        a = i * math.pi / 3
        c.drawLine(x - math.cos(a) * r, y - math.sin(a) * r, x + math.cos(a) * r, y + math.sin(a) * r, P("#ffffff", "stroke", 4))


def pedestal(c, x, y, w, t):
    p = skia.Path()
    p.moveTo(x - w / 2, y)
    p.lineTo(x + w / 2, y)
    p.lineTo(x + w / 2 + 40, y + 120)
    p.lineTo(x - w / 2 - 40, y + 120)
    p.close()
    c.drawPath(p, P(RED, shader=lin(0, y, 0, y + 120, ["#ff2a3a", "#a8001a"])))
    c.drawRect(RECT(x - w / 2, y - 14, x + w / 2, y + 2), P("#ff6a7a"))
    c.drawRect(RECT(x - w / 2 - 40, y + 120, x + w / 2 + 40, y + 420), P(RED, shader=lin(0, y + 120, 0, y + 420, [R.hexc(RED, 0.35), R.hexc(RED, 0)])))


def gift_box(c, x, y, s, open_k, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    oval(c, 0, 6, 230, 30, P("#000000", alpha=0.4, blur=12))
    rrect(c, -200, -300, 200, 0, 12, P(RED, shader=lin(-200, 0, 200, 0, ["#ff3a4a", RED, "#a0001a"])))
    c.drawRect(RECT(-26, -300, 26, 0), P(GOLD, shader=lin(-26, 0, 26, 0, ["#fff0b0", GOLD, "#c89020"])))
    c.save()
    c.translate(-240 * ease_out(open_k), -300 - 500 * ease_out(open_k))
    c.rotate(-60 * ease_out(open_k))
    rrect(c, -220, -70, 220, 0, 12, P("#ff2a3a"))
    c.drawRect(RECT(-26, -70, 26, 0), P(GOLD))
    for sd in (-1, 1):
        oval(c, sd * 60, -100, 60, 34, P(GOLD, "stroke", 18))
    c.restore()
    if open_k > 0:
        for i in range(12):  # rayos de luz saliendo de la caja
            a = math.radians(-90 + (i - 5.5) * 12)
            p = skia.Path()
            p.moveTo(-150, -300)
            p.lineTo(150, -300)
            p.lineTo(math.cos(a) * 1600, -300 + math.sin(a) * 1600)
            p.close()
            c.drawPath(p, P("#fff4c0", alpha=0.035 * open_k))
    c.restore()


def sparkles(c, x, y, rad_, t, n=16, seed=1, a=1.0):
    r = rng(seed)
    for i in range(n):
        ang = r.random() * 2 * math.pi
        d = rad_ * (0.4 + 0.6 * r.random())
        px, py = x + math.cos(ang) * d, y + math.sin(ang) * d
        tw = max(0, math.sin(t * 6 + i * 1.7))
        s = 14 + 18 * r.random()
        p = skia.Path()
        p.moveTo(px, py - s)
        p.quadTo(px, py, px + s, py)
        p.quadTo(px, py, px, py + s)
        p.quadTo(px, py, px - s, py)
        p.quadTo(px, py, px, py - s)
        c.drawPath(p, P("#fff6d0", alpha=tw * a))


# ----------------------------------------------------------------------------
# escenas
# ----------------------------------------------------------------------------
GRAY = skia.ColorFilters.Matrix([0.25, 0.5, 0.1, 0, -0.03,
                                 0.25, 0.5, 0.1, 0, -0.03,
                                 0.25, 0.5, 0.1, 0, -0.03,
                                 0, 0, 0, 1, 0])


def s0(k):  # ¿seguís escuchando tu música… así?  (gris, apagado, bajito)
    def draw(c):
        p = skia.Paint()
        p.setColorFilter(GRAY)
        c.saveLayer(None, p)
        city(c, k.t * 0.4)
        c.restore()
        c.drawRect(RECT(-900, -900, 2000, 2600), P("#000000", alpha=0.35))
        # celular con sonido chiquito
        c.save()
        c.translate(540, 1180)
        c.rotate(-8)
        rrect(c, -120, -230, 120, 230, 34, P("#1a1a1e"))
        rrect(c, -106, -214, 106, 214, 24, P("#3a3a44"))
        for i in range(5):
            hh = 10 + 14 * abs(math.sin(k.t * 7 + i))
            c.drawRect(RECT(-60 + i * 26, -hh / 2, -46 + i * 26, hh / 2), P("#8a8a90"))
        c.restore()
    big_text(["¿ASÍ?"], 620, prog(k.lt, k.w(4) - 0.1, k.w(4) + 0.3), size=110, cols=("#9a9aa0",), stroke="#2a2a30", rot=-4)
    big_text(["¿SEGUÍS", "ESCUCHANDO", "TU", "MÚSICA..."], 360, prog(k.lt, k.w(0) - 0.1, k.w(3) + 0.3), size=80,
             cols=("#c8c8cc",), stroke="#2a2a30", rot=-2)
    e = ease_in_out(clamp(k.lt / max(k.D, .1)))
    return lerp(1.0, 1.18, e), 540, lerp(1000, 1120, e), 0, draw


def s1(k):  # ¡Mejor escuchala ASÍ!  → regalo, brillan los audífonos
    ok = prog(k.lt, 0.15, 0.6)
    hk = prog(k.lt, 0.35, 0.95)

    def draw(c):
        city(c, k.t)
        snow(c, k.t)
        gift_box(c, 540, 1640, 1.0, ok, k.t)
        if hk > 0:
            yy = lerp(1500, 1330, back_out(hk, 1.3))
            headphones(c, 540, yy, lerp(300, 660, ease_out(hk)), k.t, glow_a=hk, shine=(k.lt - 0.9) / 0.6)
            sparkles(c, 540, yy - 380, 520, k.t, 20, 4, hk)
    big_text(["¡ASÍ!"], 330, prog(k.lt, k.w(2) - 0.1, k.w(2) + 0.25), size=230, cols=(RED,), stroke="#ffffff", rot=-4, shake=5)
    big_text(["¡MEJOR", "ESCUCHALA"], 160, prog(k.lt, k.w(0) - 0.1, k.w(1) + 0.2), size=90, cols=("#ffffff",), stroke=INK, rot=-3)
    z = lerp(1.25, 1.0, ease_out(clamp(k.lt / 0.7)))
    return punch(k, (2,), z), 540, lerp(1200, 1050, ease_out(clamp(k.lt / 1.2))), lerp(-6, 0, ease_out(clamp(k.lt / 0.8))), draw


def s2(k):  # el nombre
    def draw(c):
        city(c, k.t)
        snow(c, k.t, 60, 5)
        pedestal(c, 540, 1500, 760, k.t)
        headphones(c, 540, 1500, 640, k.t, glow_a=0.6, spin=0.35 * math.sin(k.lt * 1.6), shine=(k.lt - 0.4) / 0.9)
        sparkles(c, 540, 1150, 420, k.t, 14, 6, 0.8)
    big_text(["ArgomTech"], 200, prog(k.lt, k.w(1) - 0.1, k.w(1) + 0.3), size=130, cols=("#ffffff",), stroke=INK, rot=-2)
    big_text(["ULTIMATE", "SOUND", "LIVE"], 350, prog(k.lt, k.w(2) - 0.1, k.w(4) + 0.3), size=110, cols=(RED, "#ffffff", GOLD), stroke=INK, rot=-2)
    e = ease_in_out(clamp(k.lt / max(k.D, .1)))
    return lerp(0.95, 1.05, e), lerp(520, 560, e), lerp(1150, 1120, e), lerp(2, -1, e), draw


def battery(c, x, y, k, t):
    rrect(c, x - 150, y - 300, x + 150, y + 300, 40, P("#ffffff", "stroke", 18))
    rrect(c, x - 60, y - 340, x + 60, y - 300, 12, P("#ffffff"))
    lvl = ease_out(clamp(k))
    for i in range(8):
        if i / 8 < lvl:
            yy = y + 300 - 30 - (i + 1) * 67
            rrect(c, x - 118, yy, x + 118, yy + 56, 10, P("#2fe07a", shader=lin(0, yy, 0, yy + 56, ["#7aff9a", "#18b84a"])))


def bt_waves(c, x, y, k, t):
    for i in range(5):
        u = ((t * 1.2 + i * 0.2) % 1.0)
        rr = 120 + u * 520
        oval(c, x, y, rr, rr * 0.8, P("#5ab0ff", "stroke", 10, alpha=(1 - u) * 0.7 * k))


def s3(k):  # 40 horas + Bluetooth 5.3
    bk = prog(k.lt, k.w(1) - 0.1, k.w(2) + 0.4)
    wk = prog(k.lt, k.w(6) - 0.1, k.w(6) + 0.3)

    def draw(c):
        city(c, k.t)
        c.drawRect(RECT(-900, -900, 2000, 2600), P("#05081a", alpha=0.45))
        snow(c, k.t, 50, 8)
        if wk > 0:
            bt_waves(c, 730, 1200, wk, k.t)
        hx = lerp(540, 730, ease_in_out(prog(k.lt, 0.0, 0.5)))
        headphones(c, hx, 1470, 580, k.t, glow_a=0.5, spin=0.2 * math.sin(k.lt * 2), shine=(k.lt - 2.0) / 0.8)
        if bk > 0:
            c.save()
            c.translate(190, 1180)
            c.scale(0.62 * back_out(clamp(bk * 2), 1.5), 0.62 * back_out(clamp(bk * 2), 1.5))
            battery(c, 0, 0, bk, k.t)
            c.restore()
    big_text(["40", "HORAS"], 300, bk * (1 - prog(k.lt, k.w(5) + 0.1, k.w(6))), size=210, cols=(GOLD, "#ffffff"), stroke=INK, rot=-4)
    big_text(["DE", "MÚSICA"], 480, prog(k.lt, k.w(3) - 0.1, k.w(4) + 0.2) * (1 - prog(k.lt, k.w(5) + 0.1, k.w(6))), size=110,
             cols=("#ffffff", "#2fe07a"), stroke=INK, rot=-4)
    big_text(["BLUETOOTH"], 300, prog(k.lt, k.w(6) - 0.1, k.w(6) + 0.3), size=150, cols=("#5ab0ff",), stroke="#ffffff", rot=3)
    big_text(["5.3"], 480, prog(k.lt, k.w(7) - 0.1, k.w(9) + 0.2), size=190, cols=("#ffffff",), stroke="#1a4aa0", rot=3)
    z = punch(k, (1, 6, 7), lerp(1.0, 1.08, ease_in_out(clamp(k.lt / max(k.D, .1)))))
    return z, 540, 1050, 1.5 * math.sin(k.lt * 1.2), draw


def usb_c(c, x, y, s, k):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawRect(RECT(-14, 120, 14, 520), P("#e8e8f0"))  # cable
    rrect(c, -60, -40, 60, 130, 20, P("#d8d8e0", shader=lin(-60, 0, 60, 0, ["#9a9aa4", "#f4f4fa", "#8a8a94"])))
    rrect(c, -40, -150, 40, -40, 22, P("#c0c0c8", shader=lin(-40, 0, 40, 0, ["#8a8a94", "#ffffff", "#7a7a84"])))
    rrect(c, -22, -132, 22, -60, 12, P("#2a2a30"))
    glow(c, R.RES.glows["emerald"], 0, -200, 160, 0.6 * k)
    bolt = skia.Path()
    for i, (px, py) in enumerate([(10, -300), (-40, -200), (0, -200), (-20, -120), (40, -230), (2, -230)]):
        (bolt.moveTo if i == 0 else bolt.lineTo)(px, py)
    bolt.close()
    c.drawPath(bolt, P(GOLD, alpha=k))
    c.restore()


def noise_rings(c, x, y, t, a):
    for i in range(6):
        u = (t * 0.9 + i / 6) % 1
        rr = 80 + u * 300
        p = skia.Path()
        for j in range(40):
            ang = j / 40 * 2 * math.pi
            rj = rr + 14 * math.sin(j * 5 + t * 20)
            (p.moveTo if j == 0 else p.lineTo)(x + math.cos(ang) * rj, y + math.sin(ang) * rj)
        p.close()
        c.drawPath(p, P("#ff8a3a", "stroke", 6, alpha=(1 - u) * 0.6 * a))


def s4(k):  # carga tipo C en 2 horas + aíslan el ruido de la ciudad
    ck = prog(k.lt, k.w(6) - 0.3, k.w(7))
    ik = prog(k.lt, k.w(9) - 0.2, k.w(14))

    def draw(c):
        bl = 18 * ik
        if bl > 0.5:
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(bl, bl))
            c.saveLayer(None, p)
        city(c, k.t)
        snow(c, k.t, 50, 10)
        if bl > 0.5:
            c.restore()
        c.drawRect(RECT(-900, -900, 2000, 2600), P("#05081a", alpha=0.35 + 0.25 * ik))
        if ik < 1:  # el ruido de la ciudad (carros y gente) que se apaga
            for (x, y) in ((150, 1500), (930, 1520)):
                noise_rings(c, x, y, k.t, 1 - ik)
        hw = lerp(560, 820, ease_in_out(ik))
        hx = lerp(700, 540, ease_in_out(ik))
        headphones(c, hx, lerp(1420, 1500, ik), hw, k.t, glow_a=0.4 + 0.4 * ik, shine=(k.lt - 2.6) / 0.7)
        if ck > 0 and ik < 0.3:
            usb_c(c, lerp(-200, 200, ease_out(ck)) - 900 * ease_in_out(ik / 0.3), 1300, 0.8, ck)
    big_text(["CARGA", "EN", "2", "HORAS"], 290, prog(k.lt, k.w(1) - 0.1, k.w(4) + 0.2) * (1 - prog(k.lt, k.w(8), k.w(9))), size=120,
             cols=("#ffffff", "#ffffff", GOLD, GOLD), stroke=INK, rot=-3)
    big_text(["USB", "TIPO", "C"], 450, prog(k.lt, k.w(6) - 0.1, k.w(7) + 0.2) * (1 - prog(k.lt, k.w(8), k.w(9))), size=120,
             cols=("#2fe07a", "#ffffff", "#2fe07a"), stroke=INK, rot=-3)
    big_text(["AÍSLAN", "EL", "RUIDO"], 300, prog(k.lt, k.w(9) - 0.1, k.w(11) + 0.2), size=140, cols=("#ffffff", "#ffffff", RED),
             stroke=INK, rot=3)
    return punch(k, (3, 7, 9), lerp(1.0, 1.1, ease_in_out(clamp(k.lt / max(k.D, .1))))), 540, 1050, 0, draw


def s5(k):  # Esta Navidad… ¡que suene al MÁXIMO! Con Otto's
    lk = prog(k.lt, k.w(6) - 0.2, k.w(7) + 0.2)

    def draw(c):
        city(c, k.t)
        snow(c, k.t, 110, 12, 130)
        pedestal(c, 540, 1500, 720, k.t)
        headphones(c, 540, 1500, 600, k.t, glow_a=0.8, spin=0.25 * math.sin(k.lt * 1.4), shine=((k.lt - 0.3) % 1.6) / 0.8)
        sparkles(c, 540, 1180, 440, k.t, 18, 9)
        for i in range(8):  # fuegos artificiales
            ft = (k.lt * 0.9 + i * 0.37) % 1.4
            if ft < 1:
                fx, fy = 100 + (i * 263) % 880, 300 + (i * 157) % 500
                for j in range(14):
                    a = j / 14 * 2 * math.pi
                    d = ease_out(ft) * 120
                    oval(c, fx + math.cos(a) * d, fy + math.sin(a) * d + 40 * ft * ft, 6, 6,
                         P([GOLD, RED, GREEN, "#ffffff"][i % 4], alpha=1 - ft))
    big_text(["ESTA"], 150, prog(k.lt, k.w(0) - 0.1, k.w(0) + 0.2), size=90, cols=("#ffffff",), stroke=INK, rot=-3)
    big_text(["NAVIDAD"], 300, prog(k.lt, k.w(1) - 0.1, k.w(1) + 0.3), size=165, cols=(RED,), stroke="#ffffff", rot=-3, shake=3)
    big_text(["¡QUE", "SUENE", "AL", "MÁXIMO!"], 450, prog(k.lt, k.w(2) - 0.1, k.w(5) + 0.2), size=110,
             cols=("#ffffff", "#ffffff", GOLD, GOLD), stroke=INK, rot=-3)

    def lg(c):
        if lk <= 0:
            return
        s = back_out(clamp(lk), 1.6)
        c.save()
        c.translate(540, 1560)
        c.scale(s, s)
        logo(c, 0, 0, 640, card=True)
        c.restore()
    OVER.append(lg)
    return punch(k, (1, 5, 7), lerp(1.05, 0.98, ease_out(clamp(k.lt / max(k.D, .1))))), 540, 1050, 0, draw


SCENES = [s0, s1, s2, s3, s4, s5]
N.SCENES[:] = SCENES
N.WHIP.clear()
N.WHIP.update({2, 3, 4, 5})


def render_frame(c, t, vo, phr, total):
    N.D.VO = vo
    si = max(i for i, s in enumerate(vo) if s["start"] <= t) if t >= 0 else 0
    c.clear(R.hexc("#000000"))
    k = R.Ctx(vo, si, t)
    blur, dx = 0.0, 0.0
    if si in N.WHIP and k.lt < 0.22:
        q = 1 - ease_out(k.lt / 0.22)
        blur, dx = 70 * q, 300 * q * (1 if si % 2 else -1)
    if blur > 0.3:
        p = skia.Paint()
        p.setImageFilter(skia.ImageFilters.Blur(blur, blur * 0.06, skia.TileMode.kClamp))
        c.saveLayer(None, p)
    c.save()
    c.translate(dx, 0)
    N.render_scene(c, si, k)
    c.restore()
    if blur > 0.3:
        c.restore()
    if si == 1 and k.lt < 0.18:  # destello: de gris a color
        c.drawRect(RECT(0, 0, W, H), P("#ffffff", alpha=0.85 * (1 - k.lt / 0.18)))
    for fn in OVER:
        fn(c)
    R.vignette(c, 0.25)
    if not (si == 5 and k.lt > k.w(6) - 0.2):
        N.draw_subs(c, t, phr)
    draw_watermark(c)


def draw_watermark(c):
    f = F(R.RES.semi, 30)
    txt = "@ottos_kiosco"
    w = f.measureText(txt)
    c.drawString(txt, 540 - w / 2, 1830, f, P(INK, "stroke", 6, alpha=0.6))
    c.drawString(txt, 540 - w / 2, 1830, f, P("#ffffff", alpha=0.95))


def install():
    N.install()
    R.SCENES = SCENES
    R.render_frame = render_frame
    R.draw_watermark = draw_watermark


if __name__ == "__main__":
    install()
    R.main()
