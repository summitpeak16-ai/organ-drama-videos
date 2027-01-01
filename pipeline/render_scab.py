"""Organ Drama: "Why do cuts turn into scabs?" (self-drawn)."""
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
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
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
    hf_face(c, x, y + 20 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried") or hot > 0.5)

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





# ===== NEW EPISODE CODE: Why do cuts turn into scabs? =====
SKINC = "#F5C29A"
PLATC = "#B58CF0"
SCABC = "#6B3A1E"
FIBC = "#FFF0A8"
SURF, EPI_B, VESY, FAT = 610, 760, 905, 1045
GAP = [(430, SURF - 4), (650, SURF - 4), (568, VESY - 48), (512, VESY - 48)]
SK0 = (540, 1235, 0.72)         # the Skin in scene 1
PAT_STAND = (850, SURF - 86)    # where Patty stands on the skin surface

def gap_path(cc):
    cc.move_to(*GAP[0]); cc.curve_to(470, SURF + 120, 500, VESY - 150, GAP[3][0], GAP[3][1]); cc.line_to(*GAP[2])
    cc.curve_to(580, VESY - 150, 610, SURF + 120, GAP[1][0], GAP[1][1]); cc.close_path()

def gap_half(y):
    """Half-width of the cut at height y (approx)."""
    u = max(0, min(1, (y - SURF) / (VESY - 48 - SURF)))
    return lerp(110, 28, u ** 0.8)

def skin_body(cc):
    rrect(cc, -205, -185, 410, 370, 130)

def skin_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, shiver=0.0, scab=False):
    """The Skin: a soft glossy peach skin-patch guy with freckles and a little hair curl."""
    dx, dy = shake(t, 10 * shiver); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-400, 60 + sw), (400, -150 - abs(sw))
    elif arms == "up": la, ra = (-380, -200 + sw), (380, -200 - sw)
    elif arms == "point": la, ra = (-390, 130 + sw), (420, -60)
    else: la, ra = (-390, 200 + sw), (390, 180 - sw)
    limb(c, [(-190, 40), (-300, 100), la], 26, SKINC, hand=True, hand_r=26)
    limb(c, [(190, 40), (300, 100), ra], 26, SKINC, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 80, 160), (side * 90, 260), (side * 90, 330)], 26, SKINC)
        for side in (-1, 1): ellipse(c, side * 98, 338, 40, 18); fill_stroke(c, "#4A90E2", OWb)
    gloss(c, skin_body, SKINC, hl_pos=(0.25, 0.16))
    # hair curl
    c.move_to(-10, -185); c.curve_to(-40, -250, 40, -270, 20, -215); c.curve_to(10, -195, -5, -215, 5, -225); stroke(c, 8)
    # pores / freckles
    for fx, fy in ((-120, 60), (-100, 85), (-140, 90), (120, 60), (100, 85), (140, 90)):
        ellipse(c, fx, fy, 6, 6); c.set_source_rgba(*hexc("#C98A5E")); c.fill()
    for fx, fy in ((-150, -100), (150, -110), (-60, 140), (80, 150)):
        ellipse(c, fx, fy, 4, 4); c.set_source_rgba(*hexc("#E0A77C")); c.fill()
    if scab:
        c.save(); c.translate(135, -95); c.rotate(0.5)
        c.move_to(-50, 0)
        for k in range(1, 13):
            a = math.pi - k * math.pi * 2 / 12; rr = 50 if k % 2 == 0 else 40
            c.line_to(rr * math.cos(a), 24 / 50 * rr * math.sin(a))
        c.close_path(); fill_stroke(c, SCABC, 5); c.restore()
    c.restore()
    hf_face(c, x, y + 10 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def patty_body(cc):
    ellipse(cc, 0, 0, 140, 118)

def patty_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Patty the Platelet: a small lavender platelet-disc girl with a pink bow and tiny sticky bumps."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = PLATC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-125, 30), (-165, 55), la], 15, col, hand=True, hand_r=17)
    limb(c, [(125, 30), (165, 55), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 50, 105), (side * 52, 150), (side * 54, 190)], 15, col)
        ellipse(c, side * 60, 198, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    # sticky bumps around the rim
    for k in range(10):
        a = k * 2 * math.pi / 10 + 0.3
        ellipse(c, 148 * math.cos(a), 126 * math.sin(a), 16, 16); fill_stroke(c, col, 5)
    gloss(c, patty_body, col, hl_pos=(0.24, 0.2))
    ellipse(c, 0, 8, 100, 80); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    c.save(); c.translate(-70, -105); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 0, 0.66 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def mini_plt(c, x, y, r, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(7):
        a = k * 2 * math.pi / 7; ellipse(c, r * 1.02 * math.cos(a), r * 0.8 * math.sin(a), r * 0.2, r * 0.2); fill_stroke(c, PLATC, 3)
    ellipse(c, 0, 0, r, r * 0.78); fill_stroke(c, PLATC, 4)
    for side in (-1, 1): ellipse(c, side * r * 0.3, -r * 0.08, r * 0.09, r * 0.12); c.set_source_rgb(0, 0, 0); c.fill()
    c.move_to(-r * 0.2, r * 0.2); c.curve_to(-r * 0.1, r * 0.34, r * 0.1, r * 0.34, r * 0.2, r * 0.2); stroke(c, 3)
    c.restore()

# plug slots: platelets stack from the bottom of the cut upward
PLUG = []
for row in range(3):
    yy = VESY - 75 - row * 48; hw = gap_half(yy) - 22; n = max(1, int(hw * 2 / 52) + 1)
    for k in range(n):
        PLUG.append((540 + (0 if n == 1 else lerp(-hw, hw, k / (n - 1))), yy))
TRAP = [(505, 700), (575, 690), (540, 760), (500, 640), (585, 630), (540, 820), (470, 650), (610, 650)]

# ---------------- timing ----------------
def splash_s(): return 0.25
def splash_e(): return 1.8
def leak_t(): return wtime("M1", "leak", 0.75)
def hop_t(): return LN["F2"]["start"] + 0.1
def stick_t(): return wtime("F2", "stick", 0.6) - 0.25
def plug_t(): return wtime("F2", "plug", 0.8)
def fib_t(): return wtime("M2", "thread", 0.45) - 0.35
def cat_t(): return wtime("F3", "catch", 0.2)
def clot_t(): return wtime("F3", "clot", 0.85)
def dry_t(): return wtime("M3", "dries", 0.3)
def scab_t(): return wtime("M3", "scab", 0.7)
def leak(t): return 1.0 - ease((t - plug_t() + 0.3) / 1.2)
def plug_u(k, t): return ease((t - stick_t() - 0.11 * k) / 0.75)
def fib_u(k, t): return ease((t - fib_t() - 0.18 * k) / 0.7)
def trap_u(k, t): return ease((t - cat_t() - 0.12 * k) / 0.8)
def scab_u(t): return ease((t - dry_t()) / 1.6)

def patty_pos(t):
    u = ease((t - splash_s()) / (splash_e() - splash_s()))
    if t < splash_e(): return lerp(-160, 300, u), VESY - 5, 0.4 * (1 - u), 0.36
    if t < hop_t(): return 300 + 6 * math.sin(t * 3), VESY - 5, 0.0, 0.36
    v = ease((t - hop_t()) / 0.8)     # hops up out of the vessel onto the skin surface
    return lerp(300, PAT_STAND[0], v), lerp(VESY - 5, PAT_STAND[1], v) - 260 * math.sin(math.pi * v), 0.0, lerp(0.36, 0.42, v)

def skin_layers(c, t):
    # outside air
    g = cairo.LinearGradient(0, 0, 0, SURF); g.add_color_stop_rgb(0, *hexc("#BEE7FF")[:3]); g.add_color_stop_rgb(1, *hexc("#E8F7FF")[:3])
    c.set_source(g); c.rectangle(0, 0, W, SURF); c.fill()
    # fat layer
    c.rectangle(0, FAT - 20, W, H); c.set_source_rgba(*hexc("#F7E3A6")); c.fill()
    for k in range(14):
        bx = (k * 173) % (W + 100) - 50; by = FAT + 60 + (k * 97) % 900
        ellipse(c, bx, by, 95, 70); c.set_source_rgba(*hexc("#FBEFC6")); c.fill_preserve(); c.set_source_rgba(0.75, 0.6, 0.3, 0.5); c.set_line_width(5); c.stroke()
    # dermis
    c.move_to(0, EPI_B - 30); c.line_to(W, EPI_B - 30); c.line_to(W, FAT)
    for k in range(13, -1, -1): c.line_to(k * 80, FAT + 18 * math.sin(k * 1.3))
    c.close_path(); c.set_source_rgba(*hexc("#EE9A9E")); c.fill_preserve(); stroke(c, OWb)
    for k in range(7):
        y0 = EPI_B + 30 + k * 38; c.move_to(0, y0)
        for j in range(12): c.curve_to(j * 90 + 30, y0 - 14, j * 90 + 60, y0 + 14, j * 90 + 90, y0)
        c.set_source_rgba(0.8, 0.35, 0.4, 0.35); c.set_line_width(4); c.stroke()
    # epidermis with brick cells and wavy bottom edge
    c.move_to(0, SURF); c.line_to(W, SURF); c.line_to(W, EPI_B)
    for k in range(27, -1, -1): c.line_to(k * 40, EPI_B + (22 if k % 2 else -8))
    c.close_path(); c.set_source_rgba(*hexc(SKINC)); c.fill_preserve(); stroke(c, OWb)
    c.save(); c.move_to(0, SURF); c.line_to(W, SURF); c.line_to(W, EPI_B - 10); c.line_to(0, EPI_B - 10); c.close_path(); c.clip()
    for r_ in range(4):
        yy = SURF + 10 + r_ * 36; off = 45 if r_ % 2 else 0
        c.move_to(0, yy + 36); c.line_to(W, yy + 36)
        for j in range(14): c.move_to(off + j * 90, yy); c.line_to(off + j * 90, yy + 36)
        c.set_source_rgba(0.75, 0.45, 0.3, 0.45); c.set_line_width(3.5); c.stroke()
    c.restore()
    c.move_to(0, SURF + 10); c.line_to(W, SURF + 10); c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(10); c.stroke()

def vessel2(c, t, flow=1.0):
    y0 = VESY
    c.move_to(-40, y0 - 60); c.curve_to(300, y0 - 75, 700, y0 - 45, W + 40, y0 - 62); c.line_to(W + 40, y0 + 62)
    c.curve_to(700, y0 + 80, 300, y0 + 45, -40, y0 + 60); c.close_path()
    c.set_source_rgba(*hexc("#C0283F")); c.fill_preserve(); stroke(c, OWb)
    c.move_to(-40, y0 - 35); c.curve_to(300, y0 - 52, 700, y0 - 22, W + 40, y0 - 40)
    c.set_source_rgba(1, 0.7, 0.75, 0.35); c.set_line_width(12); c.stroke()
    for k in range(8):
        u = (t * 0.13 * flow + k / 8) % 1; x = -40 + u * (W + 80); yy = y0 + 22 * math.sin(k * 2.3) + 6 * math.sin(u * 6)
        cell(c, x, yy, 20)

def wound(c, t):
    lk = leak(t); su = scab_u(t)
    c.save(); gap_path(c); c.clip()
    c.set_source_rgba(*hexc("#7E1626")); c.paint()
    # pooled blood rising in the cut while it leaks
    lvl = lerp(VESY, SURF + 40, ease(t / 1.4))
    c.rectangle(0, lvl + 8 * math.sin(t * 5), W, H); c.set_source_rgba(*hexc("#D7263D")); c.fill()
    c.restore()
    gap_path(c); stroke(c, OWb)
    # platelets stick together into a plug
    for k, (px, py) in enumerate(PLUG):
        u = plug_u(k, t)
        if u <= 0: continue
        sx_ = 150 + (k * 97) % 800; x = lerp(sx_, px, u); y = lerp(VESY, py, u) - 70 * math.sin(math.pi * u)
        mini_plt(c, x, y, 26, 0.3 * math.sin(t * 3 + k) * (1 - u))
    c.save(); gap_path(c); c.clip()
    # fibrin net
    for k in range(9):
        u = fib_u(k, t)
        if u <= 0: continue
        ya = SURF + 30 + (k % 5) * 52; yb = ya + (90 if k % 2 == 0 else -60)
        xa, xb = (420, 660) if k % 2 == 0 else (660, 420)
        c.move_to(xa, ya); c.line_to(lerp(xa, xb, u), lerp(ya, yb, u))
        c.set_source_rgba(0, 0, 0, 0.9); c.set_line_width(11); c.stroke()
        c.move_to(xa, ya); c.line_to(lerp(xa, xb, u), lerp(ya, yb, u))
        c.set_source_rgba(*hexc(FIBC)); c.set_line_width(6); c.stroke()
    # trapped red blood cells
    for k, (tx, ty) in enumerate(TRAP):
        u = trap_u(k, t)
        if u <= 0: continue
        sx_ = 540 + (k - 4) * 30; x = lerp(sx_, tx, u); y = lerp(VESY + 10, ty, u) - 40 * math.sin(math.pi * u)
        cell(c, x, y, 22)
    # clot darkens, then dries into a brown scab from the top down
    cu = ease((t - clot_t() + 0.2) / 0.6)
    if cu > 0: c.set_source_rgba(0.45, 0.06, 0.1, 0.45 * cu * (1 - su)); c.paint()
    if su > 0:
        c.rectangle(0, SURF - 10, W, 40 + 190 * su); c.set_source_rgba(*hexc(mixc("#9E1B2B", SCABC, su))); c.fill()
        for k in range(12):
            bx = 440 + k * 19; by = SURF + 20 + (k * 37 % 5) * 22 * su
            ellipse(c, bx, by, 14, 10); c.set_source_rgba(*hexc(mixc("#B32A3A", "#4E2914", su), 0.9)); c.fill()
    c.restore()
    gap_path(c); stroke(c, OWb)
    # crusty scab cap bulging over the surface
    if su > 0:
        c.save(); c.translate(540, SURF - 2)
        c.move_to(-125, 8)
        for k in range(15):
            xk = -125 + k * 250 / 14; c.line_to(xk, -28 * su - (10 * su if k % 2 else 0) + 4 * math.sin(k * 1.7))
        c.line_to(125, 8); c.close_path(); fill_stroke(c, mixc("#9E1B2B", SCABC, su), 7)
        for k in range(5):
            c.move_to(-90 + k * 45, -16 * su); c.line_to(-75 + k * 45, -4 * su); c.set_source_rgba(0.2, 0.1, 0.05, 0.7 * su); c.set_line_width(4); c.stroke()
        c.restore()
    # blood drops leaking out and spilling over the surface
    if lk > 0.02:
        for k in range(6):
            ph = (t * 1.1 + k / 6) % 1; side = -1 if k % 2 else 1
            x = 540 + side * (40 + 230 * ph); y = SURF - 30 - 120 * math.sin(math.pi * min(1, ph * 1.4)) * (1 - ph) + 40 * ph
            wdrop(c, x, y, 18 * lk * (1 - 0.4 * ph), lk, "#D7263D")
        for side in (-1, 1):
            ellipse(c, 540 + side * 190, SURF - 4, 80 * lk, 12 * lk); c.set_source_rgba(*hexc("#D7263D", lk)); c.fill()

def paper(c, t):
    """The paper that made the cut slides away at the start (movement from frame 1)."""
    u = ease(t / 1.2)
    if u >= 1: return
    x = lerp(300, 1500, u)
    c.save(); c.translate(x, SURF - 10); c.rotate(-0.08)
    c.rectangle(-520, -260, 560, 260); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, OWb)
    for k in range(5): c.move_to(-480, -220 + k * 45); c.line_to(0, -220 + k * 45)
    c.set_source_rgba(0.4, 0.6, 0.9, 0.6); c.set_line_width(4); c.stroke(); c.restore()
    for k in range(4):
        c.move_to(x - 560 - 40 * k, SURF - 150 + 40 * k); c.line_to(x - 700 - 60 * k, SURF - 150 + 40 * k)
        c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - M3["start"]) / 2)
    c.translate(W / 2, H * 0.42); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    skin_layers(c, t)
    vessel2(c, t)
    wound(c, t)
    paper(c, t)
    if t < M1["start"]: em, ar = "shock", "up"
    elif t < F2["start"]: em, ar = "worried", "wave"
    elif t < M2["start"]: em, ar = "worried", "idle"
    elif t < F3["start"]: em, ar = "happy", "point"
    elif t < M3["start"]: em, ar = "shock", "idle"
    else: em, ar = "happy", "up"
    skin_char(c, SK0[0], SK0[1] + 5 * math.sin(t * 2.4), SK0[2], t, em, (0, -0.8), ar, shiver=0.5 * (1 - ease(t / 1.5)))
    px, py, pr, ps = patty_pos(t)
    bob = abs(math.sin(t * 8)) * 6 * R.talking("acid", t)
    pm = "shock" if t < 2.0 else "happy" if t < F2["start"] else "sass" if t < M2["start"] else "shock" if t < F3["start"] + F3["dur"] * 0.6 else "happy"
    parm = "up" if t < splash_e() + 0.4 or (hop_t() < t < hop_t() + 0.8) else ("point" if t > F2["start"] else "idle")
    patty_char(c, px, py - bob, ps, t, pm, (-0.7, 0.5) if t > hop_t() else (0.4, 0.2), parm, pr)
    if splash_s() < t < splash_e():   # speed lines behind Patty
        for k in range(4):
            u = ease((t - splash_s()) / (splash_e() - splash_s())) - 0.05 * (k + 1)
            if u > 0:
                x = lerp(-160, 300, u); c.move_to(x - 60 - 20 * k, VESY - 30 + 20 * k); c.line_to(x - 170 - 30 * k, VESY - 30 + 20 * k)
                c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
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
            if t < M1["start"] - 0.1: tag(im, "PAPER CUT = A GAP IN YOUR SKIN", 540, 290, 42, (245, 194, 154))
            elif t < F2["start"] - 0.1: tag(im, "BLOOD LEAKS OUT", 540, 290, 48, (255, 150, 160))
            elif t < M2["start"] - 0.1: tag(im, "PLATELETS STICK & PLUG THE HOLE", 540, 290, 42, (181, 140, 240))
            elif t < F3["start"] - 0.1: tag(im, "FIBRIN THREADS = STICKY NET", 540, 290, 44, (255, 240, 168))
            elif t < M3["start"] - 0.1: tag(im, "NET + RED BLOOD CELLS = CLOT", 540, 290, 42, (255, 150, 160))
            else: tag(im, "DRIED CLOT = SCAB (SHIELD)", 540, 290, 44, (255, 225, 77))
        if t > 2.6:
            tag(im, "SKIN", 110, 685, 30, (255, 255, 255))
            tag(im, "BLOOD VESSEL", 860, VESY + 95, 28, (255, 150, 160))
            if t < dry_t(): tag(im, "CUT", 300, SURF - 60, 30, (255, 255, 255))
            else: tag(im, "SCAB", 300, SURF - 60, 30, (255, 225, 77))
        for t0, word, col, sz in ((stick_t() + 0.3, "STICK!", (181, 140, 240), 110), (fib_t() + 0.2, "NET!", (255, 240, 168), 120),
                                  (clot_t(), "CLOT!", (255, 90, 90), 120), (scab_t(), "SCAB!", (255, 225, 77), 120)):
            if t0 < t < t0 + 1.1: hic_text(im, 540, 470, int(sz * back(min(1, (t - t0) / 0.25))), 1.0, word, col)
    ops.append(labs)

