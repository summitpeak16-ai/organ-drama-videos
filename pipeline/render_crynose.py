"""Organ Drama, self-drawn edition: 'Why does crying make your nose run?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "cn")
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

# ===== NEW EPISODE CODE =====
def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

# ---------------- characters ----------------
NOSEC = "#F3B192"
TEAR = "#7FD0F7"
TEAR_D = "#3E9FD6"

def nose_body(cc):
    cc.move_to(-85, -300); cc.curve_to(-55, -335, 55, -335, 85, -300)
    cc.curve_to(120, -160, 150, -30, 215, 50); cc.curve_to(300, 130, 280, 265, 170, 272)
    cc.curve_to(95, 320, -95, 320, -170, 272); cc.curve_to(-280, 265, -300, 130, -215, 50)
    cc.curve_to(-150, -30, -120, -160, -85, -300); cc.close_path()

def nose_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, drip=0.0, sniff=0.0):
    """The Nose: a big peachy nose guy with two nostrils at the bottom. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.04 * sniff), s * (1 - 0.04 * sniff))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-380, 80 + sw), (380, -160 - abs(sw))
    elif arms == "up": la, ra = (-360, -170 + sw), (360, -170 - sw)
    elif arms == "point": la, ra = (-360, 160 + sw), (400, -40)
    elif arms == "cover": la, ra = (-150, 230 + 0.3 * sw), (150, 230 - 0.3 * sw)
    else: la, ra = (-360, 230 + sw), (360, 220 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 90, 290), (side * 96, 370), (side * 96, 430)], 26, NOSEC)
        for side in (-1, 1): ellipse(c, side * 104, 438, 40, 18); fill_stroke(c, NOSEC, OWb)
    limb(c, [(-200, 40), (-290, 110), la], 26, NOSEC, hand=True, hand_r=26)
    limb(c, [(200, 40), (290, 110), ra], 26, NOSEC, hand=True, hand_r=26)
    gloss(c, nose_body, NOSEC, hl_pos=(0.3, 0.1))
    for side in (-1, 1):  # nostrils + wing creases
        ellipse(c, side * 92, 235, 44 * (1 + 0.15 * sniff), 24); c.set_source_rgba(*hexc("#5A2418")); c.fill_preserve(); stroke(c, 6)
        c.move_to(side * 205, 120); c.curve_to(side * 170, 160, side * 160, 210, side * 175, 250); stroke(c, 6, (0.6, 0.3, 0.25))
    if drip > 0.02:
        for side in (-1, 1):
            ph = (t * 1.4 + (side + 1) * 0.37) % 1
            c.move_to(side * 92 - 18, 250); c.curve_to(side * 92 - 18, 280 + 60 * drip, side * 92 + 18, 280 + 60 * drip, side * 92 + 18, 250); c.close_path()
            c.set_source_rgba(*hexc(TEAR, 0.9)); c.fill_preserve(); stroke(c, 4)
            wdrop(c, side * 92, 300 + 60 * drip + 140 * ph, 15, (1 - ph) * drip)
    c.restore()
    hf_face(c, x, y - 120 * s, 1.0 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def drop_path(cc):
    cc.move_to(0, -340); cc.curve_to(55, -255, 130, -205, 130, -120); cc.curve_to(130, -40, 70, 0, 0, 0)
    cc.curve_to(-70, 0, -130, -40, -130, -120); cc.curve_to(-130, -205, -55, -255, 0, -340); cc.close_path()

def tear_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Tilly the Teardrop: a glossy sky-blue drop girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-215, -300 + sw), (215, -300 - sw)
    elif arms == "point": la, ra = (-215, -40 + sw), (240, -170)
    elif arms == "surf": la, ra = (-230, -200 + sw), (230, -220 - sw)
    else: la, ra = (-200, -20 + sw), (200, -30 - sw)
    limb(c, [(-115, -120), (-160, -100), la], 14, TEAR, hand=True, hand_r=15)
    limb(c, [(115, -120), (160, -100), ra], 14, TEAR, hand=True, hand_r=15)
    for side in (-1, 1): limb(c, [(side * 40, -20), (side * 44, 10), (side * 48, 30)], 14, TEAR)
    gloss(c, drop_path, TEAR, hl_pos=(0.26, 0.42))
    c.translate(70, -250); c.rotate(0.35); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -120 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 200 * s * math.cos(a), y - 150 * s + 200 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

