"""Organ Drama, self-drawn edition: 'Why do you pee more when it's cold?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "be")
from render import *  # cairo primitives, TL/LINES from bf_build
import render as R
import soundfile as sf

LN = {l["id"]: l for l in LINES}
ANT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/" + [f for f in os.listdir("/usr/share/fonts/truetype/google-fonts/ofl/anton") if f.endswith(".ttf")][0]
_AF = {}
OWb = 8.5
FONTD = "/usr/share/fonts/truetype/google-fonts/ofl/"

# ---------------- Higgsfield-like styling ----------------
def gloss(c, path, col, lw=OWb, hl=True, hl_pos=(0.3, 0.22)):
    path(c); x1, y1, x2, y2 = c.fill_extents(); w, h = x2 - x1, y2 - y1
    g = cairo.RadialGradient(x1 + w * 0.38, y1 + h * 0.32, 4, x1 + w * 0.5, y1 + h * 0.55, max(w, h) * 0.78)
    g.add_color_stop_rgb(0, *hexc(light(col, 0.32))[:3]); g.add_color_stop_rgb(0.55, *hexc(col)[:3]); g.add_color_stop_rgb(1, *hexc(dark(col, 0.82))[:3])
    c.set_source(g); c.fill_preserve(); stroke(c, lw)
    if hl:
        c.save(); path(c); c.clip()
        c.save(); c.translate(x1 + w * hl_pos[0], y1 + h * hl_pos[1]); c.rotate(-0.45)
        ellipse(c, 0, 0, w * 0.15, h * 0.07); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
        ellipse(c, w * 0.17, h * 0.02, w * 0.035, h * 0.03); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
        c.restore(); c.restore()
    c.new_path()

def hf_face(c, x, y, s, t, who, mood="happy", look=(0, 0), lashes=False, seed=0, sweat=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    op = R.mouth(who, t); bl = R.blink(t, seed) < 0.5
    wide = mood in ("panic", "shock")
    for side in (-1, 1):
        ellipse(c, side * 74, 38, 22, 12); c.set_source_rgba(1, 0.45, 0.55, 0.45); c.fill()
    for side in (-1, 1):
        ex = side * 44; rx, ry = (31, 36) if wide else (28, 33)
        if bl:
            c.move_to(ex - rx, 4); c.curve_to(ex - rx / 2, 16, ex + rx / 2, 16, ex + rx, 4); stroke(c, 6)
        else:
            ellipse(c, ex, 0, rx, ry); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
            ir = 14 if wide else 21
            ix, iy = ex + look[0] * 7, 4 + look[1] * 7
            ellipse(c, ix, iy, ir, ir * 1.1); c.set_source_rgba(*hexc("#4A2A1A")); c.fill()
            ellipse(c, ix, iy + 2, ir * 0.55, ir * 0.6); c.set_source_rgba(*hexc("#140A06")); c.fill()
            ellipse(c, ix - ir * 0.38, iy - ir * 0.45, ir * 0.34, ir * 0.34); c.set_source_rgb(1, 1, 1); c.fill()
            ellipse(c, ix + ir * 0.35, iy + ir * 0.4, ir * 0.16, ir * 0.16); c.set_source_rgb(1, 1, 1); c.fill()
            if lashes:
                for k in range(3):
                    a = -math.pi / 2 + side * (0.55 + k * 0.28)
                    c.move_to(ex + rx * math.cos(a), ry * math.sin(a)); c.line_to(ex + (rx + 11) * math.cos(a), (ry + 9) * math.sin(a) - 2)
                stroke(c, 4)
        # brows
        if mood == "worried" or mood == "panic": c.move_to(ex - 18 * side, -46); c.line_to(ex + 16 * side, -56)
        elif mood == "angry": c.move_to(ex - 20 * side, -50); c.line_to(ex + 16 * side, -40)
        elif mood == "sass": c.move_to(ex - 18, -48 - (6 if side == 1 else 0)); c.line_to(ex + 18, -50 - (10 if side == 1 else 0))
        else: c.move_to(ex - 16, -48); c.curve_to(ex - 6, -55, ex + 6, -55, ex + 16, -48)
        stroke(c, 5.5)
    my = 60
    if op < 0.08 and not wide:
        c.move_to(-20, my - 4); c.curve_to(-10, my + 8, 10, my + 8, 20, my - 4); stroke(c, 5.5)
    else:
        mw = 22 + 8 * op; mh = max(10, 8 + 30 * op) if not wide else max(22, 10 + 28 * op)
        c.save(); c.translate(0, my)
        def mp(cc):
            cc.move_to(-mw, -mh * 0.3); cc.curve_to(-mw * 0.5, -mh * 0.5, mw * 0.5, -mh * 0.5, mw, -mh * 0.3)
            cc.curve_to(mw * 1.05, mh * 0.85, -mw * 1.05, mh * 0.85, -mw, -mh * 0.3); cc.close_path()
        mp(c); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); c.save(); c.clip()
        ellipse(c, 0, mh * 0.6, mw * 0.62, mh * 0.42); c.set_source_rgba(*hexc("#F2708A")); c.fill(); c.restore()
        mp(c); stroke(c, 5)
        c.restore()
    if sweat:
        ph = (t * 1.3 + seed * 0.3) % 1
        c.save(); c.translate(92, -36 + ph * 46)
        c.move_to(0, -18); c.curve_to(14, 2, 12, 14, 0, 14); c.curve_to(-12, 14, -14, 2, 0, -18); c.close_path()
        c.set_source_rgba(*hexc("#8FD3FF")); c.fill_preserve(); stroke(c, 4); c.restore()
    c.restore()

def tissue_bg(c, t, top="#7A2833", bot="#B44A58"):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bot)[:3])
    c.set_source(g); c.paint()
    for i in range(9):  # soft wavy tissue folds like the Higgsfield backgrounds
        x0 = (i * 157) % W; y0 = (i * 263) % H
        c.move_to(x0 - 200, y0)
        c.curve_to(x0 - 60, y0 - 120 + 20 * math.sin(t + i), x0 + 120, y0 + 140, x0 + 320, y0 + 20)
        c.set_source_rgba(1, 0.75, 0.78, 0.07); c.set_line_width(70); c.stroke()
        c.move_to(x0 - 200, y0)
        c.curve_to(x0 - 60, y0 - 120 + 20 * math.sin(t + i), x0 + 120, y0 + 140, x0 + 320, y0 + 20)
        c.set_source_rgba(0.35, 0.05, 0.1, 0.18); c.set_line_width(5); c.stroke()

def sparkle(c, x, y, r):
    c.save(); c.translate(x, y)
    c.move_to(0, -r); c.curve_to(r * 0.15, -r * 0.15, r * 0.15, -r * 0.15, r, 0); c.curve_to(r * 0.15, r * 0.15, r * 0.15, r * 0.15, 0, r)
    c.curve_to(-r * 0.15, r * 0.15, -r * 0.15, r * 0.15, -r, 0); c.curve_to(-r * 0.15, -r * 0.15, -r * 0.15, -r * 0.15, 0, -r); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgba(0.45, 0.75, 1, 1); c.set_line_width(2.5); c.stroke(); c.restore()

def burst(c, x, y, r, col="#FFE14D", n=12):
    c.save(); c.translate(x, y); c.move_to(r, 0)
    for k in range(1, 2 * n + 1):
        a = k * math.pi / n; rr = r if k % 2 == 0 else r * 0.62
        c.line_to(rr * math.cos(a), rr * math.sin(a))
    c.close_path(); fill_stroke(c, col, 7); c.restore()

def hic_text(img, x, y, sz, a=1.0, word="HIC!", col=(231, 60, 76)):
    if a <= 0.02: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("hic", int(sz)), ImageFont.truetype(ANT, sz)); tw = d.textlength(word, font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), word, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), word, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))

# ---------------- scene 1: inside the chest ----------------
def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))
def wtime(lid, word, frac=0.4):
    ln = LN[lid]
    for w in ln.get("words", []):
        if w[0].lower().strip(",.!?").startswith(word): return w[1]
    return ln["start"] + ln["dur"] * frac

def stars(c, x, y, r, t, n=4, a=1.0):
    for k in range(n):
        ang = t * 3.2 + k * 2 * math.pi / n
        sx, sy = x + r * math.cos(ang), y + 0.35 * r * math.sin(ang)
        c.save(); c.translate(sx, sy); c.rotate(t * 4 + k); c.move_to(0, -26)
        for j in range(1, 11):
            rr = 26 if j % 2 == 0 else 11; aa = -math.pi / 2 + j * math.pi / 5
            c.line_to(rr * math.cos(aa), rr * math.sin(aa))
        c.close_path(); c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); stroke(c, 4); c.restore()

def fluff(cc, cx, cy, r, t=0.0, n=14):
    for k in range(n + 1):
        a0 = k * 2 * math.pi / n
        x, y = cx + r * math.cos(a0), cy + r * math.sin(a0)
        if k == 0: cc.move_to(x, y)
        else:
            am = a0 - math.pi / n; rr = r * (1.16 + 0.03 * math.sin(t * 6 + k))
            cc.curve_to(cx + rr * math.cos(am - 0.12), cy + rr * math.sin(am - 0.12), cx + rr * math.cos(am + 0.12), cy + rr * math.sin(am + 0.12), x, y)
    cc.close_path()

def shake(t, amt):
    return amt * math.sin(t * 57), amt * 0.5 * math.cos(t * 43)

def bolt(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(6, -30); c.line_to(-14, 4); c.line_to(0, 4); c.line_to(-8, 30); c.line_to(16, -6); c.line_to(2, -6); c.close_path()
    c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke(); c.restore()

def tag(im, text, x, y, sz, bg, fg=(20, 20, 20)):
    R.label(im, text, x, y, sz, bg=bg, fg=fg)



# ---------------- characters ----------------
KIDC = "#D9606F"
DRIP = "#5EC8FF"
BLOODC = "#D93444"
URINE = "#F7D66B"
FROST = "#CFEAFF"

def blend(h1, h2, u):
    a, b = hexc(h1), hexc(h2); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * (a[i] + (b[i] - a[i]) * u)) for i in range(3))

def droplet(c, x, y, r, col=URINE, a=1.0, lw=4):
    c.save(); c.translate(x, y)
    c.move_to(0, -r * 1.7); c.curve_to(r * 0.9, -r * 0.4, r, r * 0.2, r, r * 0.35); c.arc(0, r * 0.35, r, 0, math.pi)
    c.curve_to(-r, r * 0.2, -r * 0.9, -r * 0.4, 0, -r * 1.7); c.close_path()
    cc = hexc(col); c.set_source_rgba(cc[0], cc[1], cc[2], a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(lw); c.stroke()
    ellipse(c, -r * 0.35, -r * 0.05, r * 0.22, r * 0.3); c.set_source_rgba(1, 1, 1, 0.7 * a); c.fill()
    c.restore()

def kidney_path(cc, bloat=0.0):
    pts = []
    for k in range(121):
        th = k * 2 * math.pi / 120
        cs, sn = math.cos(th), math.sin(th)
        dent = 0.42 * math.exp(-(math.atan2(sn, cs) ** 2) / 0.18)   # notch (hilum) on the right side
        rx, ry = 200 * (1 + 0.1 * bloat), 265 * (1 + 0.06 * bloat)
        pts.append((rx * cs * (1 - dent), -330 + ry * sn))
    cc.move_to(*pts[0])
    for p in pts[1:]: cc.line_to(*p)
    cc.close_path()

def kidney_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=True, bloat=0.0, scarf=False, glow=0.0):
    """Kidney: a bean-shaped red-pink guy, notch facing right. Origin at his feet."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (22 if talk else 7)
    if arms == "wave": la, ra = (-300, -170 + sw), (300, -470 - abs(sw))
    elif arms == "point": la, ra = (-300, -150 + sw), (330, -360)
    elif arms == "up": la, ra = (-290, -500 + sw), (290, -500 - sw)
    else: la, ra = (-290, -130 + sw), (290, -140 - sw)
    col = blend(KIDC, "#B8405A", bloat * 0.6)
    if glow > 0.02:
        g = cairo.RadialGradient(0, -330, 60, 0, -330, 420); g.add_color_stop_rgba(0, 1, 0.65, 0.25, 0.55 * glow); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
        c.set_source(g); ellipse(c, 0, -330, 430, 430); c.fill()
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, -90), (side * 74, -45), (side * 76, -10)], 22, col)
        for side in (-1, 1): ellipse(c, side * 86, -8, 36, 15); fill_stroke(c, "#5A6B7C", OWb)
    limb(c, [(-180, -300), (-250, -260), la], 22, col, hand=True, hand_r=22)
    limb(c, [(150, -300), (230, -260), ra], 22, col, hand=True, hand_r=22)
    gloss(c, lambda cc: kidney_path(cc, bloat), col, hl_pos=(0.28, 0.2))
    if scarf:
        c.save(); c.translate(0, -140)
        rrect(c, -150, -120, 50, 150, 14); fill_stroke(c, "#E74C3C", 6)
        c.move_to(-200, -150); c.curve_to(-80, -110, 80, -110, 150, -150); c.line_to(158, -95); c.curve_to(80, -55, -80, -55, -205, -95); c.close_path()
        fill_stroke(c, "#E74C3C", 7)
        for k in range(5): c.move_to(-140 + k * 64, -128); c.line_to(-140 + k * 64, -72); stroke(c, 4, (0.6, 0.15, 0.12))
        c.restore()
    c.restore()
    hf_face(c, x - 20 * s, y - 400 * s, 0.85 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def drip_path(cc):
    cc.move_to(0, -345); cc.curve_to(55, -260, 122, -215, 122, -125)
    cc.arc(0, -125, 122, 0, math.pi)
    cc.curve_to(-122, -215, -55, -260, 0, -345); cc.close_path()

def drip_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0, cold=0.0):
    """Drip: a little water-drop girl with a pink bow. Origin at her bottom centre."""
    col = blend(DRIP, "#A9DDF7", cold)
    shiv = cold * 3 * math.sin(t * 60)
    c.save(); c.translate(x + shiv, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-175, -300 + sw), (175, -300 - sw)
    elif arms == "point": la, ra = (-190, -80 + sw), (-230, -160)
    else: la, ra = (-190, -80 + sw), (190, -90 - sw)
    limb(c, [(-110, -140), (-150, -120), la], 15, col, hand=True, hand_r=16)
    limb(c, [(110, -140), (150, -120), ra], 15, col, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 40, -20), (side * 42, 6), (side * 44, 24)], 15, col)
    gloss(c, drip_path, col, hl_pos=(0.3, 0.45))
    c.restore()
    c.save(); c.translate(x + shiv, y); c.rotate(rot); c.translate(55 * s, -300 * s); c.rotate(0.35); c.scale(0.5 * s, 0.5 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x + shiv, y); c.rotate(rot)
    hf_face(c, 0, -125 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()
    if cold > 0.1:
        for k in range(3):
            a = t * 1.5 + k * 2.1; sparkle(c, x + 150 * s * math.cos(a), y - 170 * s + 150 * s * math.sin(a), 14 * s * cold + 2)

# ---------------- timings ----------------
def drop_t(): return 0.5
def flood_t(): return wtime("M1", "flood", 0.6)
def squeeze_t(): return wtime("M2", "squeeze", 0.35)
def push_t(): return wtime("M2", "pushing", 0.55)
def fluid_t(): return wtime("F3", "fluid", 0.5)
def filter_t(): return wtime("M3", "filter", 0.3)
def bladder_t(): return wtime("M3", "send", 0.7)

GY = 1300
KX, KS = 300, 0.95
HIL = (KX + 150 * KS, GY - 330 * KS)          # kidney notch, where the vessel plugs in
VES = [(1120, 540), (840, 540), (640, 720), HIL]
URET = [(KX + 120 * KS, GY - 250 * KS), (560, 1110), (640, 1060), (770, 1080)]
BLAD = (830, 1190)
SKX = 880   # skin panel left edge

def cub(P, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; cc = 3 * (1 - u) * u * u; d = u ** 3
    return (a * P[0][0] + b * P[1][0] + cc * P[2][0] + d * P[3][0], a * P[0][1] + b * P[1][1] + cc * P[2][1] + d * P[3][1])

def tube_line(c, P, w, col, u0=0.0, u1=1.0, n=40, wfun=None):
    pts = [cub(P, u0 + (u1 - u0) * k / n) for k in range(n + 1)]
    for pass_, (lw, cl) in enumerate(((16, (0, 0, 0)), (0, hexc(col)[:3]))):
        for k in range(n):
            ww = wfun(u0 + (u1 - u0) * k / n) if wfun else w
            c.move_to(*pts[k]); c.line_to(*pts[k + 1]); c.set_line_width(ww + lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgb(*cl); c.stroke()

def rbc(c, x, y, r, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, 0.62)
    ellipse(c, 0, 0, r, r); c.set_source_rgba(*hexc("#F25563")); c.fill_preserve(); stroke(c, 4)
    ellipse(c, 0, 0, r * 0.45, r * 0.45); c.set_source_rgba(*hexc("#B8202F")); c.fill(); c.restore()

def snowflake(c, x, y, r, rot=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(6):
        c.save(); c.rotate(k * math.pi / 3); c.move_to(0, 0); c.line_to(0, -r); c.move_to(0, -r * 0.55); c.line_to(r * 0.25, -r * 0.8)
        c.move_to(0, -r * 0.55); c.line_to(-r * 0.25, -r * 0.8); c.restore()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(max(2, r * 0.16)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()

def bladder(c, x, y, r, t, fill, wob=0.0):
    rr = r * (1 + 0.03 * wob * math.sin(t * 20))
    def bp(cc):
        cc.move_to(x, y - rr * 1.05); cc.curve_to(x + rr * 1.25, y - rr * 1.0, x + rr * 1.15, y + rr * 0.85, x, y + rr * 0.95)
        cc.curve_to(x - rr * 1.15, y + rr * 0.85, x - rr * 1.25, y - rr * 1.0, x, y - rr * 1.05); cc.close_path()
    gloss(c, bp, "#F2A9B4", hl=False)
    c.save(); bp(c); c.clip()
    lv = y + rr * 0.95 - fill * rr * 1.7
    c.move_to(x - rr * 1.5, y + rr * 1.5)
    for i in range(0, 31): c.line_to(x - rr * 1.5 + i * rr * 0.1, lv + 6 * math.sin(t * 5 + i * 0.7))
    c.line_to(x + rr * 1.5, y + rr * 1.5); c.close_path(); c.set_source_rgba(*hexc(URINE)); c.fill()
    c.restore(); bp(c); stroke(c, OWb); c.new_path()

# ---------------- scene 1: inside the body ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    fl_, sq_, pu_, fd_, ft_, bt_ = flood_t(), squeeze_t(), push_t(), fluid_t(), filter_t(), bladder_t()
    z = 1.0 + 0.04 * min(1, t / 20)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    z += 0.035 * ease((t - fd_) / 0.8) - 0.035 * ease((t - bt_) / 0.8)
    c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    tissue_bg(c, t, top="#4E1F3A", bot="#9A4560")
    # cold skin panel on the right: frosty, snow blowing past
    sqz = ease((t - sq_) / 0.5)
    g = cairo.LinearGradient(SKX, 0, W, 0); g.add_color_stop_rgb(0, *hexc("#F3C6A6")[:3]); g.add_color_stop_rgb(1, *hexc("#BFDFFF")[:3])
    c.rectangle(SKX, 330, W - SKX + 40, 470); c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    c.rectangle(SKX, 330, W - SKX + 40, 470); c.set_source_rgba(0.6, 0.8, 1, 0.35 * ease(t / 1.0)); c.fill()
    for k in range(9):
        sx = SKX + 20 + (k * 71 + t * 90) % (W - SKX); sy = 350 + (k * 113 + t * 140) % 430
        snowflake(c, sx, sy, 14 + 4 * (k % 3), t * 2 + k, 0.95)
    # blood vessel from the skin to the kidney (narrows inside the skin when it squeezes)
    def wf(u):
        x = cub(VES, u)[0]
        return 120 - (62 * sqz if x > SKX - 30 else 0) + 14 * ease((t - pu_) / 0.6) * (x < SKX - 30)
    tube_line(c, VES, 120, BLOODC, wfun=wf)
    pts = [cub(VES, k / 40) for k in range(41)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(p[0], p[1] - 30)
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(10); c.stroke()
    # red blood cells streaming inward; faster after the squeeze pushes blood in
    spd = 0.08 + 0.12 * ease((t - fl_) / 0.6) + 0.2 * ease((t - pu_) / 0.5)
    ph0 = 0.08 * t + 0.12 * max(0, t - fl_) + 0.2 * max(0, t - pu_)
    for k in range(12):
        u = (ph0 + k / 12) % 1
        x, y = cub(VES, u)
        if x > SKX - 20 and sqz > 0.5 and k % 2: continue
        rbc(c, x, y + 18 * math.sin(k * 2.3), 26, rot=0.4 * math.sin(t * 2 + k))
    # ureter + bladder
    tube_line(c, URET, 46, "#E7A0AA")
    bl_fill = 0.25 + 0.5 * ease((t - bt_ - 0.6) / 1.2)
    bladder(c, BLAD[0], BLAD[1], 120 + 25 * ease((t - bt_ - 0.6) / 1.2), t, bl_fill, wob=pulse(t, bt_ + 0.6, 0.1, 0.8))
    if t > bt_ - 0.1:  # urine trickles down the ureter
        for k in range(4):
            u = ((t - bt_) * 0.9 + k / 4) % 1; x, y = cub(URET, u)
            droplet(c, x, y, 11, a=min(1, (t - bt_ + 0.1) * 3) * (1 - ease((t - bt_ - 2.2) / 0.4)), lw=3)
    # Kidney
    bloat = ease((t - fd_) / 0.6) * (1 - ease((t - ft_ - 0.3) / 0.8))
    em = "happy" if t < M1["start"] + 0.6 else "shock" if t < F2["start"] else "worried" if t < M2["start"] else "sass" if t < pu_ else "happy" if t < fd_ - 0.2 else "panic" if t < ft_ else "happy"
    arms = "wave" if M1["start"] < t < M1["start"] + 0.9 else "up" if fl_ - 0.1 < t < fl_ + 1.0 else "point" if sq_ - 0.2 < t < pu_ + 0.8 else "up" if fd_ < t < ft_ else "point" if bt_ - 0.2 < t < bt_ + 1.2 else "idle"
    look = (0.9, -0.4) if t < ft_ else (0.9, 0.5)
    sx_, sy_ = shake(t, 5 * bloat)
    kidney_char(c, KX + sx_, GY + sy_, KS, t, em, look, arms, bloat=bloat, glow=ease((t - pu_) / 0.8) * (1 - ease((t - fd_) / 0.6)) * 0.9)
    # Drip: drops in onto the vessel, then gets filtered into the kidney, then slides down to the bladder
    hx, hy = cub(VES, 0.42); hy -= 55
    s_ = 0.5; rot = 0.0; sq = pulse(t, drop_t(), 0.08, 0.25)
    if t < drop_t(): u = ease(t / drop_t()); hx, hy = lerp(760, hx, u), lerp(420, hy, back(u))
    if t > ft_:
        u = ease((t - ft_) / 0.8); kx_, ky_ = HIL[0] - 40, HIL[1] + 60
        hx, hy = lerp(hx, kx_, u), lerp(hy, ky_, u) - 80 * math.sin(math.pi * u); s_ = lerp(0.5, 0.36, u)
    if t > bt_:
        u = ease((t - bt_) / 1.1)
        if u < 1:
            px, py = cub(URET, u); hx, hy = px, py - 20
            rot = -0.5 * math.sin(math.pi * u)
        else:
            hx, hy = BLAD[0], BLAD[1] + 40 - 6 * math.sin(t * 3)
        s_ = 0.36
    bob = 4 * math.sin(t * 3) + abs(math.sin(t * 8)) * 10 * R.talking("acid", t)
    pm = "shock" if t < 1.5 else "worried" if t < M1["start"] else "shock" if t < F2["start"] else "sass" if t < M2["start"] else "happy" if t < F3["start"] else "worried" if t < ft_ else "shock" if t < bt_ + 1.1 else "happy"
    pa = "up" if t < 1.4 or bt_ < t < bt_ + 1.2 or (ft_ < t < ft_ + 0.8) else "point" if F2["start"] < t < F2["start"] + F2["dur"] else "idle"
    drip_char(c, hx, hy - bob, s_, t, pm, look=(-1, 0.2) if t < bt_ else (0.5, 0.3), arms=pa, squash=sq, rot=rot, cold=0.8 * (1 - ease((t - pu_) / 1.2)))
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "FREEZING OUTSIDE", 540, 275, 46, (143, 211, 255))
        elif t < F2["start"]: tag(im, "THE KIDNEY", 540, 275, 46, (255, 225, 77))
        elif t < M2["start"]: tag(im, "BLOOD RUSHING INWARD", 540, 275, 44, (255, 255, 255))
        elif t < pu_ - 0.1: tag(im, "COLD SKIN VESSELS SQUEEZE", 540, 275, 42, (143, 211, 255))
        elif t < F3["start"]: tag(im, "BLOOD SHIFTS TO THE WARM CORE", 540, 275, 40, (255, 190, 120))
        elif t < ft_ - 0.1: tag(im, "TOO MUCH FLUID!", 540, 275, 46, (231, 76, 60), (255, 255, 255))
        elif t < bt_: tag(im, "KIDNEY FILTERS OUT WATER", 540, 275, 42, (255, 225, 77))
        else: tag(im, "EXTRA WATER = MORE PEE", 540, 275, 44, (247, 214, 107))
        if t > 2.6:
            tag(im, "SKIN", 980, 360, 32, (255, 255, 255))
            if t < ft_ + 0.4: tag(im, "BLOOD VESSEL", 640, 830, 32, (242, 85, 99), (255, 255, 255))
            tag(im, "BLADDER", BLAD[0], 1010, 32, (247, 214, 107))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def bladder_closeup(c, x, y, r, t, fill):
    c.save(); ellipse(c, x, y, r, r); c.clip()
    c.set_source_rgba(*hexc("#7A2F4A")); c.paint()
    bladder(c, x, y + r * 0.05, r * 0.62, t, fill, wob=1.0)
    for k in range(3):
        ph = (t * 1.4 + k / 3) % 1; droplet(c, x - r * 0.25 + k * r * 0.25, y - r * 0.85 + ph * r * 0.3, r * 0.06 + 2, a=1 - ph, lw=2)
    c.restore()
    ellipse(c, x, y, r, r); stroke(c, 12)
    c.move_to(x - r * 0.7, y + r * 0.7); c.line_to(x - r * 1.2, y + r * 1.2); stroke(c, 30, (0.25, 0.2, 0.15))

def wc_door(c, x, y, t, glow):
    rrect(c, x, y, 230, 380, 14); fill_stroke(c, "#8B5A3C", OWb)
    rrect(c, x + 20, y + 20, 190, 150, 10); stroke(c, 5, (0.4, 0.25, 0.15)); rrect(c, x + 20, y + 200, 190, 160, 10); stroke(c, 5, (0.4, 0.25, 0.15))
    ellipse(c, x + 195, y + 200, 13, 13); fill_stroke(c, "#F2C14E", 4)
    sx, sy = x + 115, y + 95
    if glow > 0.01:
        ellipse(c, sx, sy, 95, 95); c.set_source_rgba(1, 0.9, 0.3, 0.45 * glow); c.fill()
    rrect(c, sx - 70, sy - 60, 140, 120, 18); fill_stroke(c, "#2F80ED", 6)
    for side in (-1, 1):  # restroom sign figures
        fx = sx + side * 30
        ellipse(c, fx, sy - 30, 11, 11); c.set_source_rgb(1, 1, 1); c.fill()
        if side < 0: rrect(c, fx - 13, sy - 14, 26, 36, 8)
        else: c.move_to(fx, sy - 16); c.line_to(fx + 18, sy + 22); c.line_to(fx - 18, sy + 22); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(fx - 6, sy + 20); c.line_to(fx - 6, sy + 42); c.move_to(fx + 6, sy + 20); c.line_to(fx + 6, sy + 42); c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.stroke()

def sc_person(c, t, ops, st, en):
    F4 = LN["F4"]
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, *hexc("#7FA6D6")[:3]); g.add_color_stop_rgb(1, *hexc("#CFE2F5")[:3]); c.set_source(g); c.paint()
    c.move_to(0, 1380); c.curve_to(300, 1340, 700, 1420, W, 1370); c.line_to(W, H); c.line_to(0, H); c.close_path(); fill_stroke(c, "#F7FBFF", 6)
    rrect(c, 640, 900, 480, 520, 0); fill_stroke(c, "#C9A27E", OWb)   # building wall
    wc_door(c, 760, 1010, t, 0.5 + 0.5 * math.sin(t * 6))
    for k in range(30):
        sx = (k * 137 + 40 * math.sin(t + k)) % W; sy = (k * 211 + t * 160) % 1500
        ellipse(c, sx, sy, 7, 7); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    # potty dance: the person jiggles and hurries toward the door
    run = ease((t - wtime("F4", "running", 0.6)) / 1.0)
    pxx = 300 + 180 * run + 14 * math.sin(t * 16); fy, s = 1390 - abs(math.sin(t * 8)) * 14, 0.72
    R.standing_person(c, pxx, fy, s, t, "human", "worried", "#3E7BC4", pants="#3D4A5C", hair="#3B2416")
    hx_, hy_, hs_ = pxx, fy - 790 * s, s
    c.move_to(hx_ - 128 * hs_, hy_ - 40 * hs_); c.curve_to(hx_ - 140 * hs_, hy_ - 190 * hs_, hx_ + 140 * hs_, hy_ - 190 * hs_, hx_ + 128 * hs_, hy_ - 40 * hs_); c.close_path(); fill_stroke(c, "#E74C3C", 6)
    rrect(c, hx_ - 135 * hs_, hy_ - 60 * hs_, 270 * hs_, 40 * hs_, 14 * hs_); fill_stroke(c, "#F7F7F7", 5)
    ellipse(c, hx_, hy_ - 165 * hs_, 26 * hs_, 26 * hs_); fill_stroke(c, "#F7F7F7", 5)
    for k in range(3):  # cold breath
        ph = (t * 0.6 + k / 3) % 1
        ellipse(c, hx_ + 60 + 110 * ph, hy_ + 40 - 30 * ph, 16 + 28 * ph, 10 + 18 * ph); c.set_source_rgba(1, 1, 1, 0.7 * (1 - ph)); c.fill()
    mag = back(min(1, (t - st) / 0.4))
    if mag > 0.02: bladder_closeup(c, 800, 840, 150 * mag, t, 0.55 + 0.35 * ease(u))
    def labs(im):
        tag(im, "COLD DAY = BATHROOM DASH", 540, 330, 44, (255, 225, 77))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#8E3A55")); c.paint()
        if who == "acid": drip_char(c, ax, 560 + rr * 1.15, rr / 190, t, "happy")
        else: kidney_char(c, ax + rr * 0.1, 560 + rr * 1.2, rr / 300, t, "happy", legs=False)
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

def sc_tips(c, t, ops, st, en):
    M4, F5 = LN["M4"], LN["F5"]
    c.set_source_rgba(*hexc("#B3F0DA")); c.paint()
    for i in range(0, W, 46):
        for j in range(0, 1500, 46):
            ellipse(c, i + (j % 92) / 2, j, 4, 4); c.set_source_rgba(0.45, 0.72, 0.62, 0.35); c.fill()
    c.rectangle(0, 1500, W, 420); c.set_source_rgba(*hexc("#E6FBF3")); c.fill()
    end = ease((t - F5["start"] + 0.2) / 0.5)
    for (sx, sw_) in ((370, 200), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    kidney_char(c, 370, 1525 - bob, 0.72, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True, scarf=t > wtime("M4", "bundle", 0.1))
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    drip_char(c, 850, 1515 - hop, 0.85, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "bundle", 0.05), wtime("M4", "drinking", 0.4), wtime("M4", "hold", 0.85)]
            for k, it in enumerate(TL["fix"]):
                st_k = ks[k] - 0.15
                if t < st_k: continue
                sc = back((t - st_k) / 0.3); f = mont(max(8, int(44 * sc))); y = 380 + k * 118
                d.rounded_rectangle((40, y, 1040, y + 100), radius=28, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
                d.ellipse((62, y + 18, 126, y + 82), fill=(26, 188, 156), outline=(0, 0, 0), width=6)
                d.line((78, y + 50, 92, y + 64, 112, y + 36), fill=(255, 255, 255), width=10)
                d.text((146, y + 24), it, font=f, fill=(20, 20, 20))
        if end > 0.02:
            nxt = (TL.get("next") or os.environ.get("OD_NEXT") or "").upper()
            b_ = back(end)
            if nxt:
                f1 = mont(max(8, int(40 * b_))); m1 = "TOMORROW:"; tw = d.textlength(m1, font=f1)
                d.text((540 - tw / 2, 372), m1, font=f1, fill=(20, 20, 20))
                f3 = _AF.setdefault(("nx", int(92 * b_)), ImageFont.truetype(ANT, max(8, int(92 * b_)))); tw = d.textlength(nxt, font=f3)
                while tw > 980 and f3.size > 40:
                    f3 = ImageFont.truetype(ANT, f3.size - 6); tw = d.textlength(nxt, font=f3)
                d.text((540 - tw / 2 + 5, 430 + 7), nxt, font=f3, fill=(0, 0, 0), stroke_width=11, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, 430), nxt, font=f3, fill=(255, 225, 77), stroke_width=11, stroke_fill=(0, 0, 0))
            yb = 580 if nxt else 450
            f2 = mont(max(8, int(50 * b_))); msg = "FOLLOW SO YOU DON'T MISS IT" if nxt else "FOLLOW FOR MORE ORGAN DRAMA"; tw = d.textlength(msg, font=f2)
            d.rounded_rectangle((540 - tw / 2 - 34, yb, 540 + tw / 2 + 34, yb + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
            d.text((540 - tw / 2, yb + 14), msg, font=f2, fill=(255, 255, 255))
        fc = mont(36); mc = "COMMENT A TOPIC FOR NEXT TIME!"; tw = d.textlength(mc, font=fc)
        d.rounded_rectangle((540 - tw / 2 - 28, 1690, 540 + tw / 2 + 28, 1770), radius=40, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
        d.text((540 - tw / 2, 1708), mc, font=fc, fill=(20, 20, 20))
    ops.append(lst)

def build_audio():
    SR = 44100; TOTAL = TL["total"]; n = int(TOTAL * SR); voice = np.zeros(n, np.float32)
    for l in LINES:
        a, _ = sf.read(f"{B}/{l['id']}.wav", dtype="float32"); s = int(l["start"] * SR); voice[s:s + len(a)] += a[: n - s]
    voice = voice / np.max(np.abs(voice)) * 0.9
    music = np.zeros(n, np.float32)
    prog = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)]; pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for i in range(int(TOTAL / 0.3)):
        ch = prog[(i // 8) % 4]
        for m_, amp, dur in ((ch[pat[i % 8]], 0.045 if i % 2 == 0 else 0.03, 0.5), ((ch[0] - 12) if i % 4 == 0 else None, 0.06, 0.8)):
            if m_ is None: continue
            f = 440 * 2 ** ((m_ - 69) / 12); s = int(i * 0.3 * SR); m = min(n - s, int(dur * SR))
            if m <= 0: continue
            tt = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.5 for h in (1, 2, 3))
            music[s:s + m] += (w * np.exp(-tt / 0.22) * amp).astype(np.float32)
    fl = int(1.5 * SR); music[-fl:] *= np.linspace(1, 0, fl)
    sfx = np.zeros(n, np.float32)
    def ext(name):
        a, _ = sf.read(f"hf/sfx_{name}.wav", dtype="float32")
        if a.ndim > 1: a = a.mean(1)
        return a / (np.max(np.abs(a)) + 1e-6)
    def add(a, at, dur, g):
        a = a[: int(dur * SR)].copy(); k = min(len(a), int(0.15 * SR)); a[-k:] *= np.linspace(1, 0, k)
        s = int(at * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F5 = LN["F5"]
    add(ext("hop"), drop_t() - 0.05, 0.4, 0.45)          # Drip lands on the vessel
    add(ext("squeeze"), squeeze_t() - 0.05, 0.8, 0.4)    # skin vessels squeeze
    add(ext("slosh"), push_t(), 1.0, 0.35)               # blood surges inward
    add(ext("squeeze"), fluid_t() - 0.1, 0.6, 0.3)       # kidney bloats
    add(ext("slide"), filter_t(), 0.8, 0.4)              # Drip pulled into the kidney
    add(ext("slide"), bladder_t(), 1.1, 0.45)            # Drip slides down the ureter
    add(ext("slosh"), bladder_t() + 0.8, 1.0, 0.35)      # bladder fills
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#BFE6FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1A3A6E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    for k in range(14): snowflake(c, (k * 173) % TW, (k * 97) % TH, 18, k)
    t = 99.3
    kidney_char(c, 260, 700, 0.62, t, "panic", look=(0.6, -0.3), arms="up", legs=True, bloat=0.6)
    bladder(c, 640, 560, 95, t, 0.8)
    drip_char(c, 640, 470, 0.42, t, "shock", look=(-1, -0.4), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    img.save(out, quality=92)

# ---------------- captions + frame ----------------
def caption(img, t, Y):
    for st, en, g in R.CHUNKS:
        if st <= t < en:
            p = min(1, (t - st) / 0.12); sc = 0.75 + 0.25 * back(p); sz = int(138 * sc)
            f = _AF.setdefault(sz, ImageFont.truetype(ANT, sz)); d = ImageDraw.Draw(img)
            raw = [w.upper().replace("’", "'") for w in g]; wd = [d.textlength(w + " ", font=f) for w in raw]
            x = W / 2 - sum(wd) / 2 + d.textlength(" ", font=f) / 2
            for w, ww in zip(raw, wd):
                col = (255, 225, 77) if w.strip(",.!?\"") in KEY else (255, 255, 255)
                d.text((x + 7, Y + 9), w, font=f, fill=(0, 0, 0), stroke_width=13, stroke_fill=(0, 0, 0))
                d.text((x, Y), w, font=f, fill=col, stroke_width=12, stroke_fill=(0, 0, 0)); x += ww
            return

def frame(t):
    sc = next((s for s in TL["scenes"] if s["start"] <= t < s["end"]), TL["scenes"][-1])
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    ops = []
    if sc["name"] == "inside": sc_inside(c, t, ops)
    elif sc["name"] == "person": sc_person(c, t, ops, sc["start"], sc["end"])
    else: sc_tips(c, t, ops, sc["start"], sc["end"])
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    for op in ops: op(img)
    caption(img, t, 850 if sc["name"] == "tips" else 1440)
    d = ImageDraw.Draw(img); f = mont(28)
    d.rounded_rectangle((36, 150, 300, 202), radius=26, fill=(0, 0, 0)); d.text((60, 159), "ORGAN DRAMA", font=f, fill=(255, 225, 77))
    return img

def render_part(i0, i1, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for fi in range(i0, i1): p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(out + ".tmp.mp4", out)
if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(float(tt)).save(f"{B}/s_{tt}.jpg", quality=88)
    else:
        from multiprocessing import Pool
        build_audio(); N = int(TL["total"] * FPS); cuts = [N * i // 4 for i in range(5)]
        with Pool(2) as pool: pool.starmap(render_part, [(cuts[i], cuts[i + 1], f"{B}/p{i}.mp4") for i in range(4)])
        with open(f"{B}/parts.txt", "w") as f:
            for i in range(4): f.write(f"file 'p{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/parts.txt", "-i", f"{B}/episode.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", sys.argv[2]], check=True)
        print("done")

