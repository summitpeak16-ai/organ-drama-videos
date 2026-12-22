"""Organ Drama, self-drawn edition: 'Why do your lips crack in winter?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "lp")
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
        if mood == "worried" or mood == "panic": c.move_to(ex - 18 * side, -58); c.line_to(ex + 16 * side, -46)
        elif mood == "angry": c.move_to(ex - 24 * side, -34); c.line_to(ex + 22 * side, -56)
        elif mood == "sass": c.move_to(ex - 18, -48 - (6 if side == 1 else 0)); c.line_to(ex + 18, -50 - (10 if side == 1 else 0))
        else: c.move_to(ex - 16, -48); c.curve_to(ex - 6, -55, ex + 6, -55, ex + 16, -48)
        stroke(c, 5.5)
    my = 60
    if op < 0.08 and not wide:
        fr = mood in ("angry", "worried"); c.move_to(-20, my + (6 if fr else -4)); c.curve_to(-10, my + (-8 if fr else 8), 10, my + (-8 if fr else 8), 20, my + (6 if fr else -4)); stroke(c, 5.5)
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


BRAIN = "#F7A3BD"
BRAIN_D = "#C9708A"
def brain_body(cc):
    cc.save(); cc.scale(1.22, 0.92); fluff(cc, 0, 0, 200, 0, 11); cc.restore()

def brain_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, shiver=0.0, hot=0.0):
    """The Brain: a glossy pink brain guy. Origin at his centre."""
    dx, dy = shake(t, 10 * shiver)
    x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = False; sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-400, 60 + sw), (400, -150 - abs(sw))
    elif arms == "up": la, ra = (-380, -200 + sw), (380, -200 - sw)
    elif arms == "point": la, ra = (-390, 130 + sw), (420, -40)
    else: la, ra = (-390, 200 + sw), (390, 180 - sw)
    limb(c, [(-250, 60), (-320, 110), la], 26, BRAIN, hand=True, hand_r=26)
    limb(c, [(250, 60), (320, 110), ra], 26, BRAIN, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 80, 170), (side * 90, 260), (side * 90, 330)], 26, BRAIN)
        for side in (-1, 1): ellipse(c, side * 98, 338, 40, 18); fill_stroke(c, BRAIN, OWb)
    # brain stem
    rrect(c, -40, 140, 80, 90, 30); fill_stroke(c, dark(BRAIN, 0.9), OWb)
    col = BRAIN if hot < 0.5 else "#FF6B6B"
    gloss(c, brain_body, col, hl_pos=(0.28, 0.16))
    # folds (above the face) and the middle split
    c.set_source_rgba(*hexc(BRAIN_D)); c.set_line_width(7)
    c.move_to(0, -190); c.curve_to(-14, -150, 14, -120, 0, -95); c.stroke()
    for k, (fx, fy) in enumerate(((-170, -110), (-110, -160), (110, -160), (170, -110), (-215, 20), (215, 20))):
        c.move_to(fx - 28, fy); c.curve_to(fx - 10, fy - 26, fx + 10, fy + 26, fx + 28, fy); c.stroke()
    c.restore()
    hf_face(c, x, y + 20 * s, 0.95 * s, t, "brain", mood, look, seed=3, sweat=mood in ("panic", "worried") or hot > 0.5)

def along(P, u):
    d = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L_ = max(0, min(1, u)) * sum(d)
    for k, s_ in enumerate(d):
        if L_ <= s_ or k == len(d) - 1: v = min(1, L_ / s_); return lerp(P[k][0], P[k + 1][0], v), lerp(P[k][1], P[k + 1][1], v)
        L_ -= s_

def wdrop(c, x, y, r, a=1.0, col="#7FD0F7"):
    if r < 1: return
    c.move_to(x, y - 2 * r); c.curve_to(x + r * 0.4, y - r, x + r, y - r * 0.5, x + r, y); c.arc(x, y, r, 0, math.pi)
    c.curve_to(x - r, y - r * 0.5, x - r * 0.4, y - r, x, y - 2 * r); c.close_path(); c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(max(2.5, r * 0.28)); c.stroke()

def flake(c, x, y, r, rot=0.0, a=1.0, lw=None):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(6):
        c.save(); c.rotate(k * math.pi / 3); c.move_to(0, 0); c.line_to(0, -r)
        c.move_to(0, -r * 0.55); c.line_to(-r * 0.25, -r * 0.78); c.move_to(0, -r * 0.55); c.line_to(r * 0.25, -r * 0.78); c.restore()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(lw or max(2, r * 0.16)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()

# ===== NEW EPISODE CODE: Why do your lips crack in winter? =====
def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

LIPC = "#F2546E"
LIPD = "#C98C8C"
CHILC = "#CFEFFF"
CELLC = "#FFC2B0"
CELLD = "#D9A595"

def lips_body(cc):
    cc.move_to(-235, 10)
    cc.curve_to(-200, -60, -120, -125, -62, -122); cc.curve_to(-30, -120, -12, -98, 0, -90)
    cc.curve_to(12, -98, 30, -120, 62, -122); cc.curve_to(120, -125, 200, -60, 235, 10)
    cc.curve_to(190, 120, 90, 160, 0, 160); cc.curve_to(-90, 160, -190, 120, -235, 10); cc.close_path()

def lips_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, dry=0.0):
    """The Lips: a glossy red pair of lips with a face. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = mixc(LIPC, LIPD, dry)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-400, 140 + sw), (430, -60)
    elif arms == "stop": la, ra = (-410, -130 + sw), (410, -140 - sw)
    else: la, ra = (-380, 220 + sw), (380, 210 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 140), (side * 80, 240), (side * 80, 320)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 328, 42, 18); fill_stroke(c, col, OWb)
    limb(c, [(-215, 30), (-300, 100), la], 26, col, hand=True, hand_r=26)
    limb(c, [(215, 30), (300, 100), ra], 26, col, hand=True, hand_r=26)
    gloss(c, lips_body, col, hl_pos=(0.22, 0.2))
    # seam between upper and lower lip
    c.move_to(-225, 14); c.curve_to(-100, 40, 100, 40, 225, 14); c.set_source_rgba(*hexc(dark(col, 0.6))); c.set_line_width(7); c.stroke()
    # lower-lip shine
    ellipse(c, 70, 105, 60, 16); c.set_source_rgba(1, 1, 1, 0.45 * (1 - dry)); c.fill()
    if dry > 0.05:  # dry cracks and peeling flakes
        c.set_source_rgba(0.45, 0.08, 0.12, min(1, dry * 1.6)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (px, py) in ((-150, 70), (-60, 120), (40, 125), (140, 85), (-130, -70), (120, -75)):
            c.move_to(px, py - 26); c.line_to(px + 8, py - 8); c.line_to(px - 6, py + 6); c.line_to(px + 4, py + 24); c.stroke()
    c.restore()
    hf_face(c, x, y - 40 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def chilly_body(cc):
    cc.save(); cc.scale(1.15, 0.86); fluff(cc, 0, 0, 150, 0, 10); cc.restore()

def chilly_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", grow=0.0, rot=0.0):
    """Chilly the Dry Winter Wind: a fluffy icy cloud girl with a pink bow. Origin at her centre."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + grow), s * (1 + grow))
    if arms == "up": la, ra = (-280, -170 + sw), (280, -170 - sw)
    elif arms == "point": la, ra = (-270, 40 + sw), (300, -90)
    else: la, ra = (-260, 50 + sw), (260, 50 - sw)
    # swirly wind tail
    for k, (tx, ty, tr) in enumerate(((-150, 140, 46), (-230, 190, 32), (-290, 225, 20))):
        ellipse(c, tx + 6 * math.sin(t * 5 + k), ty, tr, tr * 0.8); fill_stroke(c, light(CHILC, 0.2), 6)
    limb(c, [(-150, 20), (-200, 40), la], 15, CHILC, hand=True, hand_r=17)
    limb(c, [(150, 20), (200, 40), ra], 15, CHILC, hand=True, hand_r=17)
    gloss(c, lambda cc: chilly_body(cc), CHILC, hl_pos=(0.22, 0.18))
    for k in range(3):  # tiny frost sparkles on her
        flake(c, -90 + k * 90, -95 + (k % 2) * 20, 13, t * 0.8 + k, 0.9, 3.5)
    c.save(); c.translate(-95, -125); c.rotate(-0.35); c.scale(0.55, 0.55)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 10 * s * (1 + grow), 0.72 * s * (1 + grow), t, "acid", mood, look, lashes=True, seed=1); c.restore()

def gust(c, x, y, L, a=0.6, lw=8):
    c.move_to(x, y); c.curve_to(x + L * 0.3, y - 18, x + L * 0.6, y + 18, x + L, y)
    c.rel_curve_to(30, -4, 34, -40, 6, -40)
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def skin_cell(c, x, base, water, k, t):
    """One plump lip-skin cell with a water drop inside; shrinks and wrinkles as it dries."""
    w = 70 * (0.72 + 0.28 * water); h = 104 * (0.74 + 0.26 * water)
    col = mixc(CELLD, CELLC, water)
    rrect(c, x - w / 2, base - h, w, h, 20); fill_stroke(c, col, 6)
    if water > 0.08: wdrop(c, x, base - h * 0.32, 15 * water)
    ey = base - h * 0.72
    for side in (-1, 1): ellipse(c, x + side * 11, ey, 4.5, 6); c.set_source_rgb(0, 0, 0); c.fill()
    if water < 0.6: c.arc(x, ey + 22, 7, math.pi * 1.1, math.pi * 1.9)
    else: c.arc(x, ey + 10, 7, 0.1, math.pi - 0.1)
    stroke(c, 3.5)
    if water < 0.55:
        c.set_source_rgba(0.45, 0.2, 0.15, 0.7); c.set_line_width(3)
        for j in (0.35, 0.55):
            yy = base - h * (1 - j) + 18; c.move_to(x - w * 0.3, yy); c.curve_to(x - w * 0.1, yy - 6, x + w * 0.1, yy + 6, x + w * 0.3, yy); c.stroke()

# ---------------- scene 1: inside the lip skin ----------------
FY = 1120
CX = [70 + 78 * k for k in range(13)]
CRK = [3, 7, 10]
LP = (815, 1285)
HOV = (330, 610)

def suck_t(): return wtime("F2", "suck", 0.5)
def shrink_t(): return wtime("M2", "shrinks", 0.4)
def crack_t(): return wtime("M2", "cracks", 0.85)
def lick_t(): return wtime("F3", "lick", 0.15)
def dry2_t(): return wtime("M3", "dries", 0.3)
LICKD = 1.1

def water(i, t):
    a = ease((t - suck_t() - i * 0.12) / 1.6); b = ease((t - dry2_t() - 0.3 - i * 0.05) / 1.2)
    return max(0.05, 1 - 0.5 * a - 0.32 * b)
def crack_open(t): return 0.6 * back(min(1, max(0, (t - crack_t()) / 0.3))) * (t > crack_t()) + 0.4 * ease((t - dry2_t() - 0.4) / 1.0)
def lips_dry(t): return 0.6 * ease((t - shrink_t()) / 1.5) + 0.4 * ease((t - dry2_t()) / 1.5)
def chilly_pos(t):
    if t < 0.9: u = ease(t / 0.9); return lerp(-220, HOV[0], u), lerp(420, HOV[1], u) - 90 * math.sin(math.pi * u), 0.3 * (1 - u)
    return HOV[0] + 14 * math.sin(t * 1.3), HOV[1] + 12 * math.sin(t * 2.1), 0.04 * math.sin(t * 1.7)
def chilly_grow(t): return 0.1 * ease((t - suck_t()) / 2.0) + 0.07 * ease((t - dry2_t()) / 1.5)
def tongue_x(t):
    u = (t - lick_t()) / LICKD
    if u <= 0: return None, -60
    if u < 0.55: x = lerp(-60, 1150, ease(u / 0.55)); return x, x
    if u < 1: return lerp(1150, -60, ease((u - 0.55) / 0.45)), 1150
    return None, 1150
def bez(p0, p1, p2, u): return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    st_, ct, lt, dt = suck_t(), crack_t(), lick_t(), dry2_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.03 * ease((t - M2["start"]) / 6)
    sx, sy = shake(t, 11 * pulse(t, ct, 0.05, 0.45) + 5 * pulse(t, 0.05, 0.05, 0.5))
    c.translate(W / 2 + sx, H * 0.55 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    # winter air above the lip
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, *hexc("#16306E")[:3]); g.add_color_stop_rgb(1, *hexc("#8CC8EE")[:3])
    c.rectangle(-60, -60, W + 120, FY + 60); c.set_source(g); c.fill()
    for k in range(24):
        fx = (k * 197 + 50 * math.sin(t * 0.9 + k) + t * 60) % (W + 80) - 40; fy = (k * 131 + t * 95) % (FY - 140) + 20
        flake(c, fx, fy, 10 + (k % 3) * 5, t + k, 0.85)
    windy = 0.35 + 0.4 * R.talking("acid", t) + 0.3 * (t < 1.2)
    for k in range(6):
        x0 = ((t * 430 + k * 270) % 1500) - 320; gust(c, x0, 420 + k * 92 + 10 * math.sin(t * 2 + k), 220 + 30 * (k % 3), windy, 8)
    # deeper lip tissue under the skin cells
    g = cairo.LinearGradient(0, FY, 0, H); g.add_color_stop_rgb(0, *hexc("#E9798A")[:3]); g.add_color_stop_rgb(1, *hexc("#A8384F")[:3])
    c.rectangle(-60, FY, W + 120, H - FY + 60); c.set_source(g); c.fill()
    for k, yy in enumerate((1250, 1620, 1820)):
        c.move_to(-60, yy); c.curve_to(250, yy - 70 + 15 * math.sin(t + k), 650, yy + 80, 1140, yy - 10); p_ = c.copy_path()
        c.set_source_rgb(0, 0, 0); c.set_line_width(34); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc("#D1243F")); c.set_line_width(21); c.stroke()
    rrect(c, -40, FY, 1120, 34, 16); fill_stroke(c, "#E8708E", 8)
    co = crack_open(t)
    if co > 0.01:
        for k in CRK:
            x = (CX[k - 1] + CX[k]) / 2; wd = 30 * co
            c.move_to(x - wd, FY - 104); c.line_to(x + wd, FY - 104); c.line_to(x + 4 * co, FY + 40 + 120 * co); c.line_to(x - 4 * co, FY + 40 + 120 * co); c.close_path()
            fill_stroke(c, "#8E1430", 6)
    for i, x in enumerate(CX):
        dx = 0
        for k in CRK:
            if i == k - 1: dx -= 14 * co
            if i == k: dx += 14 * co
        skin_cell(c, x + dx, FY + 4, water(i, t), i, t)
    # spit layer from the lick, then it dries off
    tx, xs = tongue_x(t); ev = ease((t - dt) / 1.4)
    if t > lt and ev < 1:
        a_ = 0.75 * (1 - ev); c.rectangle(0, FY - 124, max(0, xs), 22); c.set_source_rgba(0.55, 0.85, 1, a_); c.fill()
        for k in range(10):
            bx = 40 + k * 105
            if bx < xs: ellipse(c, bx, FY - 128, 10, 8); c.set_source_rgba(1, 1, 1, a_); c.fill()
    if tx is not None:
        ty = FY - 165
        c.move_to(-200, ty - 48); c.line_to(tx - 50, ty - 48); c.curve_to(tx + 20, ty - 48, tx + 30, ty + 48, tx - 50, ty + 48); c.line_to(-200, ty + 48); c.close_path()
        fill_stroke(c, "#FF7F9E", 8)
        c.move_to(-200, ty); c.line_to(tx - 70, ty); c.set_source_rgba(*hexc("#D9456A")); c.set_line_width(6); c.stroke()
    cx_, cy_, crot = chilly_pos(t); gr = chilly_grow(t); mouth = (cx_, cy_ + 32 * (1 + gr))
    # water drops sucked up into Chilly
    for i in range(13):
        for j in range(2):
            t0 = st_ + i * 0.11 + j * 0.9; u = (t - t0) / 0.75
            if 0 < u < 1:
                p0 = (CX[i], FY - 70); p2 = mouth; p1 = ((p0[0] + p2[0]) / 2 + 60, min(p0[1], p2[1]) - 260)
                px, py = bez(p0, p1, p2, ease(u)); wdrop(c, px, py, 17 * (1 - 0.45 * u))
    # spit evaporating up to her
    if dt - 0.1 < t < dt + 1.8:
        for k in range(9):
            t0 = dt + k * 0.12; u = (t - t0) / 1.1
            if 0 < u < 1:
                p0 = (70 + k * 115, FY - 130); p1 = (p0[0], 800); px, py = bez(p0, p1, mouth, u)
                c.move_to(px, py + 40)
                for j in range(4): c.rel_curve_to(14, -8, -14, -12, 0, -20)
                c.set_source_rgba(1, 1, 1, 0.85 * (1 - u)); c.set_line_width(7); c.stroke()
    # the Lips
    if t < M1["start"]: em, ar = "shock", "idle"
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = ("worried", "stop") if t > st_ else ("happy", "idle")
    elif t < F3["start"]: em, ar = ("panic", "stop") if t > ct - 0.1 else ("worried", "stop")
    elif t < M3["start"]: em, ar = ("shock", "idle") if t > lt else ("worried", "idle")
    else: em, ar = ("angry", "point") if t < dt + 0.4 else ("panic", "point")
    lips_char(c, LP[0], LP[1] + 4 * math.sin(t * 2.4), 0.5, t, em, (-0.6, -0.6), ar, dry=lips_dry(t))
    cm = "sass" if t < M2["start"] else "shock" if t < F3["start"] else "happy" if t < M3["start"] else "shock"
    if t < 1.2: cm = "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    chilly_char(c, cx_, cy_ - bob, 0.5, t, cm, (0.5, 0.6), "up" if t < M1["start"] else "point" if F3["start"] < t < M3["start"] else "idle", gr, crot)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 215 + k * 140
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < M1["start"] - 0.1: tag(im, "DRY WINTER AIR", 540, 290, 48, (207, 239, 255))
        elif t < F2["start"] - 0.1: tag(im, "LIP SKIN IS SUPER THIN", 540, 290, 48, (255, 194, 176))
        elif t < M2["start"] - 0.1: tag(im, "DRY AIR PULLS OUT WATER", 540, 290, 46, (127, 208, 247))
        elif t < F3["start"] - 0.1: tag(im, "NO WATER = CRACKS", 540, 290, 48, (231, 76, 60), (255, 255, 255))
        elif t < M3["start"] - 0.1: tag(im, "LICKING HELPS?", 540, 290, 48, (255, 127, 158))
        else: tag(im, "SPIT DRIES = EVEN DRIER LIPS", 540, 290, 42, (255, 225, 77))
        tag(im, "WINTER AIR", 860, 410, 28, (207, 239, 255))
        if t > M1["start"] + 0.3: tag(im, "LIP SKIN", 170, FY + 120, 32, (255, 194, 176)); tag(im, "LIPS", LP[0] - 160, LP[1] - 105, 30, (242, 84, 110), (255, 255, 255))
        if t > wtime("M1", "oil", 0.7) - 0.2: tag(im, "NO OIL GLANDS", 470, FY + 120, 32, (255, 255, 255))
        if st_ < t < st_ + 1.6: hic_text(im, 600, 790, int(120 * back(min(1, (t - st_) / 0.25))), 1.0, "SLURP!", (127, 208, 247))
        if ct < t < ct + 1.4: hic_text(im, 560, 800, int(140 * back(min(1, (t - ct) / 0.25))), 1.0, "CRACK!", (255, 90, 80))
        if lt + 0.1 < t < lt + 1.1: hic_text(im, 720, 780, int(120 * back(min(1, (t - lt - 0.1) / 0.25))), 1.0, "LICK!", (255, 127, 158))
    ops.append(labs)

# ---------------- scene 2: out in the cold ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#2E5C9E")[:3]); g.add_color_stop_rgb(1, *hexc("#A9D8F5")[:3]); c.set_source(g); c.paint()
    for k in range(30):
        fx = (k * 173 + 40 * math.sin(t + k)) % W; fy = (k * 113 + t * 120) % H; flake(c, fx, fy, 10 + (k % 3) * 5, t + k, 0.9)
    for k in range(4): gust(c, ((t * 380 + k * 330) % 1500) - 300, 820 + k * 140, 240, 0.55, 9)
    c.move_to(-40, 1960); c.line_to(-40, 1500); c.curve_to(300, 1440, 780, 1460, 1120, 1500); c.line_to(1120, 1960); c.close_path(); fill_stroke(c, "#F4FBFF", OWb)
    hx, hy, s = 540, 1030, 1.35
    c.move_to(230, 1560); c.curve_to(240, 1340, 380, 1265, 480, 1250); c.line_to(600, 1250); c.curve_to(700, 1265, 840, 1340, 850, 1560); c.close_path(); fill_stroke(c, "#3D7BD9", OWb)
    c.save(); c.translate(hx, hy); c.rotate(0.03 * math.sin(t * 4)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 130), R.SKIN, lw=6, hl=False)
    # knitted beanie with a pom-pom
    c.move_to(-128, -30); c.curve_to(-140, -190, 140, -190, 128, -30); c.close_path(); fill_stroke(c, "#E74C6F", 6)
    rrect(c, -138, -62, 276, 52, 24); fill_stroke(c, "#FFFFFF", 6)
    ellipse(c, 0, -178, 34, 34); fill_stroke(c, "#FFFFFF", 6)
    for side in (-1, 1):
        c.move_to(side * 46 - 22, 14); c.curve_to(side * 46 - 8, 2, side * 46 + 8, 2, side * 46 + 22, 14); stroke(c, 6)  # wincing eyes
        c.move_to(side * 24, -14); c.line_to(side * 66, -2); stroke(c, 6)
        ellipse(c, side * 82, 44, 20, 11); c.set_source_rgba(1, 0.35, 0.45, 0.6); c.fill()
    # cracked, sore lips
    c.save(); c.translate(0, 82); c.scale(0.24, 0.2); lips_body(c); c.set_source_rgba(*hexc("#D0586A")); c.fill_preserve(); stroke(c, 26); c.restore()
    c.set_source_rgba(0.45, 0.05, 0.1, 1); c.set_line_width(3.5)
    for px in (-30, -8, 16, 36):
        c.move_to(px, 72); c.line_to(px + 4, 82); c.line_to(px - 2, 90); c.stroke()
    c.restore()
    # scarf
    c.move_to(330, 1215); c.curve_to(430, 1270, 650, 1270, 750, 1215); c.line_to(760, 1290); c.curve_to(650, 1340, 430, 1340, 320, 1290); c.close_path(); fill_stroke(c, "#F4A940", OWb)
    rrect(c, 640, 1270, 80, 200, 20); fill_stroke(c, "#F4A940", OWb)
    limb(c, [(320, 1420), (300, 1270), (415 + 6 * math.sin(t * 8), 1175)], 56, "#3D7BD9", hand=True, hand_r=40, skin=R.SKIN)
    def labs(im):
        tag(im, "DRY AIR + LICKING = CRACKED LIPS", 540, 300, 40, (255, 225, 77))
        hic_text(im, 540, 760, int((96 + 5 * math.sin(t * 14)) * back(min(1, (t - st) / 0.35))), 1.0, "OUCH!", (255, 90, 80))
        tag(im, "CRACKED FOR WEEKS? SEE A DOCTOR", 540, 1385, 36, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#16306E" if who == "acid" else "#FFE3D6")); c.paint()
        if who == "acid": chilly_char(c, ax + 10, 575, rr / 200, t, "happy")
        else: lips_char(c, ax, 585, rr / 260, t, "worried", dry=0.7)
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def balm(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(t * 3)); c.scale(s, s)
    rrect(c, -48, -10, 96, 150, 18); fill_stroke(c, "#5DADE2", 7)
    rrect(c, -40, -70, 80, 64, 14); fill_stroke(c, "#FFFFFF", 6)
    c.move_to(-36, -70); c.line_to(-36, -110); c.curve_to(-30, -150, 30, -130, 36, -110); c.line_to(36, -70); c.close_path(); fill_stroke(c, "#FF7FA8", 6)
    ellipse(c, -16, 50, 10, 40); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    c.restore()

def humidifier(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1; c.move_to(-20 + k * 20, -70 - 120 * ph)
        for j in range(3): c.rel_curve_to(14, -8, -14, -12, 0, -20)
        c.set_source_rgba(0.5, 0.75, 0.9, 1 - ph); c.set_line_width(7); c.stroke()
    c.move_to(-80, 90); c.curve_to(-95, -40, -50, -70, 0, -72); c.curve_to(50, -70, 95, -40, 80, 90); c.close_path(); fill_stroke(c, "#FFFFFF", 7)
    rrect(c, -90, 70, 180, 40, 14); fill_stroke(c, "#7FD0F7", 7)
    wdrop(c, 0, 25, 22)
    c.restore()

def no_lick(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 105, 105); fill_stroke(c, "#FFFFFF", 8)
    c.move_to(-34, -50); c.line_to(-34, 20); c.curve_to(-34, 70, 34, 70, 34, 20); c.line_to(34, -50); c.close_path(); fill_stroke(c, "#FF7F9E", 7)
    c.move_to(0, -40); c.line_to(0, 30); c.set_source_rgba(*hexc("#D9456A")); c.set_line_width(6); c.stroke()
    c.new_sub_path(); c.arc(0, 0, 92, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(22); c.stroke()
    c.move_to(-65, -65); c.line_to(65, 65); c.stroke()
    c.restore()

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
    by = 1300 - bob
    ks = [wtime("M4", "use", 0.05), wtime("M4", "run", 0.3), wtime("M4", "stop", 0.7)]
    lips_char(c, 370, by, 0.58, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 690, by - 110
        if q == 0: balm(c, px, py, 0.95 * sc_, t)
        elif q == 1: humidifier(c, px, py, 0.95 * sc_, t)
        else: no_lick(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    chilly_char(c, 860, 1370 - hop, 0.62, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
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
        a, _ = sf.read(f"{B}/{l['id']}.wav", dtype="float32")
        if a.ndim > 1: a = a.mean(1)
        s = int(l["start"] * SR); voice[s:s + len(a)] += a[: n - s]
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
    add(ext("slide"), 0.05, 0.8, 0.25)                 # Chilly swoops in on the wind
    add(ext("slosh"), suck_t(), 2.2, 0.3)              # water drops sucked out of the skin cells
    add(ext("squeeze"), shrink_t(), 0.8, 0.25)         # cells shrink
    add(ext("hop"), crack_t() - 0.03, 0.35, 0.45)      # the skin cracks open
    add(ext("slide"), lick_t(), LICKD, 0.3)            # tongue swipes across
    add(ext("climb"), dry2_t(), 1.5, 0.15)             # spit evaporates upward
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)       # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#BFE6FF")[:3]); g.add_color_stop_rgb(1, *hexc("#16306E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    for k in range(16): flake(c, (k * 211) % TW, (k * 137) % TH, 14 + (k % 3) * 6, k, 0.8)
    lips_char(c, 340, 430, 0.95, t, "panic", look=(0.4, -0.2), arms="up", dry=0.75)
    for k in range(3): gust(c, 820 - k * 40, 520 + k * 60, 200, 0.9, 12)
    chilly_char(c, 1080, 590, 0.42, t, "sass", look=(-1, -0.1), arms="point")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 30 + k * 190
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