# ---------------- scene 1: inside the face ----------------
EX, EY = 330, 780           # eye centre
GLX, GLY = 470, 625         # tear gland (upper outer... drawn above the eye)
PUN = (528, 788)            # drain hole at the inner corner
DUCT = [(528, 788), (575, 840), (610, 940), (630, 1040), (668, 1110)]
NX, NY, NS = 810, 1050, 0.66
NOST = [(NX - 92 * NS, NY + 235 * NS), (NX + 92 * NS, NY + 235 * NS)]

def land_t(): return 0.9
def corner_t(): return wtime("F2", "corner", 0.85)
def slide_t(): return wtime("M2", "slides", 0.3)
def flood_t(): return wtime("F3", "flood", 0.85)
def spill_t(): return wtime("M3", "spill", 0.3)
def dripout_t(): return wtime("M3", "drip", 0.55)
def drips():
    ws = [w[1] for w in LN["M3"].get("words", []) if w[0].lower().startswith("drip")]
    return ws[1:4] if len(ws) >= 4 else [LN["M3"]["start"] + LN["M3"]["dur"] * f for f in (0.75, 0.85, 0.95)]

def eye(c, t, pool, cry):
    # skin around the eye + eyelids
    ellipse(c, EX, EY, 250, 175); c.set_source_rgba(*hexc("#F7C6AE")); c.fill_preserve(); stroke(c, 7)
    c.save(); ellipse(c, EX, EY, 205, 118); c.clip()
    c.set_source_rgb(1, 1, 1); c.paint()
    ellipse(c, EX - 10, EY + 4, 78, 78); c.set_source_rgba(*hexc("#5A8F3C")); c.fill()
    ellipse(c, EX - 10, EY + 4, 38, 38); c.set_source_rgba(*hexc("#141414")); c.fill()
    ellipse(c, EX - 34, EY - 22, 16, 16); c.set_source_rgb(1, 1, 1); c.fill()
    if pool > 0.01:  # tear pool rising along the lower lid
        h = 20 + 70 * pool
        c.rectangle(EX - 220, EY + 118 - h, 440, h + 10); c.set_source_rgba(*hexc(TEAR, 0.75)); c.fill()
        c.move_to(EX - 220, EY + 118 - h)
        for k in range(12): c.line_to(EX - 220 + 40 * k, EY + 118 - h + 5 * math.sin(t * 6 + k))
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(4); c.stroke()
    c.restore()
    ellipse(c, EX, EY, 205, 118); stroke(c, 8)
    # lashes + sad brow when crying
    for k in range(6):
        a = math.pi * (1.15 + 0.14 * k); x0, y0 = EX + 205 * math.cos(a), EY + 118 * math.sin(a)
        c.move_to(x0, y0); c.line_to(EX + 240 * math.cos(a), EY + 150 * math.sin(a)); stroke(c, 6)
    c.move_to(EX - 170, EY - 190 - 25 * cry); c.curve_to(EX - 60, EY - 225, EX + 60, EY - 215 + 30 * cry, EX + 170, EY - 175 + 35 * cry); stroke(c, 14, (0.35, 0.2, 0.12))
    # pink corner (caruncle) + drain hole
    ellipse(c, PUN[0] - 4, PUN[1] - 6, 22, 16); fill_stroke(c, "#F2708A", 5)
    ellipse(c, PUN[0], PUN[1], 11, 9); c.set_source_rgba(*hexc("#3A0E18")); c.fill()

def gland(c, t, on):
    g_ = 1 + 0.06 * math.sin(t * (12 if on else 2))
    c.save(); c.translate(GLX, GLY); c.scale(g_, g_)
    c.save(); c.scale(1.5, 1.0); fluff(c, 0, 0, 40, t, 9); c.restore(); fill_stroke(c, "#F79AB0", 6)
    c.restore()

