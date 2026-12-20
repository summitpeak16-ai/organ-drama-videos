"""Organ Drama, self-drawn edition: 'Why does your voice sound weird on recordings?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "vo")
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
EARC = "#F3B192"
WAVEC = "#B99CFF"

def ear_body(cc):
    cc.move_to(-60, -300); cc.curve_to(150, -345, 265, -185, 232, -20); cc.curve_to(212, 120, 125, 170, 95, 240)
    cc.curve_to(65, 320, -60, 332, -92, 262); cc.curve_to(-122, 192, -62, 150, -82, 90); cc.curve_to(-185, 0, -225, -250, -60, -300); cc.close_path()

def ear_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, buzz=0.0):
    """The Ear: a big peachy ear guy. Origin at his centre."""
    dx, dy = shake(t, 8 * buzz); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-360, 60 + sw), (380, -160 - abs(sw))
    elif arms == "up": la, ra = (-340, -190 + sw), (360, -190 - sw)
    elif arms == "point": la, ra = (-360, 150 + sw), (400, -40)
    elif arms == "cover": la, ra = (-140, -60 + 0.3 * sw), (150, -70 - 0.3 * sw)
    else: la, ra = (-340, 220 + sw), (350, 210 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 60, 280), (side * 70, 360), (side * 70, 420)], 26, EARC)
        for side in (-1, 1): ellipse(c, side * 78, 428, 40, 18); fill_stroke(c, EARC, OWb)
    limb(c, [(-150, 20), (-260, 90), la], 26, EARC, hand=True, hand_r=26)
    limb(c, [(200, 40), (290, 110), ra], 26, EARC, hand=True, hand_r=26)
    gloss(c, ear_body, EARC, hl_pos=(0.3, 0.12))
    c.move_to(-40, -230); c.curve_to(120, -270, 190, -140, 160, -30); c.curve_to(140, 60, 70, 100, 40, 170); stroke(c, 7, (0.62, 0.32, 0.25))
    ellipse(c, 10, 120, 46, 38); c.set_source_rgba(*hexc("#5A2418")); c.fill_preserve(); stroke(c, 6)
    c.restore()
    hf_face(c, x + 30 * s, y - 110 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def arcs(c, x, y, r, t, n=3, a=1.0, col=(1, 1, 1), lw=7):
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1; rr = r * (0.6 + ph)
        for side in (-1, 1):
            c.arc(x, y, rr, (0 if side == 1 else math.pi) - 0.55, (0 if side == 1 else math.pi) + 0.55)
            c.set_source_rgba(*col, a * (1 - ph)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def wave_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Wavy the Sound Wave: a lavender round girl with wave ripples and a pink bow. Origin at her bottom centre."""
    arcs(c, x, y - 120 * s, 170 * s, t, 3, 0.9, (1, 1, 1), max(3, 9 * s))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-215, -300 + sw), (215, -300 - sw)
    elif arms == "point": la, ra = (-215, -40 + sw), (240, -170)
    elif arms == "surf": la, ra = (-230, -200 + sw), (230, -220 - sw)
    else: la, ra = (-200, -20 + sw), (200, -30 - sw)
    limb(c, [(-110, -120), (-160, -100), la], 14, WAVEC, hand=True, hand_r=15)
    limb(c, [(110, -120), (160, -100), ra], 14, WAVEC, hand=True, hand_r=15)
    for side in (-1, 1): limb(c, [(side * 40, -20), (side * 44, 10), (side * 48, 30)], 14, WAVEC)
    def bp(cc):  # round body with a wavy top edge
        cc.move_to(-125, -120)
        for k in range(7): cc.curve_to(-125 + 36 * k + 12, -250 - 22 * math.sin(t * 6 + k), -125 + 36 * k + 24, -250 + 22 * math.sin(t * 6 + k), -125 + 36 * (k + 1), -235 + (0 if k < 6 else 115))
        cc.curve_to(130, -40, 70, 0, 0, 0); cc.curve_to(-70, 0, -130, -40, -125, -120); cc.close_path()
    gloss(c, bp, WAVEC, hl_pos=(0.24, 0.3))
    c.translate(80, -235); c.rotate(0.35); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -120 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def mic(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    limb(c, [(0, 60), (0, 115), (0, 170)], 16, "#555555"); ellipse(c, 0, 178, 70, 16); fill_stroke(c, "#555555", 6)
    rrect(c, -48, -90, 96, 150, 46); fill_stroke(c, "#8A8A8A", 7)
    for k in range(4): c.move_to(-40, -60 + 26 * k); c.line_to(40, -60 + 26 * k); stroke(c, 4, (0.3, 0.3, 0.3))
    ellipse(c, 0, 75, 28, 10); fill_stroke(c, "#E74C3C", 5); c.restore()

# ---------------- scene 1: inside the head ----------------
HX, HY = 520, 880
MOUTH = (205, 1040)
EARX, EARY, EARS = 870, 900, 0.5
COCH = (690, 905)
AIR = [(150, 980), (110, 760), (210, 520), (520, 455), (830, 540), (930, 700), (820, 930)]
BONE = [(240, 1080), (330, 1180), (520, 1210), (660, 1100), (COCH[0], COCH[1])]

def land_t(): return 0.8
def air_t(): return wtime("F2", "air", 0.4)
def bone_t(): return wtime("M2", "bones", 0.5)
def deep_t(): return wtime("F3", "deeper", 0.8)
def rec_t(): return wtime("M3", "recording", 0.3)
def high_t(): return wtime("M3", "higher", 0.75)

def head(c, t, buzz):
    # head profile facing left, with a nose bump and the skull inside
    def hp(cc):
        cc.move_to(250, 520); cc.curve_to(420, 380, 760, 400, 870, 620); cc.curve_to(940, 780, 900, 1080, 800, 1200)
        cc.curve_to(720, 1300, 560, 1320, 420, 1280); cc.curve_to(320, 1250, 250, 1180, 230, 1110)
        cc.curve_to(200, 1090, 175, 1060, 200, 1030); cc.curve_to(170, 1000, 175, 960, 200, 950)
        cc.curve_to(150, 920, 120, 880, 175, 840); cc.curve_to(170, 720, 190, 600, 250, 520); cc.close_path()
    gloss(c, hp, "#F7C6AE", hl=False)
    wob = 6 * buzz * math.sin(t * 60)
    c.save(); c.translate(HX, HY - 20); c.scale(1 + wob / 300, 1 - wob / 300)
    c.save(); c.scale(1.0, 1.0); ellipse(c, 0, -60, 255, 290); c.restore()
    p_ = c.copy_path(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(44); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc(mixc("#FFF4DC", "#FFE14D", buzz))); c.set_line_width(30); c.stroke()
    c.restore()
    # jaw bone
    c.move_to(240, 1080); c.curve_to(330, 1200, 560, 1230, 660, 1100); p_ = c.copy_path(); c.set_source_rgb(0, 0, 0); c.set_line_width(40); c.stroke()
    c.append_path(p_); c.set_source_rgba(*hexc(mixc("#FFF4DC", "#FFE14D", buzz))); c.set_line_width(26); c.stroke()
    # lips
    ellipse(c, MOUTH[0] + 10, MOUTH[1], 30, 16); fill_stroke(c, "#E8707F", 6)

def cochlea(c, x, y, t, glow):
    if glow > 0.02:
        g = cairo.RadialGradient(x, y, 10, x, y, 110); g.add_color_stop_rgba(0, 1, 0.9, 0.3, 0.7 * glow); g.add_color_stop_rgba(1, 1, 0.9, 0.3, 0); c.set_source(g); c.arc(x, y, 110, 0, 2 * math.pi); c.fill()
    c.move_to(x, y)
    for k in range(60):
        a = k * 0.32; r = 4 + k * 0.9; c.line_to(x + r * math.cos(a), y + r * math.sin(a))
    p_ = c.copy_path(); stroke(c, 22); c.append_path(p_); c.set_source_rgba(*hexc("#F79AB0")); c.set_line_width(12); c.stroke()

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    at, bt, dt, rt, ht = air_t(), bone_t(), deep_t(), rec_t(), high_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0)
    c.translate(W / 2, H * 0.5); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, top="#3B2A6B", bot="#7E5BB5")
    buzz = ease((t - bt + 0.4) / 0.4) * (1 - ease((t - rt) / 0.6))
    head(c, t, buzz)
    # air route (dashed) over the top of the head
    if t > F2["start"] - 0.2:
        a = ease((t - F2["start"] + 0.2) / 0.5) * (1 - 0.6 * ease((t - bt) / 0.5) + 0.6 * ease((t - rt) / 0.5))
        c.move_to(*AIR[0]); [c.line_to(*p) for p in AIR[1:]]
        c.set_dash([26, 22], -t * 80); c.set_source_rgba(1, 1, 1, a); c.set_line_width(10); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.set_dash([])
    # bone route: yellow buzz pulses along the jaw to the inner ear
    if buzz > 0.02:
        for k in range(5):
            q = (t * 0.8 + k / 5) % 1; x, y = along(BONE, q); bolt(c, x, y, 1.0, buzz)
        for k in range(8):
            a = k * math.pi / 4; c.move_to(HX + 330 * math.cos(a), HY - 60 + 360 * math.sin(a)); c.rel_line_to(24 * math.cos(a), 24 * math.sin(a)); stroke(c, 6, (1, 0.88, 0.3))
    cochlea(c, COCH[0], COCH[1], t, max(buzz, pulse(t, at + 1.2, 0.1, 0.5)))
    # mouth sound waves while talking
    arcs(c, MOUTH[0] - 20, MOUTH[1], 70, t, 3, 0.8)
    # the Ear on the side of the head
    if t < M1["start"]: em, ar = "happy", "idle"
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = "happy", "idle"
    elif t < F3["start"]: em, ar = "shock" if t < bt + 0.6 else "happy", "point"
    elif t < M3["start"]: em, ar = "happy", "up"
    elif t < ht: em, ar = "worried", "point"
    else: em, ar = "panic", "cover"
    ear_char(c, EARX, EARY + 5 * math.sin(t * 2.4), EARS, t, em, (-0.8, 0.1), ar, buzz=0.6 * buzz)
    # microphone slides in for the recording
    if t > rt - 0.3:
        u = ease((t - rt + 0.3) / 0.5); mic(c, lerp(-120, 110, u), 1240, 0.8, t)
    # Wavy: pops out of the mouth, rides the air route to the ear hole, then floats by the head
    if t < land_t(): wx, wy = lerp(MOUTH[0], 120, ease(t / land_t())), lerp(MOUTH[1], 960, ease(t / land_t())); rot = 0.3 * math.sin(t * 8)
    elif t < at - 0.2: wx, wy, rot = 120, 960, 0
    elif t < at + 1.4: u = ease((t - at + 0.2) / 1.6); wx, wy = along(AIR, u); wy += 40; rot = 0.3 * math.sin(t * 6)
    elif t < rt - 0.4: wx, wy, rot = AIR[-1][0] - 10, AIR[-1][1] + 40, 0
    else: u = ease((t - rt + 0.4) / 0.9); wx, wy, rot = lerp(AIR[-1][0] - 10, 260, u), lerp(AIR[-1][1] + 40, 1330, u), 0
    pm = "happy" if t < M1["start"] else "sass" if t < M2["start"] else "shock" if t < F3["start"] else "happy" if t < M3["start"] else "sass"
    pa = "up" if t < land_t() + 0.4 else "point" if F2["start"] < t < at - 0.2 or F3["start"] < t < M3["start"] else "surf" if at - 0.2 < t < at + 1.4 else "idle"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    wave_char(c, wx, wy - bob, 0.4, t, pm, (0.6, 0.0), pa, squash=pulse(t, land_t(), 0.08, 0.25), rot=rot)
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
        if t < F2["start"] - 0.1: tag(im, "YOU HEAR YOURSELF 2 WAYS", 540, 290, 46, (185, 156, 255))
        elif t < M2["start"] - 0.1: tag(im, "WAY 1: THROUGH THE AIR", 540, 290, 48, (255, 255, 255))
        elif t < F3["start"] - 0.1: tag(im, "WAY 2: SKULL BONES BUZZ", 540, 290, 48, (255, 225, 77))
        elif t < M3["start"] - 0.1: tag(im, "BONE BUZZ = DEEPER VOICE", 540, 290, 46, (255, 160, 60))
        else: tag(im, "RECORDING = AIR ONLY", 540, 290, 50, (231, 76, 60), (255, 255, 255))
        if t > F3["start"] - 0.1:  # pitch meter
            d = ImageDraw.Draw(im); f = mont(28)
            pos = 0.5 - 0.4 * ease((t - dt + 0.6) / 0.6) + 0.8 * ease((t - ht) / 0.6)
            d.text((60, 378), "DEEP", font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
            d.text((905, 378), "HIGH", font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
            d.rounded_rectangle((170, 380, 890, 420), radius=20, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
            mx = 170 + int(720 * pos); d.ellipse((mx - 26, 374, mx + 26, 426), fill=(255, 225, 77), outline=(0, 0, 0), width=6)
        if t > M1["start"] + 0.3: tag(im, "EAR", EARX + 70, EARY - 190, 30, (255, 255, 255))
        if F2["start"] < t: tag(im, "AIR", 520, 455, 30, (255, 255, 255))
        if t > M2["start"]: tag(im, "SKULL BONE", 470, 590, 30, (255, 244, 220)); tag(im, "INNER EAR", COCH[0] - 20, COCH[1] + 95, 26, (255, 255, 255))
        if t > ht: hic_text(im, 620, 1335, 70, 1.0, "HIGH + THIN", (255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person hearing their recording ----------------
def phone(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.15)
    rrect(c, -70, -130, 140, 260, 26); fill_stroke(c, "#2D2D3A", 7); rrect(c, -55, -110, 110, 210, 14); c.set_source_rgba(*hexc("#7FD0F7")); c.fill()
    for k in range(7): h = 20 + 50 * abs(math.sin(t * 9 + k)); c.rectangle(-45 + 14 * k, -10 - h / 2, 8, h); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFD18A")[:3]); g.add_color_stop_rgb(1, *hexc("#FFF1D6")[:3]); c.set_source(g); c.paint()
    hx, hy, s = 540, 930, 1.35
    c.move_to(230, 1560); c.curve_to(240, 1260, 360, 1180, 470, 1170); c.line_to(610, 1170); c.curve_to(720, 1180, 840, 1260, 850, 1560); c.close_path(); fill_stroke(c, "#2ECC71", OWb)
    c.save(); c.translate(hx, hy); c.rotate(-0.08 + 0.03 * math.sin(t * 5)); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, "#F7A8A0", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    c.move_to(-126, -20); c.curve_to(-150, -150, -40, -180, 20, -165); c.curve_to(110, -160, 150, -100, 126, -20); c.curve_to(80, -90, -60, -110, -126, -20); c.close_path(); fill_stroke(c, "#2B1D16", 6)
    for side in (-1, 1):  # cringe: one eye squeezed, one wide
        if side == -1: c.move_to(-72, -6); c.line_to(-48, 4); c.line_to(-72, 14); stroke(c, 6)
        else:
            ellipse(c, 48, 0, 25, 28); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5); ellipse(c, 44, 4, 11, 12); c.set_source_rgba(*hexc("#3A2116")); c.fill()
        c.move_to(side * 28, -46 - (8 if side == 1 else 0)); c.line_to(side * 68, -40 - (14 if side == 1 else 0)); stroke(c, 6)
    ellipse(c, 0, 34, 15, 11); fill_stroke(c, "#F28080", 5)
    c.move_to(-36, 78); c.line_to(36, 78); c.line_to(30, 92); c.line_to(-30, 92); c.close_path(); fill_stroke(c, "#FFFFFF", 5)  # grimace
    for k in range(5): c.move_to(-24 + 12 * k, 78); c.line_to(-24 + 12 * k, 92); stroke(c, 3)
    c.restore()
    px, py = 800, 1040 + 8 * math.sin(t * 3)
    limb(c, [(760, 1300), (840, 1220), (px, py + 90)], 60, "#2ECC71"); phone(c, px, py, 0.9, t)
    arcs(c, px - 20, py - 40, 90, t, 3, 0.9, (0.2, 0.2, 0.2))
    def labs(im):
        tag(im, "RECORDING = HOW OTHERS HEAR YOU", 540, 300, 40, (185, 156, 255))
        hic_text(im, 300, 1200, int(80 * back(min(1, (t - st) / 0.4))), 1.0, "HUH?!", (255, 225, 77))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": wave_char(c, ax, 560 + rr * 1.0, rr / 190, t, "happy")
        else: ear_char(c, ax - 10, 560 + rr * 0.5, rr / 250, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def bubble(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -80, 220, 140, 50); c.move_to(-40, 55); c.line_to(-70, 110); c.line_to(0, 58); fill_stroke(c, "#FFFFFF", 7)
    for k in range(3): ellipse(c, -50 + 50 * k, -10 + 8 * math.sin(t * 4 - k), 14, 14); c.set_source_rgba(*hexc("#9B59B6")); c.fill()
    c.restore()

def grin(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.1 * math.sin(t * 5))
    ellipse(c, 0, 0, 90, 90); fill_stroke(c, "#FFD24A", 7)
    for side in (-1, 1): c.move_to(side * 45 - 16, -26); c.line_to(side * 45 + 16 * (1 if side == -1 else -1) * -1, -14); stroke(c, 7)
    rrect(c, -50, 18, 100, 40, 12); fill_stroke(c, "#FFFFFF", 6)
    for k in range(4): c.move_to(-30 + 20 * k, 18); c.line_to(-30 + 20 * k, 58); stroke(c, 4)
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
    by = 1270 - bob
    ks = [wtime("M4", "listen", 0.05), wtime("M4", "speak", 0.4), wtime("M4", "everyone", 0.75)]
    ear_char(c, 370, by, 0.52, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 650, by - 80
        if q == 0: mic(c, px, py - 40, 0.8 * sc_, t)
        elif q == 1: bubble(c, px, py, 0.95 * sc_, t)
        else: grin(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    wave_char(c, 860, 1495 - hop, 0.5, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 0.7, 0.2)                     # Wavy pops out of the mouth
    add(ext("hop"), land_t() - 0.05, 0.4, 0.45)           # and lands
    add(ext("slide"), air_t() - 0.2, 1.6, 0.3)            # rides the air route to the ear
    for k in range(5): add(ext("squeeze"), bone_t() - 0.3 + 0.25 * k, 0.2, 0.22)  # skull bones buzz
    add(ext("slide"), rec_t() - 0.3, 0.6, 0.25)           # the microphone slides in
    add(ext("slide"), rec_t() - 0.4, 0.9, 0.15)           # Wavy floats down to it
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFF1D6")[:3]); g.add_color_stop_rgb(1, *hexc("#6A47B8")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    ear_char(c, 175, 340, 0.66, t, "panic", look=(0.6, 0.1), arms="cover")
    mic(c, 470, 560, 0.7, t)
    wave_char(c, 620, 700, 0.6, t, "sass", look=(-1, -0.1), arms="point")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 140), (text2, (255, 225, 77), 150))):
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

