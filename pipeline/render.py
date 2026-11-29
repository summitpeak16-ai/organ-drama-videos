"""Organ Drama renderer v2: flat 2D vector, black outlines, cel shading, talking organs."""
import json, math, sys, os, subprocess
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
B = os.environ.get("OD_BUILD", "build")
TL = json.load(open(f"{B}/timeline.json"))
LINES = TL["lines"]
KEY = set(TL["keywords"])
STEPS = TL.get("steps", {})
OW = float(os.environ.get("OD_OW", 8))

ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/" + [f for f in os.listdir("/usr/share/fonts/truetype/google-fonts/ofl/anton") if f.endswith(".ttf")][0]
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def mont(size, weight=b"Black"):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(MONT, size)
        try: f.set_variation_by_name(weight)
        except Exception: pass
        _fc[k] = f
    return _fc[k]
def anton(size):
    k = ("a", size)
    if k not in _fc: _fc[k] = ImageFont.truetype(ANTON, size)
    return _fc[k]

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def dark(h, f=0.78):
    r, g, b, _ = hexc(h); return "#%02X%02X%02X" % (int(r * 255 * f), int(g * 255 * f), int(b * 255 * f))
def light(h, f=0.45):
    r, g, b, _ = hexc(h); return "#%02X%02X%02X" % tuple(int((v + (1 - v) * f) * 255) for v in (r, g, b))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def back(x):
    x = max(0, min(1, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- speech ----------------
def line_at(t):
    for ln in LINES:
        if ln["start"] <= t < ln["start"] + ln["dur"]: return ln
    return None
def mouth(who, t):
    ln = line_at(t)
    if not ln or ln["who"] != who: return 0.0
    i = int((t - ln["start"]) * FPS); e = ln["env"]
    return e[i] if i < len(e) else 0.0
def talking(who, t):
    ln = line_at(t); return bool(ln and ln["who"] == who)
def line(i): return next(l for l in LINES if l["id"] == i)
def prog(i, t): l = line(i); return (t - l["start"]) / l["dur"]

# ---------------- primitives ----------------
def stroke(c, lw=OW, col=(0, 0, 0)):
    c.set_source_rgb(*col); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def fill_stroke(c, col, lw=OW):
    c.set_source_rgba(*hexc(col)); c.fill_preserve(); stroke(c, lw)
def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(max(rx, 0.01), max(ry, 0.01)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def shaded(c, path, col, lw=OW, sh=(16, 16), hl=True):
    """Cel-shaded fill: base, darker crescent bottom-right, soft highlight top-left, black outline."""
    path(c); c.save(); c.clip()
    c.set_source_rgba(*hexc(dark(col))); c.paint()
    c.save(); c.translate(-sh[0], -sh[1]); path(c); c.set_source_rgba(*hexc(col)); c.fill(); c.restore()
    c.restore()
    if hl:
        x1, y1, x2, y2 = (path(c), c.fill_extents())[1]; c.new_path()
        c.save(); path(c); c.clip()
        ellipse(c, x1 + (x2 - x1) * 0.28, y1 + (y2 - y1) * 0.22, (x2 - x1) * 0.12, (y2 - y1) * 0.07)
        c.set_source_rgba(1, 1, 1, 0.45); c.fill(); c.restore()
    path(c); stroke(c, lw)

def limb(c, pts, w, col, hand=None, hand_r=None, skin=None):
    """Bendy stick limb: quadratic through elbow, outlined, with round hand."""
    (x0, y0), (xm, ym), (x1, y1) = pts
    for lw, cc in ((w + 2 * OW, "#000000"), (w, col)):
        c.move_to(x0, y0); c.curve_to(xm, ym, xm, ym, x1, y1)
        c.set_source_rgba(*hexc(cc)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if hand:
        ellipse(c, x1, y1, hand_r or w * 0.75, hand_r or w * 0.75); fill_stroke(c, skin or col, OW * 0.8)

def blink(t, seed=0):
    return 0.08 if ((t + seed * 1.37) % 3.1) < 0.11 else 1.0

def face(c, x, y, s, t, who, mood="happy", look=(0, 0), lashes=False, seed=0, sweat=False, cheeks=True, cheek_col="#FF8FA3"):
    c.save(); c.translate(x, y); c.scale(s, s)
    op = mouth(who, t); bl = blink(t, seed)
    wide = mood in ("panic", "shock"); sleepy = mood == "sleepy"
    if cheeks:
        for side in (-1, 1):
            ellipse(c, side * 78, 40, 24, 13); c.set_source_rgba(*hexc(cheek_col, 0.55)); c.fill()
    for side in (-1, 1):
        ex = side * 46
        rx, ry = (31, 38) if wide else (27, 33)
        if sleepy: ry = 14
        if bl < 0.5:
            c.move_to(ex - rx, 2); c.curve_to(ex - rx / 2, 14, ex + rx / 2, 14, ex + rx, 2); stroke(c, 6)
        else:
            ellipse(c, ex, 0, rx, ry); fill_stroke(c, "#FFFFFF", 5.5)
        if bl > 0.5:
            pr = 11 if wide else 15
            px, py = ex + look[0] * 9, (7 if sleepy else 5) + look[1] * 9
            ellipse(c, px, py, pr, pr if not sleepy else 7); c.set_source_rgb(0.1, 0.07, 0.08); c.fill()
            if not sleepy:
                ellipse(c, px - pr * 0.35, py - pr * 0.4, pr * 0.38, pr * 0.38); c.set_source_rgb(1, 1, 1); c.fill()
                ellipse(c, px + pr * 0.4, py + pr * 0.35, pr * 0.18, pr * 0.18); c.set_source_rgb(1, 1, 1); c.fill()
        c.set_line_width(7.5)
        if mood == "angry":    c.move_to(ex - 28 * side, -50); c.line_to(ex + 22 * side, -38)
        elif mood == "panic":  c.move_to(ex - 22 * side, -52); c.line_to(ex + 22 * side, -64)
        elif mood == "sass":   c.move_to(ex - 24, -48 - (8 if side == 1 else 0)); c.line_to(ex + 24, -52 - (12 if side == 1 else 0))
        elif mood == "sleepy": c.move_to(ex - 22, -28); c.line_to(ex + 22, -28)
        elif mood == "worried": c.move_to(ex - 22 * side, -42); c.line_to(ex + 20 * side, -54)
        else:                  c.move_to(ex - 22, -50); c.curve_to(ex - 8, -60, ex + 8, -60, ex + 22, -50)
        stroke(c, 7.5)
        if lashes and bl > 0.5:
            for k in range(3):
                a = -math.pi / 2 + side * (0.25 + k * 0.32)
                c.move_to(ex + rx * math.cos(a), ry * math.sin(a)); c.line_to(ex + (rx + 14) * math.cos(a), (ry + 14) * math.sin(a))
            stroke(c, 5)
    my = 62
    mw, mh = 30 + 8 * op, 6 + 36 * op
    if wide: mh = max(mh, 22); mw = max(mw, 30)
    if mh < 10:
        if mood in ("angry", "sleepy", "worried"):
            c.move_to(-24, my + 4); c.curve_to(-8, my - 6, 8, my - 6, 24, my + 4); stroke(c, 7)
        else:
            c.move_to(-mw, my - 8); c.curve_to(-mw / 2, my + 16, mw / 2, my + 16, mw, my - 8); stroke(c, 7)
    else:
        c.save(); c.translate(0, my)
        c.move_to(-mw, -mh * 0.35); c.curve_to(-mw * 0.6, -mh * 0.6, mw * 0.6, -mh * 0.6, mw, -mh * 0.35)
        c.curve_to(mw * 1.05, mh * 0.8, -mw * 1.05, mh * 0.8, -mw, -mh * 0.35); c.close_path()
        c.save(); c.set_source_rgba(*hexc("#5E1622")); c.fill_preserve(); c.clip()
        ellipse(c, 0, mh * 0.55, mw * 0.65, mh * 0.45); c.set_source_rgba(*hexc("#F2708A")); c.fill()
        c.rectangle(-mw * 0.55, -mh * 0.6, mw * 1.1, mh * 0.28); c.set_source_rgb(1, 1, 1); c.fill()
        c.restore()
        c.move_to(-mw, -mh * 0.35); c.curve_to(-mw * 0.6, -mh * 0.6, mw * 0.6, -mh * 0.6, mw, -mh * 0.35)
        c.curve_to(mw * 1.05, mh * 0.8, -mw * 1.05, mh * 0.8, -mw, -mh * 0.35); c.close_path(); stroke(c, 6)
        c.restore()
    if sweat:
        ph = (t * 1.3 + seed * 0.3) % 1
        c.save(); c.translate(98, -40 + ph * 50)
        c.move_to(0, -20); c.curve_to(16, 2, 13, 16, 0, 16); c.curve_to(-13, 16, -16, 2, 0, -20); c.close_path()
        fill_stroke(c, "#8FD3FF", 4.5); ellipse(c, -4, 4, 3, 5); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()
    c.restore()

# ---------------- backgrounds ----------------
def body_bg(c, t, heat=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#6E1F2C")[:3]); g.add_color_stop_rgb(1, *hexc("#A9414F")[:3])
    c.set_source(g); c.paint()
    for i, (x, y, r) in enumerate([(110, 260, 150), (990, 560, 210), (80, 1450, 230), (1010, 1660, 190), (540, 1900, 280), (880, 110, 150), (300, 760, 90)]):
        rr = r * (1 + 0.05 * math.sin(t * 1.2 + i))
        ellipse(c, x, y, rr, rr * 0.82); c.set_source_rgba(*hexc("#C25462", 0.38)); c.fill()
        ellipse(c, x - rr * 0.25, y - rr * 0.25, rr * 0.35, rr * 0.25); c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    for i in range(14):  # floating particles
        px = (i * 173 + t * (12 + i % 5 * 6)) % W; py = (i * 311 - t * (20 + i % 4 * 8)) % H
        ellipse(c, px, py, 5 + i % 3 * 3, 5 + i % 3 * 3); c.set_source_rgba(1, 0.85, 0.85, 0.18); c.fill()
    rg = cairo.RadialGradient(W / 2, H * 0.45, 300, W / 2, H * 0.45, 1250)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0.15, 0, 0.03, 0.55)
    c.set_source(rg); c.paint()
    if heat > 0: c.set_source_rgba(1, 0.35, 0.1, 0.22 * heat); c.paint()

# ---------------- stomach ----------------
STOM = [("m", -60, -210), ("c", -270, -240, -320, 50, -150, 180), ("c", -10, 270, 210, 230, 255, 80),
        ("c", 285, 0, 265, -45, 220, -70), ("c", 150, -20, 50, 20, 20, -70), ("c", 5, -120, 25, -180, 40, -210)]
INLET = (-10, -212)
def stom_path(c, k=1.0, oy=0.0):
    for op in STOM:
        v = [p * k for p in op[1:]]
        v = [vv + (oy if i % 2 else 0) for i, vv in enumerate(v)]
        (c.move_to if op[0] == "m" else c.curve_to)(*v)
    c.close_path()

def draw_stomach(c, M0, X, Y, S, rot, t, mood="happy", bloat=0.0, look=(0, 0), sweat=False, squash=0.0,
                 level=None, foods=(), arms="idle", face_on=True, face_local=(-60, -20), face_rot=None):
    """Stomach seen in cut-away: outer wall + inner cavity with liquid kept level by gravity (world space)."""
    sx = S * (1 + 0.1 * bloat + 0.06 * squash); sy = S * (1 + 0.08 * bloat - 0.05 * squash)
    c.save(); c.translate(X, Y); c.rotate(rot); c.scale(sx, sy)
    # arms behind body
    wave = math.sin(t * 5)
    if arms == "idle": la, ra = (-330, 40 + 20 * wave), (330, 150 - 15 * wave)
    elif arms == "panic": la, ra = (-360, -150 + 40 * math.sin(t * 14)), (360, -80 + 40 * math.sin(t * 13))
    elif arms == "wave": la, ra = (-330, 60), (330, -160 + 60 * math.sin(t * 8))
    else: la, ra = (-340, 120), (330, 160)
    limb(c, [(-230, 40), (-300, la[1] * 0.4 + 40), la], 26 / S * 0.9, "#E88289", hand=True, hand_r=26)
    limb(c, [(230, 80), (310, ra[1] * 0.3 + 100), ra], 26 / S * 0.9, "#E88289", hand=True, hand_r=26)
    shaded(c, lambda cc: stom_path(cc), "#E88289", OW / S * 1.0, sh=(22, 22))
    # cavity
    stom_path(c, 0.8, 18); c.set_source_rgba(*hexc("#F7C3C6")); c.fill_preserve()
    c.save(); c.clip()
    for k in range(6):
        c.move_to(-200 + k * 70, 120); c.curve_to(-180 + k * 70, 80, -160 + k * 70, 160, -140 + k * 70, 120)
        c.set_source_rgba(*hexc("#E39AA0", 0.8)); c.set_line_width(5); c.stroke()
    # liquid in world space (stays level)
    if level is not None:
        c.save(); c.set_matrix(M0)
        c.move_to(-200, H + 200); c.line_to(-200, level)
        for xx in range(-200, W + 240, 40):
            c.line_to(xx, level + 9 * math.sin(xx * 0.03 + t * 4))
        c.line_to(W + 200, H + 200); c.close_path()
        c.set_source_rgba(*hexc("#9BE15D", 0.92)); c.fill()
        for i in range(10):
            bx = X - 250 + (i * 61) % 520; by = level + 40 + ((i * 47 + t * 60) % 160)
            ellipse(c, bx, by, 8, 8); c.set_source_rgba(*hexc("#D8FFB0", 0.8)); c.fill()
        c.move_to(-200, level)
        for xx in range(-200, W + 240, 40): c.line_to(xx, level + 9 * math.sin(xx * 0.03 + t * 4))
        c.set_source_rgba(*hexc("#4E8C25")); c.set_line_width(5); c.stroke()
        for kind, fx in foods:
            draw_food(c, kind, X + fx, level + 8 * math.sin(t * 3 + fx), 0.7, 0.2 * math.sin(t * 2 + fx))
        c.restore()
    c.restore()
    stom_path(c, 0.8, 18); stroke(c, 5 / S, (0.55, 0.2, 0.25))
    # pylorus stub
    for lw, col in ((64, "#000000"), (48, "#E88289")):
        c.move_to(222, -72); c.line_to(300, -122); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    if face_on:
        c.save(); c.translate(X, Y); c.rotate(rot)
        fxp, fyp = face_local[0] * sx, face_local[1] * sy
        c.translate(fxp, fyp); c.rotate((rot * 0.6 if face_rot is None else face_rot) - rot)
        face(c, 0, 0, S * 1.2, t, "stomach", mood, look, sweat=sweat, seed=0)
        c.restore()

def world_pt(X, Y, S, rot, bloat, p):
    sx = S * (1 + 0.1 * bloat); sy = S * (1 + 0.08 * bloat)
    px, py = p[0] * sx, p[1] * sy
    return (X + px * math.cos(rot) - py * math.sin(rot), Y + px * math.sin(rot) + py * math.cos(rot))

def tube(c, pts, w, col, lining=True):
    for lw, cc in ((w + 2 * OW, "#000000"), (w, col), (w * 0.38, light(col, 0.35))):
        if cc != "#000000" and cc != col and not lining: continue
        c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3])
        c.set_source_rgba(*hexc(cc, 1 if cc != light(col, 0.35) else 0.5)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke()

def bez(pts, u):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts; v = 1 - u
    return (v**3 * x0 + 3 * v * v * u * x1 + 3 * v * u * u * x2 + u**3 * x3, v**3 * y0 + 3 * v * v * u * y1 + 3 * v * u * u * y2 + u**3 * y3)

def draw_valve(c, x, y, rot, t, mood="sleepy", openness=0.0, s=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    shaded(c, lambda cc: ellipse(cc, 0, 0, 92, 32 + 16 * openness), "#C94B5B", 6, sh=(8, 8), hl=False)
    ellipse(c, 0, 0, 52, 8 + 18 * openness); fill_stroke(c, "#4A0F1A", 5)
    def cap(cc): cc.move_to(-48, -34); cc.line_to(48, -34); cc.line_to(38, -78); cc.line_to(-38, -78); cc.close_path()
    shaded(c, cap, "#2F4A8A", 5, sh=(6, 6), hl=False)
    rrect(c, -64, -40, 128, 16, 8); fill_stroke(c, "#1C2E5A", 5)
    ellipse(c, 0, -58, 11, 11); fill_stroke(c, "#F7D046", 4)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    face(c, 0, 88 * s, 0.6 * s, t, "valve", mood, seed=2, cheeks=False)
    c.restore()

def draw_acid(c, x, y, s, t, mood="sass", look=(0, 0), squeeze=0.0, arms=True):
    c.save(); c.translate(x, y); c.scale(s * (1 - 0.35 * squeeze), s * (1 + 0.4 * squeeze))
    wob = math.sin(t * 6) * 5
    def body(cc):
        cc.move_to(0, -100 - wob); cc.curve_to(42, -62, 88, -30, 88, 22); cc.curve_to(88, 72, 46, 95, 0, 95)
        cc.curve_to(-46, 95, -88, 72, -88, 22); cc.curve_to(-88, -30, -42, -62, 0, -100 - wob); cc.close_path()
    if arms:
        sw = math.sin(t * 7) * 25
        limb(c, [(-70, 30), (-120, 10), (-140, -30 + sw)], 14, "#7CC943", hand=True, hand_r=15)
        limb(c, [(70, 30), (125, 40), (140, -10 - sw)], 14, "#7CC943", hand=True, hand_r=15)
    shaded(c, body, "#9BE15D", OW / s, sh=(14, 14))
    for k, (bx, by) in enumerate([(52, 62), (-56, 52)]):
        r = 7 + 3 * math.sin(t * 4 + k); ellipse(c, bx, by, r, r); c.set_source_rgba(*hexc("#D8FFB0")); c.fill()
    c.restore()
    face(c, x, y + 10 * s, 0.6 * s, t, "acid", mood, look, lashes=True, seed=1, cheek_col="#FF7FA0")

def draw_food(c, kind, x, y, s, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if kind == "turkey":
        for lw, col in ((30, "#000000"), (16, "#FFF8E8")):
            c.move_to(30, -10); c.line_to(95, -40); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for dx, dy in ((100, -54), (108, -30)): ellipse(c, dx, dy, 15, 15); fill_stroke(c, "#FFF8E8", 5)
        shaded(c, lambda cc: ellipse(cc, -20, 10, 72, 54), "#C8823A", 6, sh=(10, 10))
    elif kind == "pie":
        def wedge(cc): cc.move_to(-75, 40); cc.line_to(80, 40); cc.line_to(0, -85); cc.close_path()
        shaded(c, wedge, "#E07B39", 6, sh=(8, 8), hl=False)
        rrect(c, -78, 36, 162, 24, 10); fill_stroke(c, "#F2B35A", 6)
        ellipse(c, 6, -36, 28, 17); fill_stroke(c, "#FFFFFF", 5)
    else:
        for dx, dy, r in ((-30, 0, 38), (20, -18, 34), (30, 22, 32), (-8, 28, 30)):
            shaded(c, lambda cc, dx=dx, dy=dy, r=r: ellipse(cc, dx, dy, r, r * 0.85), "#B5793F", 5, sh=(6, 6), hl=False)
        for dx, dy in ((-20, -6), (24, 8), (0, 30)): ellipse(c, dx, dy, 6, 6); c.set_source_rgba(*hexc("#4F8A3A")); c.fill()
    c.restore()

def flame(c, x, y, s, t, seed=0):
    f = 1 + 0.18 * math.sin(t * 15 + seed * 2)
    c.save(); c.translate(x, y); c.scale(s, s * f)
    for col, k in (("#F25C2A", 1.0), ("#FFC23D", 0.6), ("#FFF2B0", 0.3)):
        c.move_to(0, -95 * k); c.curve_to(44 * k, -42 * k, 54 * k, 12 * k, 0, 42 * k)
        c.curve_to(-54 * k, 12 * k, -44 * k, -42 * k, 0, -95 * k); c.close_path()
        c.set_source_rgba(*hexc(col)); c.fill_preserve(); stroke(c, 5 if k == 1 else 0.01)
    c.restore()

def arrow(c, x0, y0, x1, y1, col="#FFE14D", w=26):
    a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    c.save(); c.translate(x0, y0); c.rotate(a)
    def shp(cc):
        cc.move_to(0, -w / 2); cc.line_to(L - w * 1.6, -w / 2); cc.line_to(L - w * 1.6, -w * 1.25); cc.line_to(L, 0)
        cc.line_to(L - w * 1.6, w * 1.25); cc.line_to(L - w * 1.6, w / 2); cc.line_to(0, w / 2); cc.close_path()
    shp(c); fill_stroke(c, col, 6); c.restore()

# ---------------- people ----------------
SKIN = "#F5CBA7"
def head(c, x, y, s, t, who, mood, hair="#2B1D16", skin=SKIN, style="short", sweat=False, look=(0, 0), seed=5, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, skin, 6)
    shaded(c, lambda cc: ellipse(cc, 0, 0, 120, 128), skin, 7, sh=(14, 10), hl=False)
    def hp(cc):
        cc.move_to(-124, -10); cc.curve_to(-140, -170, 140, -170, 124, -10)
        if style == "short": cc.curve_to(100, -80, 20, -100, -30, -70); cc.curve_to(-70, -90, -110, -60, -124, -10)
        else: cc.curve_to(110, -60, -40, -110, -124, -10)
        cc.close_path()
    shaded(c, hp, hair, 6, sh=(8, 8), hl=False)
    c.move_to(-4, 30); c.curve_to(10, 48, 10, 52, -6, 56); stroke(c, 5)  # nose
    c.restore()
    c.save(); c.translate(x, y); c.rotate(tilt)
    face(c, 0, -8 * s, 0.78 * s, t, who, mood, look, seed=seed, sweat=sweat, cheek_col="#F19C8C")
    c.restore()

def standing_person(c, x, y, s, t, who, mood, shirt, pants="#34495E", coat=False, arm_r=None, hair="#2B1D16", skin=SKIN):
    """Origin at feet center."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for side in (-1, 1):  # legs + shoes
        limb(c, [(side * 45, -330), (side * 50, -170), (side * 50, -30)], 60, pants)
        rrect(c, side * 50 - 45 + side * 10, -44, 90, 44, 20); fill_stroke(c, "#2C2C2C", 6)
    def torso(cc): rrect(cc, -110, -640, 220, 330, 90)
    shaded(c, torso, shirt, OW, sh=(16, 0), hl=False)
    if coat:
        def ct(cc):
            cc.move_to(-115, -560); cc.curve_to(-115, -650, -60, -650, -30, -650); cc.line_to(0, -480); cc.line_to(30, -650)
            cc.curve_to(60, -650, 115, -650, 115, -560); cc.line_to(120, -280); cc.line_to(-120, -280); cc.close_path()
        shaded(c, ct, "#FFFFFF", OW, sh=(16, 0), hl=False)
        c.move_to(0, -480); c.line_to(0, -280); stroke(c, 5)
        c.move_to(-60, -640); c.curve_to(-80, -480, 50, -480, 40, -640); stroke(c, 10, (0.25, 0.27, 0.32))
        ellipse(c, -10, -495, 18, 18); fill_stroke(c, "#AAB7C4", 5)
        rrect(c, 50, -470, 46, 16, 6); fill_stroke(c, "#E74C3C", 4)
    sleeve = "#FFFFFF" if coat else shirt
    limb(c, [(-100, -600), (-150, -480), (-130, -360)], 50, sleeve, hand=True, hand_r=30, skin=skin)
    if arm_r is None: limb(c, [(100, -600), (150, -480), (130, -360)], 50, sleeve, hand=True, hand_r=30, skin=skin)
    else:
        ex, ey = 100 + 120 * math.cos(arm_r), -600 + 120 * math.sin(arm_r)
        hx, hy = ex + 120 * math.cos(arm_r - 0.6), ey + 120 * math.sin(arm_r - 0.6)
        limb(c, [(100, -600), (ex, ey), (hx, hy)], 50, sleeve, hand=True, hand_r=30, skin=skin)
    rrect(c, -34, -680, 68, 50, 14); fill_stroke(c, skin, 6)
    c.restore()
    head(c, x, y - 790 * s, s, t, who, mood, hair=hair, skin=skin)

# ---------------- UI overlays (PIL) ----------------
def chunks_for(ln):
    words = ln["text"].split(); groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or len(" ".join(cur)) > 11 or w[-1] in ",.!?": groups.append(cur); cur = []
    if cur: groups.append(cur)
    if ln.get("words"):
        ws = ln["words"]; ns = sum(len(g) for g in groups); nw = len(ws)
        starts = [ws[min(nw - 1, int(i * nw / ns))][1] for i in range(ns)]
        out, k = [], 0
        for g in groups: out.append([starts[k], None, g]); k += len(g)
        for i in range(len(out)): out[i][1] = out[i + 1][0] if i + 1 < len(out) else ws[-1][2] + 0.25
        return [tuple(o) for o in out]
    tot = sum(len(" ".join(g)) + 2 for g in groups); out, acc = [], 0.0
    for g in groups:
        d = (len(" ".join(g)) + 2) / tot * ln["dur"]; out.append((ln["start"] + acc, ln["start"] + acc + d, g)); acc += d
    return out
CHUNKS = [ch for ln in LINES if ln["scene"] != "endcard" for ch in chunks_for(ln)]

def draw_caption(img, t):
    for st, en, g in CHUNKS:
        if st <= t < en:
            d = ImageDraw.Draw(img)
            sc = back((t - st) / 0.12) if t - st < 0.12 else 1.0
            font = anton(max(10, int(138 * (0.72 + 0.28 * sc))))
            raw = [w.upper().replace("’", "'") for w in g]
            keys = [w.strip(",.!?\"").upper() for w in g]
            widths = [d.textlength(w + " ", font=font) for w in raw]
            x = W / 2 - sum(widths) / 2 + d.textlength(" ", font=font) / 2; y = 1440
            for w, wd, k in zip(raw, widths, keys):
                col = (255, 225, 77) if k in KEY else (255, 255, 255)
                d.text((x + 7, y + 9), w, font=font, fill=(0, 0, 0), stroke_width=13, stroke_fill=(0, 0, 0))
                d.text((x, y), w, font=font, fill=col, stroke_width=12, stroke_fill=(0, 0, 0))
                x += wd
            return

def label(img, text, x, y, size=44, bg=(255, 255, 255), fg=(20, 20, 20)):
    d = ImageDraw.Draw(img); f = mont(size); tw = d.textlength(text, font=f)
    d.rounded_rectangle((x - tw / 2 - 24, y - size * 0.72, x + tw / 2 + 24, y + size * 0.78), radius=20, fill=bg, outline=(0, 0, 0), width=6)
    d.text((x - tw / 2, y - size * 0.64), text, font=f, fill=fg)

def step_tag(img, scene, t, start):
    txt = STEPS.get(scene)
    if not txt: return
    sc = back((t - start) / 0.35)
    if sc <= 0.02: return
    d = ImageDraw.Draw(img); f = mont(max(8, int(46 * sc))); tw = d.textlength(txt, font=f)
    x, y = W / 2, 270
    d.rounded_rectangle((x - tw / 2 - 30, y - 38 * sc, x + tw / 2 + 30, y + 42 * sc), radius=40, fill=(20, 20, 20), outline=(255, 225, 77), width=5)
    d.text((x - tw / 2, y - 30 * sc), txt, font=f, fill=(255, 225, 77))

def body_map(c, x, y, t, lying=0.0):
    """Little 'where in the body' inset: person silhouette with glowing stomach."""
    rrect(c, x, y, 230, 280, 26); fill_stroke(c, "#FFFFFF", 6)
    c.save(); c.translate(x + 115, y + 160); c.rotate(-math.pi / 2 * lying); c.scale(0.9, 0.9)
    ellipse(c, 0, -95, 34, 34); c.set_source_rgba(*hexc("#B9C3CC")); c.fill()
    rrect(c, -42, -60, 84, 120, 30); c.fill()
    for sd in (-1, 1): rrect(c, sd * 26 - 14, 50, 28, 70, 12); c.fill()
    c.move_to(-4, -60); c.line_to(-4, -10); c.set_source_rgba(*hexc("#F7A1A1")); c.set_line_width(10); c.stroke()
    pul = 1 + 0.15 * math.sin(t * 6)
    ellipse(c, 4, 6, 24 * pul, 18 * pul); c.set_source_rgba(*hexc("#E74C3C")); c.fill()
    c.restore()

# ---------------- scenes ----------------
def sc_feast(c, M0, t, ops):
    body_bg(c, t)
    p = prog("L1", t); bloat = ease(p * 1.2)
    X, Y, S = 545, 930, 1.3
    ix, iy = world_pt(X, Y, S, 0, bloat, INLET)
    pts = [(ix + 10, -60), (ix + 10, 220), (ix, iy - 220), (ix, iy + 10)]
    tube(c, pts, 120, "#F7A1A1")
    kinds = ("turkey", "stuffing", "pie"); landed = []
    for j, kind in enumerate(kinds):
        st = 0.02 + j * 0.25; q = (p - st) / 0.24
        if 0 <= q <= 1:
            fx, fy = bez(pts, min(1, q ** 1.4)); draw_food(c, kind, fx, fy, 0.75, q * 3)
        if q > 1: landed.append((kind, [-120, 10, 140][j]))
    squash = max(0, 1 - ((p * 11) % 2.75) * 1.3) if p < 0.9 else 0
    draw_stomach(c, M0, X, Y, S, math.sin(t * 2) * 0.02, t, "shock" if p > 0.45 else "happy", bloat, look=(0, -1),
                 squash=squash, level=Y + 150 * S - 60 * bloat, foods=landed, arms="panic" if p > 0.55 else "idle")
    body_map(c, 820, 360, t, 0)
    ops.append(lambda im: (label(im, "STOMACH", 545, 1290, 44), label(im, "WHERE?", 935, 680, 30, bg=(255, 225, 77))))

def sc_alert(c, M0, t, ops):
    on = int(t * 4) % 2 == 0
    c.set_source_rgba(*hexc("#C0392B" if on else "#9B2420")); c.paint()
    c.save(); c.translate(540, 950)
    for k in range(12):
        a = t * 0.8 + k * math.pi / 6; c.move_to(0, 0); c.arc(0, 0, 1500, a, a + 0.2); c.close_path(); c.set_source_rgba(1, 1, 1, 0.07); c.fill()
    c.restore()
    for yy in (0, H - 110):
        c.rectangle(0, yy, W, 110); c.set_source_rgba(*hexc("#F7D046")); c.fill()
        for k in range(-2, 14):
            x0 = k * 110 + (t * 120) % 110
            c.move_to(x0, yy); c.line_to(x0 + 55, yy); c.line_to(x0 - 5, yy + 110); c.line_to(x0 - 60, yy + 110); c.close_path(); c.set_source_rgb(0.08, 0.08, 0.08); c.fill()
    bx, by = 520, 930 + math.sin(t * 5) * 10
    c.save(); c.translate(bx, by)
    limb(c, [(-200, 120), (-280, 220), (-250, 330)], 26, "#F4A6B8", hand=True, hand_r=26)
    def brain(cc):
        cc.move_to(-260, 60)
        for seg in [(-340, -80, -220, -260, -80, -235), (-20, -320, 190, -310, 255, -180), (370, -120, 345, 100, 230, 150), (120, 230, -140, 230, -260, 60)]:
            cc.curve_to(*seg)
        cc.close_path()
    shaded(c, brain, "#F4A6B8", OW, sh=(20, 20))
    c.set_source_rgba(*hexc("#C46A84")); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for seg in [(-205, -120, -150, -185, -90, -90, -30, -165), (40, -230, 95, -145, 155, -205, 205, -125), (130, 0, 175, -40, 225, 20, 265, -20), (-235, -10, -190, -60, -150, 0, -110, -30)]:
        c.move_to(seg[0], seg[1]); c.curve_to(*seg[2:]); c.stroke()
    c.move_to(0, -255); c.curve_to(-20, -160, 20, -110, 0, -60); c.stroke()
    c.restore()
    face(c, bx - 20, by + 30, 1.05, t, "brain", "angry" if mouth("brain", t) > 0.5 else "shock", seed=3)
    c.save(); c.translate(bx + 270, by + 130); c.rotate(-0.35)
    def mega(cc): cc.move_to(0, -32); cc.line_to(160, -95); cc.line_to(160, 95); cc.line_to(0, 32); cc.close_path()
    shaded(c, mega, "#ECEFF1", OW, sh=(0, 14), hl=False)
    ellipse(c, 160, 0, 26, 95); fill_stroke(c, "#B0BEC5")
    rrect(c, -44, -32, 50, 64, 14); fill_stroke(c, "#E74C3C")
    c.restore()
    limb(c, [(bx + 200, by + 100), (bx + 220, by + 190), (bx + 255, by + 150)], 26, "#F4A6B8", hand=True, hand_r=26)
    if mouth("brain", t) > 0.25:
        c.save(); c.translate(bx + 470, by + 60)
        for k in range(3):
            r = 40 + k * 42 + (t * 200) % 42; c.arc(0, 0, r, -0.6, 0.6); c.set_source_rgba(1, 1, 1, 0.85 - k * 0.25); c.set_line_width(10); c.stroke()
        c.restore()
    # thought bubble: person lying on couch
    pop = back((t - line("L2")["start"] + 0.3) / 0.35)
    def ban(im, pop=pop):
        f = mont(max(8, int(118 * pop))); d = ImageDraw.Draw(im); tx = "BODY ALERT!"; tw = d.textlength(tx, font=f)
        d.text((540 - tw / 2, 370), tx, font=f, fill=(255, 225, 77), stroke_width=13, stroke_fill=(0, 0, 0))
        label(im, "BRAIN", 520, 1240, 40)
    ops.append(ban)

def sc_tilt(c, M0, t, ops):
    body_bg(c, t)
    tilt = ease(prog("L3", t) * 1.1)
    rot = lerp(0, -1.2, tilt) + math.sin(t * 2) * 0.015
    X, Y, S = lerp(545, 600, tilt), lerp(930, 1000, tilt), 1.25
    ix, iy = world_pt(X, Y, S, rot, 1.0, INLET)
    l4, l5, l6 = line("L4"), line("L5"), line("L6")
    sq = ease((t - (l6["start"] + l6["dur"] * 0.45)) / (l6["dur"] * 0.55 + 0.4))
    pts = [(ix * 0.35 + 300, -60), (ix * 0.35 + 300, 260), (ix - 80, iy - 240), (ix, iy)]
    tube(c, pts, 120, "#F7A1A1")
    # liquid: rises toward inlet as the stomach tips
    lvl = lerp(Y + 150 * S, iy + 60, tilt)
    draw_stomach(c, M0, X, Y, S, rot, t, "panic" if t > line("L3")["start"] else "shock", 1.0, look=(-0.6, -0.6),
                 sweat=True, level=lvl, foods=[("turkey", -40), ("pie", 120)], arms="panic" if tilt > 0.2 else "idle",
                 face_local=(lerp(-60, 140, tilt), lerp(-20, 70, tilt)))
    # acid: pops from the pool, slides to the valve, squeezes up the tube
    a_in = back((t - l4["start"] + 0.3) / 0.5) if t > l4["start"] - 0.3 else 0
    m = ease((t - l4["start"] - 0.6) / 1.4)
    ax, ay = lerp(X + 120, ix + 140, m), lerp(lvl - 60, iy + 30, m)
    if sq > 0:
        ax, ay = bez(pts, 1 - 0.28 * sq) if sq < 1 else bez(pts, 0.72)
        ax = lerp(ix + 140, ax, min(1, sq * 1.5)); ay = lerp(iy + 30, ay, min(1, sq * 1.5))
    vm = "angry" if t > l5["start"] else "sleepy"
    if sq > 0.3: vm = "panic"
    open_ = 0.2 + 0.8 * math.sin(min(1, sq) * math.pi) if sq > 0 else 0.2
    if sq < 0.5: draw_valve(c, ix, iy, rot, t, vm, open_)
    if a_in > 0.01:
        draw_acid(c, ax, ay, 0.85 * a_in, t, "sass" if sq < 0.2 else "happy", look=(-1, -0.6), squeeze=math.sin(min(1, sq) * math.pi) * 0.8)
    if sq >= 0.5: draw_valve(c, ix, iy, rot, t, vm, open_)
    if sq > 0.2:
        a1, a2 = bez(pts, 0.95), bez(pts, 0.6); arrow(c, a1[0] + 110, a1[1], a2[0] + 110, a2[1] + 20, "#FFE14D", 24)
    body_map(c, 820, 400, t, tilt)
    def labs(im):
        if t > l5["start"] - 0.2: label(im, "VALVE", ix, iy - 175 if sq < 0.5 else iy + 200, 36, bg=(255, 225, 77))
        if a_in > 0.6: label(im, "STOMACH ACID", 300, 1290, 38, bg=(155, 225, 93))
        label(im, "LYING DOWN", 935, 720, 26, bg=(255, 225, 77))
    ops.append(labs)

def sc_esophagus(c, M0, t, ops):
    p = prog("L7", t); sh = math.sin(t * 55) * 6
    body_bg(c, t, heat=0.6 + 0.4 * p)
    c.save(); c.translate(sh, 0)
    hot = min(1, 0.45 + p)
    col = "#%02X%02X%02X" % (int(lerp(0xF7, 0xE8, hot)), int(lerp(0xA1, 0x55, hot)), int(lerp(0xA1, 0x48, hot)))
    shaded(c, lambda cc: rrect(cc, 290, -80, 500, H + 160, 130), col, OW, sh=(26, 0), hl=False)
    for k in range(10):
        yy = (k * 210 + t * 50) % (H + 200) - 100
        c.move_to(330, yy); c.curve_to(450, yy + 30, 630, yy + 30, 750, yy); c.set_source_rgba(0.5, 0.05, 0.1, 0.3); c.set_line_width(7); c.stroke()
    limb(c, [(300, 640), (200, 560), (170, 430 + 40 * math.sin(t * 15))], 30, col, hand=True, hand_r=30)
    limb(c, [(780, 640), (880, 560), (910, 430 + 40 * math.sin(t * 15 + 1))], 30, col, hand=True, hand_r=30)
    face(c, 540, 620, 1.65, t, "esophagus", "panic", look=(0, 1), seed=4, sweat=True)
    # acid wave climbing from the bottom
    lv = lerp(1500, 1180, ease(p))
    c.move_to(290, H + 100); c.line_to(290, lv)
    for xx in range(290, 800, 30): c.line_to(xx, lv + 14 * math.sin(xx * 0.04 + t * 6))
    c.line_to(790, H + 100); c.close_path(); c.set_source_rgba(*hexc("#9BE15D", 0.9)); c.fill()
    for k in range(5):
        xx = 360 + k * 90; flame(c, xx, lv - 40 + 10 * math.sin(t * 9 + k), 0.75, t, k)
    for k in range(3):
        yy = lv + 140 - ((t * 120 + k * 70) % 160); draw_acid(c, 400 + k * 140, yy, 0.38, t, "sass", look=(0, -1), arms=False)
    c.restore()
    arrow(c, 170, 1250, 170, 900, "#FFE14D", 34); arrow(c, 910, 1250, 910, 900, "#FFE14D", 34)
    ops.append(lambda im: (label(im, "FOOD PIPE (ESOPHAGUS)", 540, 380, 42), label(im, "ACID GOING UP", 540, 1300, 40, bg=(155, 225, 93))))

def sc_couch(c, M0, t, ops):
    c.set_source_rgba(*hexc("#F6E3C8")); c.paint()
    for k in range(8): c.rectangle(k * 140, 0, 70, 1350); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    c.rectangle(0, 1350, W, 570); c.set_source_rgba(*hexc("#A27A5C")); c.fill()
    c.move_to(0, 1350); c.line_to(W, 1350); stroke(c, 6)
    rrect(c, 90, 330, 300, 230, 16); fill_stroke(c, "#FFFFFF"); c.rectangle(106, 346, 268, 198); c.set_source_rgba(*hexc("#20335C")); c.fill()
    ellipse(c, 300, 400, 30, 30); c.set_source_rgba(*hexc("#FFF2B0")); c.fill()  # night moon
    # couch
    shaded(c, lambda cc: rrect(cc, 40, 900, 1000, 330, 60), "#4A7BA7", OW, sh=(0, 18), hl=False)
    for xx in (20, 900): shaded(c, lambda cc, xx=xx: rrect(cc, xx, 1060, 160, 310, 50), "#3D6890", OW, sh=(10, 10), hl=False)
    shaded(c, lambda cc: rrect(cc, 150, 1130, 790, 150, 40), "#5B8DBA", OW, sh=(0, 12), hl=False)
    # person lying: legs to right, belly, head on left armrest
    limb(c, [(560, 1090), (740, 1020), (900, 1060)], 92, "#3D405B")
    ellipse(c, 930, 1050, 50, 36); fill_stroke(c, "#FFFFFF")
    br = 1 + 0.03 * math.sin(t * 3)
    shaded(c, lambda cc: ellipse(cc, 440, 1030, 230 * br, 150 * br), "#E07A5F", OW, sh=(0, 18), hl=False)
    head(c, 200, 930, 0.72, t, "human", "panic", sweat=True, look=(1, 0), tilt=-0.25)
    glow = 0.5 + 0.5 * math.sin(t * 10)
    rg = cairo.RadialGradient(330, 975, 10, 330, 975, 160); rg.add_color_stop_rgba(0, 1, 0.3, 0.1, 0.8); rg.add_color_stop_rgba(1, 1, 0.3, 0.1, 0)
    c.set_source(rg); c.arc(330, 975, 150 + 20 * glow, 0, 2 * math.pi); c.fill()
    limb(c, [(480, 960), (420, 920), (345, 975)], 40, "#E07A5F", hand=True, hand_r=26, skin=SKIN)
    # x-ray callout: what's happening inside the chest
    c.move_to(345, 960); c.line_to(690, 740); stroke(c, 6)
    cx, cy, r = 760, 640, 190
    c.save(); ellipse(c, cx, cy, r, r); c.clip()
    c.set_source_rgba(*hexc("#7A2633")); c.paint()
    # horizontal esophagus + stomach (lying down)
    for lw, col in ((92, "#000000"), (76, "#F7A1A1")):
        c.move_to(cx - 230, cy - 20); c.line_to(cx + 40, cy - 20); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
    shaded(c, lambda cc: ellipse(cc, cx + 140, cy + 20, 120, 110), "#E88289", 6, sh=(10, 10), hl=False)
    fl = (t * 0.6) % 1
    c.rectangle(cx - 230 + (1 - fl) * 260, cy - 52, 400, 64); c.set_source_rgba(*hexc("#9BE15D", 0.95)); c.fill()
    flame(c, cx - 60, cy - 70, 0.5, t)
    c.restore()
    ellipse(c, cx, cy, r, r); stroke(c, 10)
    ops.append(lambda im: label(im, "INSIDE THE CHEST", cx, cy - r - 40, 34, bg=(255, 225, 77)))

def doctor_room(c, t):
    c.set_source_rgba(*hexc("#D5E8D4")); c.paint()
    for k in range(0, W, 90): c.rectangle(k, 0, 45, 1400); c.set_source_rgba(1, 1, 1, 0.15); c.fill()
    c.rectangle(0, 1400, W, 520); c.set_source_rgba(*hexc("#E8F4F1")); c.fill()
    c.move_to(0, 1400); c.line_to(W, 1400); stroke(c, 6)
    for k in range(0, W, 120): c.move_to(k, 1400); c.line_to(k - 120, 1920); stroke(c, 2, (0.75, 0.82, 0.8))

def sc_doctor(c, M0, t, ops):
    doctor_room(c, t)
    shaded(c, lambda cc: rrect(cc, 600, 1150, 440, 70, 20), "#BDC3C7", OW, sh=(0, 10), hl=False)
    for lx in (640, 1000): c.rectangle(lx - 12, 1220, 24, 200); c.set_source_rgb(0.3, 0.3, 0.35); c.fill()
    # patient sitting on the bed
    for side in (-1, 1): limb(c, [(820 + side * 40, 1170), (820 + side * 40, 1250), (830 + side * 40, 1330)], 56, "#3D405B")
    shaded(c, lambda cc: rrect(cc, 720, 860, 200, 310, 80), "#E07A5F", OW, sh=(14, 0), hl=False)
    limb(c, [(735, 900), (720, 1000), (810, 980)], 44, "#E07A5F", hand=True, hand_r=26, skin=SKIN)
    limb(c, [(905, 900), (950, 1000), (930, 1100)], 44, "#E07A5F", hand=True, hand_r=26, skin=SKIN)
    head(c, 820, 740, 0.78, t, "human", "worried", look=(-1, 0))
    arm = -0.9 + 0.35 * math.sin(t * 3.2) if talking("doctor", t) else 0.9
    standing_person(c, 290, 1560, 0.92, t, "doctor", "happy", "#1ABC9C", pants="#1ABC9C", coat=True, arm_r=arm, hair="#4A3426", skin="#E8B996")
    ops.append(lambda im: label(im, "HEARTBURN = ACID IN YOUR FOOD PIPE", 540, 330, 38, bg=(255, 225, 77)))

def panel(c, x, y, w, h, t, lying, good):
    rrect(c, x, y, w, h, 30); fill_stroke(c, "#FFFFFF")
    c.save(); rrect(c, x, y, w, h, 30); c.clip()
    c.set_source_rgba(*hexc("#FDECEC" if not good else "#EAF8EF")); c.paint()
    cx, cy = x + w / 2, y + h / 2 + 30
    c.translate(cx, cy); c.rotate(-math.pi / 2 if lying else 0)
    # torso silhouette
    shaded(c, lambda cc: rrect(cc, -150, -330, 300, 640, 130), "#F5CBA7", 6, sh=(10, 0), hl=False)
    ellipse(c, 0, -420, 95, 95); fill_stroke(c, "#F5CBA7", 6)
    # esophagus + stomach
    for lw, col in ((60, "#000000"), (46, "#F7A1A1")):
        c.move_to(0, -360); c.line_to(0, -20); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke()
    def st(cc): ellipse(cc, 20, 90, 120, 110)
    st(c); c.set_source_rgba(*hexc("#E88289")); c.fill_preserve(); stroke(c, 6)
    # liquid level in world space
    m = c.get_matrix(); c.save(); st(c); c.rectangle(-23, -360, 46, 380); c.clip()
    c.identity_matrix()
    if good: lvl = cy + 110
    else: lvl = cy + 10
    c.move_to(x, y + h); c.line_to(x, lvl)
    for xx in range(int(x), int(x + w) + 30, 25): c.line_to(xx, lvl + 7 * math.sin(xx * 0.05 + t * 4))
    c.line_to(x + w, y + h); c.close_path(); c.set_source_rgba(*hexc("#9BE15D", 0.95)); c.fill()
    c.restore()
    c.restore()
    if not good:  # acid flowing back toward the throat
        fl = (t * 0.8) % 1
        arrow(c, x + w / 2 + 40, cy - 30, x + 90 + (1 - fl) * 10, cy - 30, "#E74C3C", 22)
        flame(c, x + 120, cy - 90, 0.45, t)
    else:
        arrow(c, x + w - 70, y + 230, x + w - 70, y + 380, "#2ECC71", 22)

def sc_compare(c, M0, t, ops):
    doctor_room(c, t)
    panel(c, 40, 440, 485, 820, t, False, True)
    panel(c, 555, 440, 485, 820, t, True, False)
    def labs(im):
        label(im, "SITTING UP", 282, 400, 40, bg=(46, 204, 113), fg=(255, 255, 255))
        label(im, "LYING DOWN", 797, 400, 40, bg=(231, 76, 60), fg=(255, 255, 255))
        label(im, "ACID STAYS DOWN", 282, 1200, 30); label(im, "ACID FLOWS UP", 797, 1200, 30)
        label(im, "GRAVITY", 540, 290, 46, bg=(255, 225, 77))
    ops.append(labs)

def sc_tips(c, M0, t, ops):
    doctor_room(c, t)
    arm = -0.9 + 0.35 * math.sin(t * 3.2) if talking("doctor", t) else 0.9
    standing_person(c, 720, 1600, 0.88, t, "doctor", "happy", "#1ABC9C", pants="#1ABC9C", coat=True, arm_r=arm, hair="#4A3426", skin="#E8B996")
    l = line("L11")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(84); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 240), tx, font=f0, fill=(255, 225, 77), stroke_width=11, stroke_fill=(0, 0, 0))
        for k, it in enumerate(TL["fix"]):
            st = l["start"] + [0.0, 0.48, 0.68][k] * l["dur"]
            if t < st: continue
            sc = back((t - st) / 0.3); f = mont(max(8, int(38 * sc)))
            y = 380 + k * 112
            d.rounded_rectangle((40, y, 1040, y + 96), radius=26, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
            d.ellipse((60, y + 18, 120, y + 78), fill=(26, 188, 156), outline=(0, 0, 0), width=5)
            d.line((75, y + 48, 88, y + 62, 106, y + 34), fill=(255, 255, 255), width=9)
            d.text((138, y + 26), it, font=f, fill=(20, 20, 20))
    ops.append(lst)

def sc_endcard(c, M0, t, ops):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#1ABC9C")[:3]); g.add_color_stop_rgb(1, *hexc("#0E6B5A")[:3])
    c.set_source(g); c.paint()
    c.save(); c.translate(540, 1250)
    for k in range(14):
        a = t * 0.4 + k * math.pi / 7; c.move_to(0, 0); c.arc(0, 0, 1500, a, a + 0.12); c.close_path(); c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    c.restore()
    st = TL["scenes"][-1]["start"]; pop = back((t - st) / 0.4)
    draw_stomach(c, M0, 540, 1260, 0.9 * max(0.01, pop), math.sin(t * 4) * 0.06, t, "happy", 0.0, level=1260 + 120, arms="wave")
    def txt(im):
        d = ImageDraw.Draw(im); f1 = mont(118); f2 = mont(46, b"ExtraBold"); f3 = mont(36, b"Bold")
        for s_, y_, col in (("ORGAN", 240, (255, 255, 255)), ("DRAMA", 370, (255, 225, 77))):
            tw = d.textlength(s_, font=f1); d.text((540 - tw / 2, y_), s_, font=f1, fill=col, stroke_width=12, stroke_fill=(0, 0, 0))
        msg = "NEW EPISODE EVERY DAY"; tw = d.textlength(msg, font=f2)
        d.rounded_rectangle((540 - tw / 2 - 34, 550, 540 + tw / 2 + 34, 636), radius=43, fill=(231, 76, 60), outline=(0, 0, 0), width=6)
        d.text((540 - tw / 2, 564), msg, font=f2, fill=(255, 255, 255))
        for q, y_ in (("Ever had heartburn after a big meal?", 700), ("Tell us in the comments!", 752)):
            tw = d.textlength(q, font=f3); d.text((540 - tw / 2, y_), q, font=f3, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    ops.append(txt)

SCENES = {"feast": sc_feast, "alert": sc_alert, "tilt": sc_tilt, "esophagus": sc_esophagus, "couch": sc_couch,
          "doctor": sc_doctor, "compare": sc_compare, "tips": sc_tips, "endcard": sc_endcard}

def render_frame(t, sc):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    # camera: punch-in at scene start, then slow push
    u = t - sc["start"]
    z = 1.0 + 0.1 * (1 - ease(u / 0.25)) + 0.035 * min(1, u / max(1, sc["end"] - sc["start"]))
    c.translate(W / 2, H * 0.45); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    M0 = c.get_matrix()
    ops = []
    SCENES[sc["name"]](c, M0, t, ops)
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    for op in ops: op(img)
    step_tag(img, sc["name"], t, sc["start"]) if sc["name"] not in ("alert",) else None
    draw_caption(img, t)
    d = ImageDraw.Draw(img); f = mont(28)
    d.rounded_rectangle((36, 150, 300, 202), radius=26, fill=(0, 0, 0)); d.text((60, 159), "ORGAN DRAMA", font=f, fill=(255, 225, 77))
    if u < 0.1:  # quick flash transition
        a = int(255 * (1 - u / 0.1) * 0.6)
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), a / 255)
    return img

def render_scene(idx):
    sc = TL["scenes"][idx]; f0, f1 = round(sc["start"] * FPS), round(sc["end"] * FPS)
    tmp = f"{B}/scene{idx:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(render_frame(fi / FPS, sc).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, f"{B}/scene{idx:02d}.mp4")
    return idx

def scene_at(t): return next(s for s in TL["scenes"] if s["start"] <= t < s["end"])

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]:
            render_frame(float(tt), scene_at(float(tt))).save(f"{B}/still_{tt}.jpg", quality=85)
    elif sys.argv[1] == "all":
        from multiprocessing import Pool
        with Pool(2) as pool: pool.map(render_scene, range(len(TL["scenes"])))
        with open(f"{B}/list.txt", "w") as f:
            for i in range(len(TL["scenes"])): f.write(f"file 'scene{i:02d}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/video.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{B}/video.mp4", "-i", f"{B}/mix.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", sys.argv[2]], check=True)
        print("done")