def duct(c, fill, t, trick):
    c.move_to(*DUCT[0])
    for p in DUCT[1:]: c.line_to(*p)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); p_ = c.copy_path()
    stroke(c, 46); c.append_path(p_); c.set_source_rgba(*hexc("#F7B7C4")); c.set_line_width(30); c.stroke()
    if fill > 0.01:
        n = 30; pts = [along(DUCT, fill * k / n) for k in range(n + 1)]
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(*hexc(TEAR)); c.set_line_width(26); c.stroke()
    for k in range(trick):  # little trickle drops sliding down
        q = (t * 0.45 + k / max(1, trick)) % 1; x, y = along(DUCT, q); wdrop(c, x, y + 8, 9)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    ct, sl, fl, sp, do = corner_t(), slide_t(), flood_t(), spill_t(), dripout_t(); dk = drips()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - fl) / 2)
    c.translate(W / 2, H * 0.5); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t)
    flood = ease((t - fl + 0.3) / 1.2)
    cry = ease((t - 0.2) / 0.6)
    pool = 0.15 * cry + 0.85 * flood
    eye(c, t, pool, cry)
    gland(c, t, t > 0.2)
    # tears pouring from the gland across the eye
    nflow = 2 + int(5 * flood)
    for k in range(nflow):
        q = (t * 0.6 + k / nflow) % 1; jy = 35 * math.sin(k * 2.3)
        wdrop(c, GLX - 40 - 260 * q, GLY + 50 + 120 * q + jy, 11 + 7 * flood, min(1, 4 * (1 - q)))
    # spill over the lower lid and down the cheek
    if t > sp - 0.4:
        a = ease((t - sp + 0.4) / 0.5)
        for k in range(4):
            x0 = EX - 120 + 70 * k; ph = (t * 0.7 + k * 0.29) % 1
            c.move_to(x0, EY + 115); c.curve_to(x0 - 6, EY + 250, x0 + 8, EY + 380, x0, EY + 120 + 440 * a)
            c.set_source_rgba(*hexc(TEAR, 0.75)); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            wdrop(c, x0, EY + 180 + 380 * a * ph, 16, a)
    trick = 0 if t < sl - 0.3 else (2 if t < fl - 0.3 else 6)
    duct(c, 0.25 * ease((t - sl) / 1.5) + 0.75 * flood, t, trick)
    # the Nose
    if t < M1["start"]: em, ar = "happy", "idle"
    elif t < F2["start"]: em, ar = "worried", "point"
    elif t < M2["start"]: em, ar = "happy", "idle"
    elif t < F3["start"]: em, ar = "happy", "point"
    elif t < fl - 0.3: em, ar = "happy", "idle"
    elif t < M3["start"]: em, ar = "shock", "up"
    else: em, ar = "panic", "cover"
    dr = ease((t - do + 0.3) / 0.4)
    snf = max(pulse(t, tc, 0.06, 0.2) for tc in dk)
    nose_char(c, NX, NY + 6 * math.sin(t * 2.4), NS, t, em, (-0.8, -0.3) if t < M3["start"] else (0, 0.5), ar, drip=dr, sniff=snf)
    for tc in dk:  # a big drop falls from a nostril on each "drip"
        if tc < t < tc + 0.7:
            u = (t - tc) / 0.7; nx, ny = NOST[dk.index(tc) % 2]; wdrop(c, nx, ny + 30 + 300 * u * u, 22, 1 - 0.6 * u)
    # Tilly: falls from the gland, lands on the eye, walks to the drain hole, slides down the duct, rides out the nostril
    if t < land_t(): tx, ty, rot = lerp(GLX, 300, ease(t / land_t())), lerp(410, 665, ease(t / land_t())), 0.4 * math.sin(t * 6)
    elif t < ct - 0.8: tx, ty, rot = 300, 665, 0
    elif t < ct: u = ease((t - ct + 0.8) / 0.8); tx, ty, rot = lerp(300, PUN[0] - 10, u), lerp(665, PUN[1] - 30, u), 0
    elif t < sl: tx, ty, rot = PUN[0] - 10, PUN[1] - 30, 0
    elif t < sl + 1.6: u = ease((t - sl) / 1.6); tx, ty = along(DUCT, u); ty -= 10; rot = -0.5
    elif t < do: tx, ty, rot = DUCT[-1][0] - 10, DUCT[-1][1] + 20 + 4 * math.sin(t * 5), 0
    else:
        u = ease((t - do) / 0.7); tx, ty, rot = lerp(DUCT[-1][0] - 10, NOST[0][0] - 60, u), lerp(DUCT[-1][1] + 20, 1345, u), 0.4 * (1 - u)
    pm = "happy" if t < M1["start"] else "sass" if t < M2["start"] else "happy" if t < fl - 0.3 else "shock" if t < do else "happy"
    pa = "up" if t < land_t() + 0.4 or (fl - 0.4 < t < M3["start"]) else "point" if F2["start"] < t < M2["start"] else "surf" if sl < t < sl + 1.6 else "idle"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    sq = max(pulse(t, land_t(), 0.08, 0.25), pulse(t, do + 0.7, 0.08, 0.25))
    tear_char(c, tx, ty - bob, 0.42, t, pm, (0.6, 0.2), pa, squash=sq, rot=rot)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 145
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < F2["start"] - 0.1: tag(im, "INSIDE YOUR FACE", 540, 290, 50, (127, 208, 247))
        elif t < M2["start"] - 0.1: tag(im, "TEAR DRAIN HOLE: INNER CORNER", 540, 290, 42, (127, 208, 247))
        elif t < F3["start"] - 0.1: tag(im, "TEAR DUCT = TUBE TO YOUR NOSE", 540, 290, 42, (255, 225, 77))
        elif t < M3["start"] - 0.1: tag(im, "CRYING = TEAR FLOOD!", 540, 290, 50, (231, 76, 60), (255, 255, 255))
        else: tag(im, "TOO MANY TEARS: OVERFLOW!", 540, 290, 46, (255, 160, 60))
        if t > 2.7: tag(im, "TEAR GLAND", GLX + 150, GLY - 50, 28, (255, 255, 255))
        if t > M1["start"] + 0.3: tag(im, "NOSE", NX + 150, NY - 250, 30, (255, 255, 255))
        if t > M2["start"]: tag(im, "TEAR DUCT", 470, 990, 30, (255, 255, 255))
        for tc in dk:
            if tc + 0.01 < t < tc + 0.5:
                u = (t - tc) / 0.5; hic_text(im, 960, 1240 - 120 * dk.index(tc) - 50 * u, max(20, int(80 * back(min(1, u * 3)))), 1 - u, "DRIP!", (127, 208, 247))
    ops.append(labs)

