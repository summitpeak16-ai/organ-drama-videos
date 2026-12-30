"""Organ Drama: "Why do you get butterflies in your stomach?" (self-drawn)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "bt")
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

# ===== NEW EPISODE CODE: Why does your heart pound when you're scared? =====
def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))
def wtime(lid, word, frac=0.4):
    ln = LN[lid]
    for w in ln.get("words", []):
        if w[0].lower().strip(",.!?").startswith(word): return w[1]
    return ln["start"] + ln["dur"] * frac
def wtimes(lid, word):
    r = [w[1] for w in LN[lid].get("words", []) if w[0].lower().strip(",.!?").startswith(word)]
    return r or [LN[lid]["start"] + LN[lid]["dur"] * f for f in (0.6, 0.75, 0.9)]

HEARTC = "#E84A5F"
ADDC = "#FFC23D"
BLOODC = "#D7263D"
GOLD = "#FFD23F"

def bez(p0, p1, p2, p3, u):
    v = 1 - u
    return (v**3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u**3 * p3[0],
            v**3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u**3 * p3[1])
def samp(P, n=40): return [bez(*P, k / n) for k in range(n + 1)]

def along(P, u):
    d = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L_ = max(0, min(1, u)) * sum(d)
    for k, s_ in enumerate(d):
        if L_ <= s_ or k == len(d) - 1: v = min(1, L_ / max(s_, 1e-6)); return lerp(P[k][0], P[k + 1][0], v), lerp(P[k][1], P[k + 1][1], v)
        L_ -= s_

def wdrop(c, x, y, r, a=1.0, col="#7FD0F7"):
    if r < 1: return
    c.move_to(x, y - 2 * r); c.curve_to(x + r * 0.4, y - r, x + r, y - r * 0.5, x + r, y); c.arc(x, y, r, 0, math.pi)
    c.curve_to(x - r, y - r * 0.5, x - r * 0.4, y - r, x, y - 2 * r); c.close_path(); c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(max(2.5, r * 0.28)); c.stroke()

def tube(c, P, w, col, alpha=1.0):
    pts = samp(P, 30)
    for lw, cc_ in ((w + 16, "#000000"), (w, col)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(cc_, alpha)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def cell(c, x, y, r, col=BLOODC):
    ellipse(c, x, y, r, r * 0.8); c.set_source_rgba(*hexc(col)); c.fill_preserve(); c.set_source_rgba(0, 0, 0); c.set_line_width(3.5); c.stroke()
    ellipse(c, x, y, r * 0.45, r * 0.32); c.set_source_rgba(*hexc(dark(col, 0.7))); c.fill()
def breath_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, -60, 0, 80, 90); fill_stroke(c, R.SKIN, 7)
    ellipse(c, -40, -20, 8, 10); c.set_source_rgb(0, 0, 0); c.fill()
    ellipse(c, 12, 30, 12, 10); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 5)
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1; a = 1 - ph
        c.move_to(30 + 160 * ph, 30 + (k - 1) * 40 * ph); c.curve_to(60 + 160 * ph, (k - 1) * 40 * ph, 90 + 160 * ph, 60 + (k - 1) * 40 * ph, 120 + 160 * ph, 30 + (k - 1) * 40 * ph)
        c.set_source_rgba(0.4, 0.75, 1, a); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
def addie_body(cc):
    cc.move_to(0, -200); cc.curve_to(40, -120, 125, -60, 125, 30)
    cc.arc(0, 30, 125, 0, math.pi)
    cc.curve_to(-125, -60, -40, -120, 0, -200); cc.close_path()

def addie_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Addie the Adrenaline: a small golden droplet girl with a pink bow and a lightning spark."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = ADDC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    # speed glow
    g = cairo.RadialGradient(0, 0, 40, 0, 0, 260); g.add_color_stop_rgba(0, 1, 0.9, 0.3, 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.3, 0)
    c.set_source(g); c.arc(0, 0, 260, 0, 2 * math.pi); c.fill()
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    elif arms == "shrug": la, ra = (-230, -40 + sw * 0.3), (230, -40 - sw * 0.3)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-115, 50), (-160, 70), la], 15, col, hand=True, hand_r=17)
    limb(c, [(115, 50), (160, 70), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 45, 145), (side * 48, 170), (side * 50, 195)], 15, col)
        ellipse(c, side * 56, 202, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, addie_body, col, hl_pos=(0.24, 0.3))
    c.save(); c.translate(-50, -95); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); bolt(c, 62 * s, -105 * s, 1.5 * s * (1 + 0.12 * math.sin(t * 12))); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 25 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()



# ===== NEW EPISODE CODE: Why do you get butterflies in your stomach? =====
STOM = "#F59AB0"; STOM_D = "#D9667F"; STOM_PALE = "#F4D3DA"
NERVEC = "#FFE14D"
SC0 = (540, 1060, 0.72)          # the Stomach in scene 1
BRAINP = (175, 610, 0.27)        # the little Brain, top-left
MUSP = (915, 640)                # flexing muscle, top-right
VES = [(760, 960), (860, 900), (960, 860), (930, 720)]   # vessel: stomach -> muscle
NERVE = [(205, 690), (160, 800), (300, 860), (330, 960)]  # nerve: brain -> stomach
ZOOM = [(1250, 380), (1000, 330), (720, 520), (560, 650)]  # Addie's flight in

def blob_pts(cx, cy, s, t, phase=None, amp=0.0, n=120, buzz=0.0):
    pts = []
    for i in range(n):
        th = -math.pi + 2 * math.pi * i / n
        r = 1 + 0.16 * math.cos(2 * (th + 0.35)) - 0.2 * max(0, math.cos(th + 1.25)) ** 6
        r *= 1 + 0.012 * math.sin(t * 2.2 + th * 3) + 0.03 * buzz * math.sin(t * 40 + th * 9)
        if phase is not None and amp > 0:
            dth = math.atan2(math.sin(th - phase), math.cos(th - phase))
            r *= 1 - 0.16 * amp * math.exp(-(dth / 0.33) ** 2)
        pts.append((cx + 330 * s * r * math.cos(th) * 1.08, cy + 330 * s * r * math.sin(th) * 0.92))
    return pts

def poly(cc, pts):
    cc.move_to(*pts[0])
    for p in pts[1:]: cc.line_to(*p)
    cc.close_path()

def stom_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", pale=0.0, buzz=0.0, tight=0.0):
    """The Stomach: pink kidney-shaped guy. Origin at body centre. pale = blood drained, buzz = jittery nerves."""
    dx, dy = shake(t, 7 * buzz); x += dx; y += dy
    col = mixc(STOM, STOM_PALE, pale)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (x - 330 * s, y - 120 * s + sw * s), (x + 340 * s, y - 230 * s - abs(sw) * s)
    elif arms == "belly": la, ra = (x - 120 * s, y + 120 * s), (x + 120 * s, y + 130 * s)
    elif arms == "up": la, ra = (x - 380 * s, y - 260 * s + sw * s), (x + 380 * s, y - 260 * s - sw * s)
    elif arms == "point": la, ra = (x - 360 * s, y + 80 * s + sw * s), (x + 420 * s, y - 200 * s)
    else: la, ra = (x - 360 * s, y + 80 * s + sw * s), (x + 360 * s, y + 60 * s - sw * s)
    lw = 22 * s / 0.7
    limb(c, [(x - 300 * s, y), (x - 360 * s, y + 20 * s), la], lw, col, hand=True, hand_r=lw)
    limb(c, [(x + 300 * s, y), (x + 360 * s, y + 20 * s), ra], lw, col, hand=True, hand_r=lw)
    for side in (-1, 1): limb(c, [(x + side * 90 * s, y + 250 * s), (x + side * 100 * s, y + 310 * s), (x + side * 95 * s, y + 360 * s)], lw, col)
    for side in (-1, 1): ellipse(c, x + side * 102 * s, y + 368 * s, 42 * s, 18 * s); fill_stroke(c, "#2C3E50", OWb * s / 0.7)
    pts = blob_pts(x, y, s, t, None if tight < 0.05 else (t * 2.5) % (2 * math.pi) - math.pi, tight, buzz=buzz)
    gloss(c, lambda cc: poly(cc, pts), col, hl_pos=(0.32, 0.18))
    c.save(); poly(c, pts); c.clip(); c.set_source_rgba(*hexc(mixc(STOM_D, "#D9A8B3", pale))); c.set_line_width(6 * s / 0.7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):  # rugae folds
        yy = y + (60 + k * 55) * s; c.move_to(x - 220 * s, yy); c.curve_to(x - 100 * s, yy - 30 * s, x + 60 * s, yy + 30 * s, x + 200 * s, yy - 10 * s); c.stroke()
    c.restore()
    hf_face(c, x - 10 * s, y - 70 * s, 1.15 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

BFC = ("#FF8FD0", "#7FD8FA", "#FFD23F", "#B49CFF", "#8EF0B0")
def butterfly(c, x, y, s, t, col="#FF8FD0", seed=0, a=1.0):
    if s <= 0.02 or a <= 0.02: return
    flap = 0.35 + 0.65 * abs(math.sin(t * 14 + seed * 1.7))
    c.save(); c.translate(x, y); c.rotate(0.25 * math.sin(t * 3 + seed)); c.scale(s, s)
    for side in (-1, 1):
        c.save(); c.scale(side * flap, 1)
        c.move_to(0, -4); c.curve_to(30, -60, 80, -55, 70, -10); c.curve_to(65, 10, 30, 8, 0, 0); c.close_path()
        c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(5); c.stroke()
        c.move_to(0, 4); c.curve_to(25, 10, 55, 25, 45, 50); c.curve_to(30, 62, 10, 40, 0, 8); c.close_path()
        c.set_source_rgba(*hexc(light(col, 0.25), a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.stroke()
        ellipse(c, 40, -25, 9, 9); c.set_source_rgba(1, 1, 1, 0.8 * a); c.fill()
        c.restore()
    ellipse(c, 0, 4, 7, 26); c.set_source_rgba(0.15, 0.1, 0.1, a); c.fill()
    c.move_to(-2, -20); c.curve_to(-8, -36, -16, -40, -20, -42); c.move_to(2, -20); c.curve_to(8, -36, 16, -40, 20, -42)
    c.set_source_rgba(0, 0, 0, a); c.set_line_width(3.5); c.stroke()
    c.restore()

def muscle_icon(c, x, y, s, t, pump=0.0):
    """A flexing arm muscle that grows as blood arrives."""
    c.save(); c.translate(x, y); c.scale(s, s)
    g = 1 + 0.25 * pump + 0.04 * pump * math.sin(t * 10)
    c.move_to(-120, 90); c.curve_to(-120, 20, -60, -10, -20, -10)
    c.curve_to(-30, -60, -10, -110, 30, -120); c.line_to(60, -95); c.curve_to(40, -80, 30, -55, 35, -30)
    c.curve_to(80, -40 * g, 120, 0, 110, 60 * g); c.curve_to(100, 100, 40, 110, -20, 110); c.line_to(-120, 110); c.close_path()
    gloss(c, lambda cc: cc.append_path(c.copy_path()), mixc("#F2B38F", "#FF7A6B", pump), lw=7, hl=True)
    c.restore()

def nerve_path(): return samp(NERVE, 40)
def ves_path(): return samp(VES, 40)

# ---------------- timing ----------------
def zoom_s(): return 0.25
def zoom_e(): return 2.0
def alarm_t(): return wtime("F2", "danger", 0.45)
def drain_t(): return wtime("M2", "drain", 0.35)
def slow_t(): return wtime("M2", "slow", 0.75)
def buzz_t(): return wtime("F3", "buzz", 0.5)
def tight_t(): return wtime("M3", "tight", 0.2)
def fly_t(): return wtime("M3", "butterfl", 0.85)
def pale(t): return 0.8 * ease((t - drain_t() + 0.2) / 1.6)
def buzz(t):
    if t < buzz_t() - 0.3: return 0.0
    return min(1, ease((t - buzz_t() + 0.3) / 0.4)) * (0.55 + 0.45 * (t < LN["M3"]["start"] + LN["M3"]["dur"]))
def tight(t): return 0.8 * ease((t - tight_t() + 0.1) / 0.5)

def addie_pos(t):
    u = ease((t - zoom_s()) / (zoom_e() - zoom_s()))
    if u < 1:
        x, y = bez(*ZOOM, u); return x, y, -0.35 * (1 - u)
    if t < alarm_t() - 0.3: return 560 + 6 * math.sin(t * 3), 650, 0.0
    # hop over beside the muscle when she shouts "send the blood to the muscles"
    v = ease((t - alarm_t() + 0.3) / 0.7)
    x = lerp(560, 735, v); y = lerp(650, 600, v) - 110 * math.sin(math.pi * v)
    return x, y, 0.0

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    pl, bz, tg = pale(t), buzz(t), tight(t)
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.04 * ease((t - M3["start"]) / 2)
    sx, sy = shake(t, 5 * pulse(t, alarm_t(), 0.06, 0.4) + 3 * bz)
    c.translate(W / 2 + sx, H * 0.5 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, "#7A2833", "#B44A58")
    # vessel stomach -> muscle, with blood cells streaming out while it drains
    tube(c, VES, 46, "#B3122E")
    flow = ease((t - drain_t() + 0.3) / 0.4) * (1 - 0.6 * ease((t - slow_t() - 0.8) / 1.0))
    if flow > 0.02:
        P = ves_path()
        for k in range(10):
            u = (t * 0.9 + k / 10) % 1; x, y = along(P, u); cell(c, x, y, 15 * flow + 3)
    # nerve brain -> stomach, with alarm sparks travelling down
    pts = nerve_path()
    for lw, col in ((26, "#000000"), (14, NERVEC)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if bz > 0.02:
        for k in range(3):
            u = (t * 1.6 + k / 3) % 1; x, y = along(pts, u); bolt(c, x, y, 0.9 + 0.3 * math.sin(t * 20 + k))
    # characters
    muscle_icon(c, MUSP[0], MUSP[1], 0.95, t, ease((t - drain_t()) / 1.4))
    if t < M1["start"]: em, ar = "happy", "idle"
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = "shock", "up"
    elif t < F3["start"]: em, ar = "worried", "belly"
    elif t < M3["start"]: em, ar = "shock", "up"
    else: em, ar = ("worried", "belly") if t < fly_t() - 0.2 else ("happy", "point")
    stom_char(c, SC0[0], SC0[1] + 5 * math.sin(t * 2.4), SC0[2], t, em, (0.3, -0.6), ar, pale=pl, buzz=bz, tight=tg)
    brain_char(c, BRAINP[0], BRAINP[1], BRAINP[2], t, "panic" if t > alarm_t() - 0.3 else "worried", (0.6, 0.6), "up" if t > alarm_t() - 0.3 else "idle", shiver=0.6 * bz)
    ax, ay, ar_ = addie_pos(t)
    bob = abs(math.sin(t * 8)) * 6 * R.talking("acid", t)
    am = "happy" if t < F2["start"] else "shock" if t < F2["start"] + F2["dur"] else "happy"
    addie_char(c, ax, ay - bob, 0.44, t, am, (-0.5, 0.4), "up" if t < zoom_e() + 0.4 or (alarm_t() - 0.3 < t < alarm_t() + 0.8) else ("point" if t < F3["start"] + F3["dur"] else "idle"), ar_)
    # speed lines while she zooms in
    if zoom_s() < t < zoom_e():
        for k in range(5):
            u = ease((t - zoom_s()) / (zoom_e() - zoom_s())) - 0.04 * (k + 1)
            if u > 0:
                x, y = bez(*ZOOM, u); c.move_to(x + 30 + 18 * k, y - 50 + 22 * k); c.line_to(x + 120 + 30 * k, y - 80 + 22 * k)
                c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # butterflies swarm out of the belly
    ft = fly_t() - 0.4
    if t > ft:
        for k in range(7):
            u = min(1, (t - ft - k * 0.08) / 1.2)
            if u <= 0: continue
            ang = k * 2 * math.pi / 7 + t * 0.9
            rr = 120 + 220 * ease(u)
            bx = SC0[0] + rr * math.cos(ang) * 1.2; by = SC0[1] - 40 + rr * math.sin(ang) * 0.75
            butterfly(c, bx, by, 0.75 * back(min(1, u * 1.5)), t, BFC[k % 5], k)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k_, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 215 + k_ * 140
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k_ else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        else:
            if t < M1["start"] - 0.1: tag(im, "NERVOUS? ADRENALINE RUSHES IN!", 540, 290, 42, (255, 194, 61))
            elif t < F2["start"] - 0.1: tag(im, "MEET YOUR STOMACH", 540, 290, 46, (255, 255, 255))
            elif t < M2["start"] - 0.1: tag(im, "STRESS = FIGHT-OR-FLIGHT MODE", 540, 290, 42, (255, 150, 160))
            elif t < F3["start"] - 0.1: tag(im, "BLOOD LEAVES THE GUT = DIGESTION SLOWS", 540, 290, 36, (255, 225, 77))
            elif t < M3["start"] - 0.1: tag(im, "GUT NERVES GET THE BRAIN'S ALARM", 540, 290, 40, (255, 225, 77))
            else: tag(im, "TIGHT + BUZZY TUMMY = BUTTERFLIES", 540, 290, 40, (255, 143, 208))
        if t > 2.6:
            tag(im, "BRAIN", BRAINP[0], 470, 30, (247, 163, 189))
            tag(im, "MUSCLES", MUSP[0], 480, 30, (242, 179, 143))
            tag(im, "GUT NERVE", 140, 890, 26, (255, 225, 77))
            if t > drain_t() - 0.3: tag(im, "BLOOD", 1000, 790, 26, (255, 150, 160))
        at = alarm_t()
        if at < t < at + 1.2: hic_text(im, 540, 470, int(110 * back(min(1, (t - at) / 0.25))), 1.0, "DANGER!", (255, 90, 90))
        dt = drain_t()
        if dt < t < dt + 1.2: hic_text(im, 540, 470, int(110 * back(min(1, (t - dt) / 0.25))), 1.0, "WHOOSH!", (255, 150, 160))
        bt = buzz_t()
        if bt < t < bt + 1.2: hic_text(im, 540, 470, int(110 * back(min(1, (t - bt) / 0.25))), 1.0, "BZZZT!", (255, 225, 77))
        tt = tight_t()
        if tt < t < tt + 1.1: hic_text(im, 540, 470, int(100 * back(min(1, (t - tt) / 0.25))), 1.0, "SQUEEZE!", (127, 216, 250))
        ft_ = fly_t()
        if ft_ < t < ft_ + 1.5: hic_text(im, 540, 470, int(110 * back(min(1, (t - ft_) / 0.25))), 1.0, "FLUTTER!", (255, 143, 208))
    ops.append(labs)

# ---------------- scene 2: a nervous kid before a test ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.62); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.62)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFE9B8")[:3]); g.add_color_stop_rgb(1, *hexc("#F7C98B")[:3]); c.set_source(g); c.paint()
    # chalkboard
    rrect(c, 90, 700, 900, 300, 24); fill_stroke(c, "#2E5E4E", OWb)
    hx, hy, s = 540, 1080, 1.0
    sh = 4 * math.sin(t * 30)
    # body
    c.move_to(300, 1500); c.curve_to(320, 1230, 760, 1230, 780, 1500); c.close_path(); fill_stroke(c, "#5DADE2", OWb)
    c.save(); c.translate(hx + sh, hy); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 138), "#E8C3A0", lw=7, hl=False)
    c.move_to(-128, -20); c.curve_to(-132, -175, 132, -175, 128, -20); c.curve_to(70, -95, -60, -100, -128, -20); c.close_path(); fill_stroke(c, "#3B2A1E", 7)
    for side in (-1, 1):
        ellipse(c, side * 45, 0, 22, 26); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 45, 4, 10, 12); c.set_source_rgb(0.15, 0.1, 0.05); c.fill()
        c.move_to(side * 45 - 20 * side, -50); c.line_to(side * 45 + 18 * side, -38); stroke(c, 6)
    c.move_to(-28, 75); c.curve_to(-14, 62, 0, 82, 14, 66); c.curve_to(20, 62, 26, 70, 30, 74); stroke(c, 6)
    ph = (t * 1.3) % 1; c.save(); c.translate(105, -40 + ph * 46)
    c.move_to(0, -18); c.curve_to(14, 2, 12, 14, 0, 14); c.curve_to(-12, 14, -14, 2, 0, -18); c.close_path()
    c.set_source_rgba(*hexc("#8FD3FF")); c.fill_preserve(); stroke(c, 4); c.restore()
    c.restore()
    # hands on tummy
    for side in (-1, 1):
        ellipse(c, 540 + side * 70, 1400, 46, 38); fill_stroke(c, "#E8C3A0", 7)
    # desk + test paper
    c.rectangle(80, 1520, 920, 400); c.set_source_rgba(*hexc("#B07A4F")); c.fill_preserve(); stroke(c, OWb)
    c.save(); c.translate(720, 1600); c.rotate(0.08); rrect(c, -110, -60, 220, 150, 10); fill_stroke(c, "#FFFFFF", 6)
    for k in range(4): c.move_to(-80, -30 + k * 30); c.line_to(80, -30 + k * 30); c.set_source_rgba(0.5, 0.6, 0.8, 1); c.set_line_width(5); c.stroke()
    c.restore()
    # butterflies flutter around the tummy
    for k in range(5):
        ang = t * 1.6 + k * 2 * math.pi / 5
        butterfly(c, 540 + 300 * math.cos(ang), 1340 + 110 * math.sin(ang), 0.6, t, BFC[k], k)
    def labs(im):
        tag(im, "BIG MOMENT = BUTTERFLIES", 540, 300, 44, (255, 194, 61))
        d = ImageDraw.Draw(im); f = _AF.setdefault(("cb", 90), ImageFont.truetype(ANT, 90)); tx = "TEST TODAY!"; tw = d.textlength(tx, font=f)
        d.text((540 - tw / 2, 800), tx, font=f, fill=(255, 255, 255))
        tag(im, "STRONG OR CONSTANT? TALK TO A DOCTOR", 540, 370, 28, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7A2833" if who == "acid" else "#FDE3DA")); c.paint()
        if who == "acid": addie_char(c, ax, 590, rr / 230, t, "happy")
        else: stom_char(c, ax + 8, 590, rr / 430, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def lungs_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); b = 1 + 0.1 * math.sin(t * 2.2); c.scale(s * b, s * b)
    for side in (-1, 1):
        c.move_to(side * 20, -70); c.curve_to(side * 120, -90, side * 130, 60, side * 110, 100); c.curve_to(side * 80, 120, side * 30, 100, side * 25, 60); c.close_path()
        gloss(c, lambda cc: cc.append_path(c.copy_path()), "#FF9FB4", lw=7)
    c.move_to(0, -120); c.line_to(0, -40); stroke(c, 16)
    c.restore()
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        c.move_to(x - 150 * s - 120 * ph, y - 60 * s + k * 50 * s); c.curve_to(x - 180 * s - 120 * ph, y - 90 * s + k * 50 * s, x - 210 * s - 120 * ph, y - 30 * s + k * 50 * s, x - 240 * s - 120 * ph, y - 60 * s + k * 50 * s)
        c.set_source_rgba(0.4, 0.75, 1, 1 - ph); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def shoe_icon(c, x, y, s, t):
    c.save(); c.translate(x, y - 20 * abs(math.sin(t * 5)) * s); c.rotate(-0.12 * math.sin(t * 5)); c.scale(s, s)
    c.move_to(-130, 40); c.curve_to(-130, -40, -80, -70, -40, -70); c.line_to(0, -10); c.curve_to(60, -10, 140, 0, 140, 40); c.close_path()
    fill_stroke(c, "#FF6B6B", 8)
    rrect(c, -140, 36, 285, 34, 16); fill_stroke(c, "#FFFFFF", 7)
    for k in range(3): c.move_to(-60 + k * 22, -45 + k * 10); c.line_to(-30 + k * 22, -30 + k * 10); stroke(c, 6)
    c.restore()

def talk_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -150, -110, 190, 120, 40); fill_stroke(c, "#FFFFFF", 8)
    c.move_to(-110, 8); c.line_to(-130, 50); c.line_to(-70, 10); fill_stroke(c, "#FFFFFF", 8)
    rrect(c, -20, -10, 170, 110, 40); fill_stroke(c, "#7FD8FA", 8)
    c.move_to(110, 98); c.line_to(130, 140); c.line_to(70, 100); fill_stroke(c, "#7FD8FA", 8)
    for k in range(3):
        ellipse(c, -100 + k * 45, -50, 10 + 3 * math.sin(t * 8 + k), 10 + 3 * math.sin(t * 8 + k)); c.set_source_rgb(0.1, 0.1, 0.1); c.fill()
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
    by = 1230 - bob
    ks = [wtime("M4", "breath", 0.15), wtime("M4", "walk", 0.5), wtime("M4", "talk", 0.8)]
    stom_char(c, 370, by, 0.5, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point")
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 800, 1150
        if q == 0: lungs_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: shoe_icon(c, px, py + 40, 1.0 * sc_, t)
        else: talk_icon(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    if end > 0:
        addie_char(c, 860, 1330 - hop, 0.55, t, "happy", look=(-1, -0.3), arms="up")
        for k in range(4):
            ang = t * 1.4 + k * math.pi / 2
            butterfly(c, 620 + 380 * math.cos(ang), 1050 + 70 * math.sin(ang), 0.5 * end, t, BFC[k], k)
    else:
        addie_char(c, 900, 1400 - hop, 0.42, t, "happy", look=(-1, -0.3), arms="idle")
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
                d.text((146, y + 24), it.upper(), font=f, fill=(20, 20, 20))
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
    add(ext("slide"), zoom_s(), zoom_e() - zoom_s(), 0.32)       # Addie zooms in
    add(ext("hop"), alarm_t() - 0.3, 0.8, 0.35)                  # Addie hops over to the muscle
    add(ext("slosh"), drain_t() - 0.2, 1.6, 0.3)                 # blood drains out to the muscles
    add(ext("squeeze"), tight_t() - 0.1, 1.2, 0.3)               # stomach muscles tighten
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                 # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFC2D6")[:3]); g.add_color_stop_rgb(1, *hexc("#5A1830")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 3.3
    stom_char(c, 350, 380, 0.55, t, "worried", look=(0.5, -0.3), arms="belly", buzz=0.3)
    for k, (bx, by) in enumerate(((120, 140), (560, 120), (110, 560), (600, 470), (380, 90))):
        butterfly(c, bx, by, 0.9, t + k, BFC[k], k)
    addie_char(c, 690, 560, 0.42, t, "shock", look=(-1, -0.1), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
        while tw > 560: sz -= 8; f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
        x = 1240 - tw; y = 30 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    img.save(out, quality=92)
# ---------------- captions + frame ----------------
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