# ---------------- scene 2: a knee scab and a picking finger ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st); pk = wtime("F4", "pick", 0.8)
    c.translate(W / 2, H * 0.62); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.62)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFF1D6")[:3]); g.add_color_stop_rgb(1, *hexc("#FFD9A8")[:3]); c.set_source(g); c.paint()
    rrect(c, 80, 720, 300, 250, 20); fill_stroke(c, "#D9F1FF", OWb)   # window
    c.move_to(230, 720); c.line_to(230, 970); c.move_to(80, 845); c.line_to(380, 845); stroke(c, 6)
    # person behind, looking down at the knee
    hx, hy = 620, 880
    c.move_to(380, 1300); c.curve_to(400, 1040, 840, 1040, 860, 1300); c.close_path(); fill_stroke(c, "#27AE60", OWb)
    c.save(); c.translate(hx, hy)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), "#E8C3A0", lw=7, hl=False)
    c.move_to(-123, -20); c.curve_to(-127, -170, 127, -170, 123, -20); c.curve_to(70, -90, -60, -95, -123, -20); c.close_path(); fill_stroke(c, "#5A3A22", 7)
    for side in (-1, 1):
        ellipse(c, side * 42, 10, 22, 26); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 42 - 6, 22, 11, 13); c.set_source_rgb(0.15, 0.1, 0.05); c.fill()
    if t < pk: c.move_to(-22, 72); c.curve_to(-8, 84, 8, 84, 22, 72); stroke(c, 5)
    else: ellipse(c, 0, 78, 16, 20); fill_stroke(c, "#6B1424", 5)
    c.restore()
    # bent knee in the foreground with a scab
    c.move_to(-50, 1920); c.curve_to(0, 1500, 250, 1250, 480, 1260); c.curve_to(760, 1270, 900, 1500, 1130, 1920); c.close_path()
    fill_stroke(c, "#F1C9A5", OWb)
    c.move_to(-50, 1920); c.curve_to(0, 1700, 120, 1620, 200, 1920); c.close_path(); fill_stroke(c, "#3B6FB6", OWb)   # shorts
    c.save(); c.translate(500, 1400)
    c.move_to(-95, 0)
    for k in range(1, 17):
        a = math.pi - k * math.pi * 2 / 16; rr = 95 if k % 2 == 0 else 78
        c.line_to(rr * math.cos(a), 0.55 * rr * math.sin(a))
    c.close_path(); fill_stroke(c, SCABC, 7)
    for k in range(4): c.move_to(-50 + k * 30, -12); c.line_to(-38 + k * 30, 8)
    c.set_source_rgba(0.2, 0.1, 0.05, 0.8); c.set_line_width(4); c.stroke(); c.restore()
    # a finger creeps toward the scab... and pulls back on "don't pick it"
    reach = ease((t - st) / max(0.1, pk - st - 0.2)) * (1 - ease((t - pk) / 0.4))
    fx = lerp(1000, 640, reach) + 4 * math.sin(t * 20) * reach
    limb(c, [(1150, 1180), (1050, 1250), (fx, 1330)], 34, "#27AE60", hand=True, hand_r=40, skin="#E8C3A0")
    c.move_to(fx - 10, 1330); c.line_to(fx - 70, 1350); c.set_source_rgba(0, 0, 0); c.set_line_width(36); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(fx - 10, 1330); c.line_to(fx - 70, 1350); c.set_source_rgba(*hexc("#E8C3A0")); c.set_line_width(22); c.stroke()
    if t > pk:   # red NO sign over the scab
        b_ = back(min(1, (t - pk) / 0.3))
        c.save(); c.translate(500, 1400); c.scale(b_, b_)
        c.arc(0, 0, 150, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0); c.set_line_width(36); c.stroke()
        c.arc(0, 0, 150, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(24); c.stroke()
        c.move_to(-106, -106); c.line_to(106, 106); c.set_source_rgba(0, 0, 0); c.set_line_width(36); c.stroke()
        c.move_to(-106, -106); c.line_to(106, 106); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(24); c.stroke()
        c.restore()
    def labs(im):
        tag(im, "A SCAB = YOUR NATURAL BANDAGE", 540, 300, 44, (255, 225, 77))
        tag(im, "RED, SWOLLEN, OR PUS? SEE A DOCTOR", 540, 370, 28, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7E1626" if who == "acid" else "#FDE3DA")); c.paint()
        if who == "acid": patty_char(c, ax, 575, rr / 210, t, "happy")
        else: skin_char(c, ax, 580, rr / 280, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def tap_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -150, -170, 240, 60, 26); fill_stroke(c, "#BFC9D1", 8)
    rrect(c, 40, -170, 60, 130, 20); fill_stroke(c, "#BFC9D1", 8)
    rrect(c, -40, -215, 80, 40, 14); fill_stroke(c, "#E74C3C", 7)
    for k in range(4):
        ph = (t * 1.6 + k / 4) % 1; wdrop(c, 70, -30 + 260 * ph, 20 * (1 - 0.3 * ph))
    c.restore()

def bandage_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(-0.35 + 0.05 * math.sin(t * 3)); c.scale(s, s)
    rrect(c, -230, -70, 460, 140, 70); fill_stroke(c, "#F2C29B", 8)
    rrect(c, -75, -55, 150, 110, 22); fill_stroke(c, "#FFF3E6", 6)
    for i in range(3):
        for j in range(2):
            for sx_ in (-150, 150): ellipse(c, sx_ + (i - 1) * 30, (j - 0.5) * 36, 5, 5); c.set_source_rgba(0.6, 0.4, 0.3, 0.8); c.fill()
    c.restore()

def nopick_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-80, 0)
    for k in range(1, 17):
        a = math.pi - k * math.pi * 2 / 16; rr = 80 if k % 2 == 0 else 64
        c.line_to(rr * math.cos(a), 0.6 * rr * math.sin(a))
    c.close_path(); fill_stroke(c, SCABC, 7)
    c.arc(0, 0, 160, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0); c.set_line_width(38); c.stroke()
    c.arc(0, 0, 160, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(26); c.stroke()
    c.move_to(-113, -113); c.line_to(113, 113); c.set_source_rgba(0, 0, 0); c.set_line_width(38); c.stroke()
    c.move_to(-113, -113); c.line_to(113, 113); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(26); c.stroke()
    c.restore()

def sc_tips(c, t, ops, st, en):
    M4, F5 = LN["M4"], LN["F5"]
    c.set_source_rgba(*hexc("#FFE3CC")); c.paint()
    for i in range(0, W, 46):
        for j in range(0, 1500, 46):
            ellipse(c, i + (j % 92) / 2, j, 4, 4); c.set_source_rgba(0.85, 0.55, 0.45, 0.35); c.fill()
    c.rectangle(0, 1500, W, 420); c.set_source_rgba(*hexc("#FFF4EA")); c.fill()
    end = ease((t - F5["start"] + 0.2) / 0.5)
    for (sx, sw_) in ((330, 200), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.5, 0.35, 0.3, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    by = 1250 - bob
    ks = [wtime("M4", "wash", 0.1), wtime("M4", "cover", 0.5), wtime("M4", "pick", 0.85)]
    skin_char(c, 330, by, 0.5, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 800, 1230
        if q == 0: tap_icon(c, px, py, 1.0 * sc_, t)
        elif q == 1: bandage_icon(c, px - 10, py, 0.75 * sc_, t)
        else: nopick_icon(c, px, py, 0.85 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    if end > 0:
        patty_char(c, 860, 1310 - hop, 0.55, t, "happy", look=(-1, -0.3), arms="up")
        for k in range(4):
            ang = t * 1.4 + k * math.pi / 2
            mini_plt(c, 600 + 400 * math.cos(ang), 1060 + 70 * math.sin(ang), 30 * end, t * 2 + k)
    else:
        patty_char(c, 900, 1400 - hop, 0.42, t, "happy", look=(-1, -0.3), arms="idle")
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
    add(ext("slide"), 0.0, 1.1, 0.25)                                  # the paper slides away
    add(ext("slide"), splash_s() + 0.1, splash_e() - splash_s() - 0.2, 0.3)   # Patty slides in through the vessel
    add(ext("slosh"), leak_t() - 0.3, 1.2, 0.3)                        # blood drops spilling out
    add(ext("hop"), hop_t(), 0.8, 0.35)                                # Patty hops onto the skin
    add(ext("squeeze"), stick_t() + 0.1, 1.2, 0.3)                     # platelets clump into a plug
    add(ext("slide"), fib_t(), 1.3, 0.18)                              # fibrin threads stretch across
    add(ext("slosh"), cat_t(), 1.0, 0.22)                              # red cells get caught in the net
    add(ext("squeeze"), dry_t(), 1.0, 0.2)                             # the clot hardens into a scab
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                       # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFE3CC")[:3]); g.add_color_stop_rgb(1, *hexc("#8E1B2A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 3.3
    skin_char(c, 330, 400, 0.62, t, "panic", look=(0.5, -0.3), arms="up", scab=True)
    for k, (bx, by) in enumerate(((110, 120), (560, 110), (90, 600), (380, 70))):
        wdrop(c, bx, by, 26, 1.0, "#D7263D")
    patty_char(c, 590, 600, 0.36, t, "shock", look=(-1, -0.1), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
        while tw > 540: sz -= 8; f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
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