# ---------------- scene 2: the real person crying ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#B9A6E0")[:3]); g.add_color_stop_rgb(1, *hexc("#F3D9EC")[:3]); c.set_source(g); c.paint()
    rrect(c, 60, 1250, 960, 420, 60); fill_stroke(c, "#8E6CC9", OWb)  # sofa
    sb = 6 * abs(math.sin(t * 7)); hx, hy, s = 540, 930 + sb, 1.35
    c.move_to(230, 1560); c.curve_to(240, 1260, 360, 1180, 470, 1170); c.line_to(610, 1170); c.curve_to(720, 1180, 840, 1260, 850, 1560); c.close_path(); fill_stroke(c, "#4AA3DF", OWb)
    c.save(); c.translate(hx, hy); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, "#F7A8A0", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    c.move_to(-126, -20); c.curve_to(-150, -150, -40, -180, 20, -165); c.curve_to(110, -160, 150, -100, 126, -20); c.curve_to(80, -90, -60, -110, -126, -20); c.close_path(); fill_stroke(c, "#5A3A26", 6)
    for side in (-1, 1):  # scrunched crying eyes
        c.move_to(side * 48 - 24, 0); c.curve_to(side * 48 - 10, -14, side * 48 + 10, -14, side * 48 + 24, 0); stroke(c, 6)
        c.move_to(side * 28, -42); c.line_to(side * 68, -54); stroke(c, 6)
        ellipse(c, side * 80, 40, 24, 14); c.set_source_rgba(1, 0.3, 0.35, 0.55); c.fill()
    ellipse(c, 0, 34, 16, 12); fill_stroke(c, "#F28080", 5)
    c.move_to(-26, 82); c.curve_to(-10, 66, 10, 66, 26, 82); stroke(c, 6)  # wobbly frown
    for side in (-1, 1):  # tear streams + falling tears
        c.move_to(side * 48, 10); c.curve_to(side * 52, 50, side * 60, 90, side * 62, 150); c.set_source_rgba(*hexc(TEAR, 0.85)); c.set_line_width(12); c.stroke()
        ph = (t * 1.3 + (side + 1) * 0.3) % 1; wdrop(c, side * 62, 150 + 90 * ph, 10, 1 - ph)
    c.move_to(-8, 44); c.curve_to(-8, 62, 8, 62, 8, 44); c.set_source_rgba(*hexc(TEAR)); c.fill()  # nose drip
    ph = (t * 1.1) % 1; wdrop(c, 0, 66 + 30 * ph, 7, 1 - ph)
    c.restore()
    # hand with a tissue
    tx_, ty_ = 790, 1180 - 20 * abs(math.sin(t * 3))
    limb(c, [(760, 1300), (820, 1260), (tx_, ty_)], 60, "#4AA3DF"); ellipse(c, tx_, ty_, 34, 34); fill_stroke(c, R.SKIN, 6)
    c.move_to(tx_ - 50, ty_ - 20); c.curve_to(tx_ - 30, ty_ - 110, tx_ + 40, ty_ - 120, tx_ + 60, ty_ - 30); c.curve_to(tx_ + 30, ty_ - 50, tx_ - 20, ty_ - 40, tx_ - 50, ty_ - 20); c.close_path(); fill_stroke(c, "#FFFFFF", 6)
    for side in (-1, 1):  # sniffle lines
        for j in range(3): c.move_to(hx + side * (210 + 22 * j), hy - 50 + 30 * j); c.line_to(hx + side * (232 + 22 * j), hy - 30 + 30 * j); stroke(c, 6, (1, 1, 1))
    def labs(im):
        tag(im, "TEARS + RUNNY NOSE = ONE DRAIN", 540, 300, 42, (127, 208, 247))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": tear_char(c, ax, 560 + rr * 1.0, rr / 190, t, "happy")
        else: nose_char(c, ax, 560 + rr * 0.55, rr / 260, t, "happy", drip=0.6)
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def tissue_box(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-30, -50); c.curve_to(-50, -130, 20, -150, 10 + 8 * math.sin(t * 5), -170); c.curve_to(40, -120, 50, -80, 30, -50); c.close_path(); fill_stroke(c, "#FFFFFF", 6)
    rrect(c, -110, -55, 220, 120, 18); fill_stroke(c, "#FF8FB1", 7)
    ellipse(c, 0, -55, 60, 12); c.set_source_rgba(0.4, 0.1, 0.2, 0.6); c.fill()
    for k in range(3): ellipse(c, -60 + 60 * k, 10, 14, 14); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    c.restore()

def water_glass(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-60, -90); c.line_to(60, -90); c.line_to(45, 80); c.line_to(-45, 80); c.close_path(); c.set_source_rgba(0.85, 0.95, 1, 0.6); c.fill()
    c.move_to(-52, -30 + 4 * math.sin(t * 4)); c.line_to(52, -30 - 4 * math.sin(t * 4)); c.line_to(45, 80); c.line_to(-45, 80); c.close_path(); c.set_source_rgba(*hexc(TEAR, 0.9)); c.fill()
    c.move_to(-60, -90); c.line_to(60, -90); c.line_to(45, 80); c.line_to(-45, 80); c.close_path(); stroke(c, 7)
    c.move_to(20, -140); c.line_to(0, 40); stroke(c, 14); c.move_to(20, -140); c.line_to(0, 40); c.set_source_rgba(*hexc("#FF5FA2")); c.set_line_width(7); c.stroke()
    c.restore()

def cool_cloth(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.1)
    rrect(c, -120, -45, 240, 90, 26); fill_stroke(c, "#8FD3FF", 7)
    for k in range(4): c.move_to(-90 + 60 * k, -45); c.line_to(-90 + 60 * k, 45); stroke(c, 4, (1, 1, 1))
    for k in range(3): flake(c, -70 + 70 * k, -95 - 8 * math.sin(t * 4 + k), 20, t + k, 1, 5)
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
    by = 1250 - bob
    ks = [wtime("M4", "blow", 0.05), wtime("M4", "sip", 0.4), wtime("M4", "rest", 0.65)]
    nose_char(c, 370, by, 0.52, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 640, by - 60
        if q == 0: tissue_box(c, px, py, 0.95 * sc_, t)
        elif q == 1: water_glass(c, px, py, 0.95 * sc_, t)
        else: cool_cloth(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    tear_char(c, 860, 1495 - hop, 0.5, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.1, 0.8, 0.2)                      # Tilly falls from the gland
    add(ext("hop"), land_t() - 0.05, 0.4, 0.45)           # and lands on the eye
    add(ext("slide"), slide_t(), 1.6, 0.3)                # slides down the tear duct
    add(ext("slosh"), flood_t() - 0.3, 1.5, 0.4)          # the tear flood
    add(ext("slosh"), spill_t() - 0.2, 1.0, 0.25)         # spilling down the cheeks
    add(ext("slide"), dripout_t(), 0.7, 0.25)             # Tilly rides out of the nostril
    for tc in drips(): add(ext("hop"), tc, 0.18, 0.4)     # drips falling
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFE6EE")[:3]); g.add_color_stop_rgb(1, *hexc("#3E7FC4")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    nose_char(c, 260, 330, 0.72, t, "panic", look=(0.6, 0.1), arms="up", drip=1.0)
    for k in range(5): wdrop(c, 120 + 70 * k, 600 + 30 * (k % 2), 18)
    tear_char(c, 560, 700, 0.62, t, "sass", look=(-1, -0.1), arms="point")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 60 + k * 190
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

