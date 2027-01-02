"""Organ Drama: "Why do you get cavities?" (self-drawn)."""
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





# ===== NEW EPISODE CODE: Why do you get cavities? =====
TOOTHC = "#F7F4EA"
SALC = "#6EC6FF"
BACC = "#8BD346"
ACIDC = "#D8F24A"
GUMC = "#E8737F"
TX, TY, TS = 540, 1060, 1.4      # tooth world transform
HOLE = (0, -205)                 # cavity spot in tooth-local coords

def tw(p): return TX + p[0] * TS, TY + p[1] * TS

def tooth_path(cc):
    cc.move_to(-250, 140)
    cc.curve_to(-285, 20, -290, -150, -230, -210)
    cc.curve_to(-190, -255, -100, -260, -60, -225)
    cc.curve_to(-35, -200, 35, -200, 60, -225)
    cc.curve_to(100, -260, 190, -255, 230, -210)
    cc.curve_to(290, -150, 285, 20, 250, 140)
    cc.curve_to(240, 300, 200, 430, 150, 470)
    cc.curve_to(110, 500, 80, 470, 75, 420)
    cc.curve_to(65, 320, 40, 260, 0, 260)
    cc.curve_to(-40, 260, -65, 320, -75, 420)
    cc.curve_to(-80, 470, -110, 500, -150, 470)
    cc.curve_to(-200, 430, -240, 300, -250, 140)
    cc.close_path()

def hole_shape(c, u, t, scale=1.0):
    """Cavity at the central groove: brown stain (u<0.5) that opens into a dark jagged hole."""
    if u <= 0: return
    x, y = HOLE
    r = 26 + 44 * u
    # stain
    ellipse(c, x, y + 8, r * 1.5, r * 0.75); c.set_source_rgba(0.55, 0.38, 0.18, min(1, u * 2) * 0.75); c.fill()
    if u > 0.35:
        v = (u - 0.35) / 0.65; rw = 20 + 46 * v; dp = 20 + 70 * v
        c.move_to(x - rw, y)
        for k in range(1, 9):
            xx = lerp(x - rw, x + rw, k / 8); c.line_to(xx, y - 6 + (8 if k % 2 else -4))
        c.curve_to(x + rw, y + dp * 0.6, x + rw * 0.4, y + dp, x, y + dp)
        c.curve_to(x - rw * 0.4, y + dp, x - rw, y + dp * 0.6, x - rw, y); c.close_path()
        c.set_source_rgba(*hexc("#3A2212")); c.fill_preserve(); stroke(c, 6)
        ellipse(c, x, y + dp * 0.45, rw * 0.45, dp * 0.25); c.set_source_rgba(0.1, 0.05, 0.02, 0.8); c.fill()

def tooth_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", hole=0.0, shiver=0.0, legs=False):
    """The Tooth: a glossy white molar guy with two roots."""
    dx, dy = shake(t, 10 * shiver); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "up": la, ra = (-350, -230 + sw), (350, -230 - sw)
    elif arms == "point": la, ra = (-345, 120 + sw), (360, -90)
    elif arms == "head": la, ra = (-190, -300 + sw * 0.3), (190, -300 - sw * 0.3)
    else: la, ra = (-345, 190 + sw), (345, 170 - sw)
    limb(c, [(-265, -20), (-340, 60), la], 26, TOOTHC, hand=True, hand_r=26)
    limb(c, [(265, -20), (340, 60), ra], 26, TOOTHC, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 110, 420), (side * 115, 500), (side * 115, 560)], 26, TOOTHC)
        for side in (-1, 1): ellipse(c, side * 122, 568, 44, 20); fill_stroke(c, "#4A90E2", OWb)
    gloss(c, tooth_path, TOOTHC, hl_pos=(0.22, 0.12))
    # enamel rim shine along the top
    c.move_to(-220, -180); c.curve_to(-180, -225, -110, -230, -75, -205)
    c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(-20, -180); c.curve_to(-8, -170, 8, -170, 20, -180); c.set_source_rgba(0.75, 0.72, 0.62, 0.8); c.set_line_width(5); c.stroke()
    hole_shape(c, hole, t)
    c.restore()
    hf_face(c, x, y - 10 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def sally_body(cc):
    cc.move_to(0, -200); cc.curve_to(40, -120, 125, -60, 125, 30)
    cc.arc(0, 30, 125, 0, math.pi)
    cc.curve_to(-125, -60, -40, -120, 0, -200); cc.close_path()

def sally_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Sally the Saliva: a small sky-blue droplet girl with a pink bow and bubbles."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = SALC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-115, 50), (-160, 70), la], 15, col, hand=True, hand_r=17)
    limb(c, [(115, 50), (160, 70), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 45, 145), (side * 48, 170), (side * 50, 195)], 15, col)
        ellipse(c, side * 56, 202, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, sally_body, col, hl_pos=(0.24, 0.3))
    for k in range(3):   # little bubbles inside
        ph = (t * 0.5 + k / 3) % 1
        ellipse(c, -60 + k * 55, 120 - 200 * ph, 10, 10); c.set_source_rgba(1, 1, 1, 0.5 * (1 - ph)); c.fill()
    c.save(); c.translate(-50, -95); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 25 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def bacterium(c, x, y, r, t, k=0, chomp=0.0, squish=0.0):
    c.save(); c.translate(x, y); c.scale(1 + 0.25 * squish, 1 - 0.3 * squish)
    c.save(); c.scale(1, 0.85); fluff(c, 0, 0, r, t + k, 9); c.restore()
    c.set_source_rgba(*hexc(BACC)); c.fill_preserve(); stroke(c, 5)
    for a in (-0.5, 0.5):   # little antennae
        c.move_to(a * r * 0.6, -r * 0.75); c.line_to(a * r * 1.0, -r * 1.25); stroke(c, 4)
        ellipse(c, a * r * 1.0, -r * 1.3, 6, 6); fill_stroke(c, "#E74C3C", 3)
    ellipse(c, 0, -r * 0.15, r * 0.36, r * 0.38); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 4)
    ellipse(c, r * 0.06, -r * 0.1, r * 0.16, r * 0.18); c.set_source_rgb(0.08, 0.05, 0.02); c.fill()
    c.move_to(-r * 0.36, -r * 0.5); c.line_to(r * 0.36, -r * 0.42); stroke(c, 4)   # grumpy brow
    mo = 0.15 + 0.5 * chomp
    c.move_to(-r * 0.4, r * 0.35); c.curve_to(-r * 0.2, r * (0.35 + mo), r * 0.2, r * (0.35 + mo), r * 0.4, r * 0.35); c.close_path()
    c.set_source_rgba(*hexc("#3B1020")); c.fill_preserve(); stroke(c, 4)
    for j in (-1, 1):
        c.move_to(j * r * 0.18, r * 0.36); c.line_to(j * r * 0.1, r * 0.5); c.line_to(j * r * 0.02, r * 0.37); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()

CANDYCOLS = ["#FF5FA2", "#FFC23D", "#7ED957", "#9B6BFF", "#FF7A45"]
def candy(c, x, y, s, rot=0.0, col="#FF5FA2"):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for side in (-1, 1):
        c.move_to(side * 40, 0); c.line_to(side * 85, -30); c.line_to(side * 75, 0); c.line_to(side * 85, 30); c.close_path(); fill_stroke(c, col, 5)
    ellipse(c, 0, 0, 48, 34); fill_stroke(c, col, 6)
    c.move_to(-30, -20); c.curve_to(-10, 10, 10, -10, 30, 20); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(8); c.stroke()
    c.restore()

def crumb(c, x, y, r, col):
    c.move_to(x - r, y)
    for k in range(1, 7):
        a = math.pi - k * math.pi * 2 / 6; c.line_to(x + r * math.cos(a) * (1 if k % 2 else 0.8), y + r * 0.8 * math.sin(a))
    c.close_path(); fill_stroke(c, col, 4)

# tooth-local positions on the chewing surface
BACS = [(-165, -272), (-70, -242), (85, -246), (180, -272)]
CRUMBS = [(-120, -262, 0), (15, -222, 1), (140, -266, 3)]

# ---------------- timing ----------------
def slide_s(): return 0.25
def slide_e(): return 1.8
def land_t(): return 1.05
def wake_t(): return wtime("M1", "bacteria", 0.6) - 0.15
def munch_t(): return wtime("F2", "munch", 0.3)
def spit_t(): return wtime("F2", "spit", 0.6)
def melt_t(): return wtime("M2", "melt", 0.3)
def wash_t(): return wtime("F3", "wash", 0.25) - 0.1
def wash_e(): return wash_t() + 1.3
def rain_t(): return wtime("F3", "sugar", 0.7)
def dig_t(): return wtime("M3", "dig", 0.35)
def cav_t(): return wtime("M3", "cavity", 0.85)
def wake_u(k, t): return ease((t - wake_t() - 0.13 * k) / 0.45)
def hole_u(t):
    u = 0.35 * ease((t - melt_t()) / 1.4)
    return u + 0.65 * ease((t - dig_t()) / 1.5)

def sally_pos(t):
    if t < slide_e():
        u = ease((t - slide_s()) / (slide_e() - slide_s())); return lerp(-160, 180, u), 530, 0.4 * (1 - u)
    if t < wash_t(): return 180 + 6 * math.sin(t * 3), 530 + 8 * math.sin(t * 2.2), 0.0
    v = ease((t - wash_t()) / (wash_e() - wash_t()))
    return lerp(180, 900, v), 530 + 60 * math.sin(math.pi * v), -0.25 * math.sin(math.pi * v)

def mouth_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#5E1A2A")[:3]); g.add_color_stop_rgb(0.55, *hexc("#A83A50")[:3]); g.add_color_stop_rgb(1, *hexc("#7A2438")[:3])
    c.set_source(g); c.paint()
    # palate ridges at the top
    for k in range(6):
        y0 = 80 + k * 70; c.move_to(-50, y0)
        c.curve_to(300, y0 + 60 + 8 * math.sin(t + k), 780, y0 + 60, 1130, y0)
        c.set_source_rgba(1, 0.7, 0.75, 0.08); c.set_line_width(30); c.stroke()
    # neighbour teeth
    for nx, fl in ((-250, 1), (1330, -1)):
        c.save(); c.translate(nx, TY + 60); c.scale(1.2 * fl, 1.2); gloss(c, tooth_path, "#EDE8DA", hl=False); c.restore()

def gums(c, t):
    top = TY + 150 * TS
    c.move_to(-20, H + 20); c.line_to(-20, top + 20)
    for k in range(0, 12):
        x0 = k * 100 - 20; c.curve_to(x0 + 30, top - 30 + 10 * math.sin(k * 1.7), x0 + 70, top - 30, x0 + 100, top + 20)
    c.line_to(W + 20, H + 20); c.close_path()
    g = cairo.LinearGradient(0, top - 40, 0, H); g.add_color_stop_rgb(0, *hexc("#F4939D")[:3]); g.add_color_stop_rgb(1, *hexc("#C9525F")[:3])
    c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    for k in range(8):
        ellipse(c, 80 + k * 135, top + 110 + 30 * (k % 2), 40, 14); c.set_source_rgba(1, 1, 1, 0.12); c.fill()

def acid_drops(c, t):
    """Acid spat from the bacteria onto the enamel; washed away by Sally's wave, then back with more sugar."""
    hx, hy = tw(HOLE)
    def one(bi, k, t0, gone):
        u = ease((t - t0) / 0.5)
        if u <= 0 or t > gone: return
        bx, by = tw(BACS[bi]); ex, ey = hx + (k - 1) * 34 + (bi - 1.5) * 24, hy - 8
        x = lerp(bx, ex, u); y = lerp(by - 30, ey, u) - 90 * math.sin(math.pi * u)
        if u < 1: wdrop(c, x, y, 17, 1.0, ACIDC)
        else:
            ellipse(c, ex, ey, 26, 10); c.set_source_rgba(*hexc(ACIDC, 0.95)); c.fill_preserve(); stroke(c, 3)
            for j in range(2):   # fizz
                ph = (t * 1.8 + j * 0.5 + k * 0.3) % 1
                ellipse(c, ex + (j - 0.5) * 14, ey - 10 - 40 * ph, 5, 5); c.set_source_rgba(1, 1, 0.7, 1 - ph); c.fill()
    # passes of acid: first wave, washed away; second wave after the sugar rain, not washed
    wx = sally_pos(t)[0]
    for bi in range(4):
        for k in range(3):
            t0 = spit_t() + 0.12 * (bi + 3 * k) * 0.5
            gone = wash_t() + 0.6 * (tw(HOLE)[0] - 180) / 720 if t > wash_t() else 1e9
            one(bi, k, t0, gone)
            one(bi, k, rain_t() + 0.6 + 0.12 * (bi + 3 * k) * 0.5, 1e9)

def wave(c, t):
    if not (wash_t() - 0.1 < t < wash_e() + 0.3): return
    x, y, _ = sally_pos(t); a = 1 - ease((t - wash_e()) / 0.3)
    c.move_to(x - 520, y + 260)
    c.curve_to(x - 360, y + 120, x - 120, y + 40, x + 40, y + 150)
    c.curve_to(x + 60, y + 200, x - 20, y + 250, x + 80, y + 260); c.close_path()
    c.set_source_rgba(*hexc("#8FD3FF", 0.85 * a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(7); c.stroke()
    for k in range(6):
        ph = (t * 2 + k / 6) % 1
        ellipse(c, x - 60 - k * 70, y + 90 - 60 * ph + 20 * k % 40, 14, 14); c.set_source_rgba(1, 1, 1, a * (1 - ph)); c.fill()

def falling_candy(c, t):
    # first candy lands on the tooth (movement from frame 1)
    for i, (lx, ly, ci) in enumerate(CRUMBS):
        u = ease((t - 0.0 - 0.18 * i) / 0.85)
        ex, ey = tw((lx, ly))
        eaten = ease((t - munch_t() - 0.2 * i) / 1.3)
        if u < 1:
            x = lerp(ex + (i - 1) * 120, ex, u); y = lerp(-150, ey - 20, u); candy(c, x, y, 1.25, t * 4 + i, CANDYCOLS[ci])
        elif eaten < 1:
            sq = back(min(1, (t - 0.85 - 0.18 * i) / 0.25))
            for j in range(4):
                crumb(c, ex + (j - 1.5) * 30, ey - 14 - (j % 2) * 18, 22 * sq * (1 - eaten), CANDYCOLS[(ci + j) % 5])
    # sugar all day: a rain of sweets
    for k in range(7):
        u = (t - rain_t() - 0.12 * k) / 0.9
        if 0 < u < 1:
            x = 120 + k * 140; y = lerp(-120, tw((0, -260))[1] - 20, ease(u))
            candy(c, x, y, 0.9, t * 5 + k, CANDYCOLS[k % 5])
        elif u >= 1 and t < dig_t() + 1.5:
            crumb(c, lerp(260, 820, k / 6), tw((0, -250))[1] - 10 * (k % 2), 18, CANDYCOLS[k % 5])

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    hx, hy = tw(HOLE)
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.16 * ease((t - M3["start"]) / 2.2)
    c.translate(hx, hy); c.scale(z, z); c.translate(-hx, -hy)
    mouth_bg(c, t)
    if t < M1["start"]: em, ar = "shock", "up"
    elif t < F2["start"]: em, ar = "worried", "idle"
    elif t < M2["start"]: em, ar = "worried", "point"
    elif t < F3["start"]: em, ar = "panic", "head"
    elif t < M3["start"]: em, ar = "happy", "up"
    else: em, ar = "panic", "head"
    tooth_char(c, TX, TY + 5 * math.sin(t * 2.4), TS, t, em, (0, -0.8), ar, hole=hole_u(t),
               shiver=0.5 * (1 - ease((t - 0.9) / 1.0)) if t > 0.9 else 0.0)
    # bacteria wake up and munch
    for k, p in enumerate(BACS):
        u = wake_u(k, t)
        if u <= 0: continue
        bx, by = tw(p)
        if t > dig_t(): bx = lerp(bx, hx + (k - 1.5) * 40, 0.6 * ease((t - dig_t()) / 1.0)); by = lerp(by, hy - 20, 0.6 * ease((t - dig_t()) / 1.0))
        ch = abs(math.sin(t * 11 + k)) if munch_t() < t < M2["start"] + 0.5 or t > rain_t() + 0.3 else 0.0
        wx = sally_pos(t)[0]; sq = max(0, 1 - abs(wx - bx) / 140) if wash_t() < t < wash_e() else 0.0
        bacterium(c, bx, by - 20 - 8 * abs(math.sin(t * 6 + k)), 48 * back(u), t, k, ch, sq)
    falling_candy(c, t)
    acid_drops(c, t)
    gums(c, t)
    wave(c, t)
    sx, sy, sr = sally_pos(t)
    bob = abs(math.sin(t * 8)) * 6 * R.talking("acid", t)
    sm = "shock" if t < 2.0 else "happy" if t < F2["start"] else "sass" if t < F3["start"] else "happy" if t < M3["start"] else "shock"
    sarm = "up" if t < slide_e() + 0.4 or (wash_t() < t < wash_e()) else ("point" if F2["start"] < t < F3["start"] else "idle")
    sally_char(c, sx, sy - bob, 0.55, t, sm, (0.5, 0.6) if sx < 540 else (-0.6, 0.6), sarm, sr)
    if slide_s() < t < slide_e():
        for k in range(4):
            u = ease((t - slide_s()) / (slide_e() - slide_s())) - 0.05 * (k + 1)
            if u > 0:
                x = lerp(-160, 180, u); c.move_to(x - 80 - 20 * k, 510 + 24 * k); c.line_to(x - 200 - 30 * k, 510 + 24 * k)
                c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if t > cav_t() - 0.1:
        a = ease((t - cav_t() + 0.1) / 0.3)
        for k in range(3): bolt(c, hx - 150 + k * 150, hy - 110 - 30 * (k % 2), 1.2, a)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k_, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw_ = d.textlength(ln_, font=f); y = 215 + k_ * 140
                d.text((540 - tw_ / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw_ / 2, y), ln_, font=f, fill=(255, 225, 77) if k_ else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        else:
            if t < M1["start"] - 0.1: tag(im, "SUGAR LANDS ON YOUR TEETH", 540, 290, 46, (255, 179, 218))
            elif t < F2["start"] - 0.1: tag(im, "PLAQUE = A STICKY LAYER OF BACTERIA", 540, 290, 38, (139, 211, 70))
            elif t < M2["start"] - 0.1: tag(im, "BACTERIA + SUGAR = ACID", 540, 290, 48, (216, 242, 74))
            elif t < F3["start"] - 0.1: tag(im, "ACID MELTS ENAMEL (TOOTH SHELL)", 540, 290, 42, (255, 255, 255))
            elif t < M3["start"] - 0.1: tag(im, "SALIVA WASHES ACID AWAY", 540, 290, 46, (143, 211, 255))
            else: tag(im, "TOO MUCH ACID = A HOLE = CAVITY", 540, 290, 42, (255, 225, 77))
        if t > 2.6 and t < M3["start"] and not (wash_t() - 0.2 < t < wash_e() + 0.3):
            tag(im, "ENAMEL", 250, 830, 32, (255, 255, 255))
            tag(im, "GUMS", 930, 1340, 32, (255, 150, 160))
        for t0, word, col, sz in ((spit_t() + 0.2, "ACID!", (216, 242, 74), 120), (melt_t() + 0.1, "MELT!", (255, 255, 255), 120),
                                  (wash_t() + 0.2, "SPLASH!", (143, 211, 255), 120), (cav_t(), "CAVITY!", (255, 225, 77), 130)):
            if t0 < t < t0 + 1.1: hic_text(im, 540, 470, int(sz * back(min(1, (t - t0) / 0.25))), 1.0, word, col)
    ops.append(labs)

# ---------------- scene 2: toothache + the dentist's filling ----------------
def mini_tooth(c, x, y, s, t, hole=1.0, fill=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    gloss(c, tooth_path, TOOTHC, hl_pos=(0.22, 0.12))
    if fill < 1: hole_shape(c, hole, t)
    if fill > 0:
        b_ = back(min(1, fill))
        c.save(); c.translate(HOLE[0], HOLE[1] + 20); c.scale(b_, b_)
        c.move_to(-66, -26); c.curve_to(-40, -40, 40, -40, 66, -26); c.curve_to(60, 60, -60, 60, -66, -26); c.close_path()
        g = cairo.LinearGradient(-60, -30, 60, 40); g.add_color_stop_rgb(0, 0.92, 0.94, 0.97); g.add_color_stop_rgb(1, 0.6, 0.64, 0.7)
        c.set_source(g); c.fill_preserve(); stroke(c, 6); c.restore()
    c.restore()
    hf_face(c, x, y - 10 * s, 0.95 * s, t, "stomach", "happy" if fill > 0.5 else "worried", (0, 0), seed=3)

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st); ft = wtime("F4", "fill", 0.8); dt = wtime("F4", "dentist", 0.6)
    c.translate(W / 2, H * 0.62); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.62)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#E3F4FF")[:3]); g.add_color_stop_rgb(1, *hexc("#BFE3F7")[:3]); c.set_source(g); c.paint()
    rrect(c, 640, 700, 340, 240, 20); fill_stroke(c, "#FFFFFF", OWb)   # wall poster of a tooth
    c.save(); c.translate(810, 830); c.scale(0.3, 0.3); gloss(c, tooth_path, TOOTHC, lw=14, hl=False); c.restore()
    # person with a sore cheek
    hx, hy = 400, 1010
    c.move_to(140, 1500); c.curve_to(160, 1200, 640, 1200, 660, 1500); c.line_to(660, 1920); c.line_to(140, 1920); c.close_path(); fill_stroke(c, "#8E44AD", OWb)
    c.save(); c.translate(hx, hy)
    gloss(c, lambda cc: (ellipse(cc, 0, 0, 150, 165)), "#E8C3A0", lw=7, hl=False)
    ellipse(c, 95, 70, 55, 45); c.set_source_rgba(1, 0.45, 0.45, 0.5); c.fill()   # swollen sore cheek
    c.move_to(-153, -25); c.curve_to(-158, -210, 158, -210, 153, -25); c.curve_to(90, -110, -80, -115, -153, -25); c.close_path(); fill_stroke(c, "#2B1D16", 7)
    for side in (-1, 1):
        if t < dt:   # squinting in pain
            c.move_to(side * 52 - 24, 0); c.line_to(side * 52 + 4 * side, 12); c.line_to(side * 52 + 24, 0); stroke(c, 6)
        else:
            ellipse(c, side * 52, 10, 24, 28); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
            ellipse(c, side * 52 + 10, 16, 11, 13); c.set_source_rgb(0.15, 0.1, 0.05); c.fill()
    if t < dt: c.move_to(-36, 92); c.curve_to(-14, 76, 14, 76, 36, 92); stroke(c, 6)
    else: c.move_to(-36, 80); c.curve_to(-14, 100, 14, 100, 36, 80); stroke(c, 6)
    c.restore()
    # hand pressed on the cheek (rubs while it hurts)
    rub = 8 * math.sin(t * 9) * (1 - ease((t - dt) / 0.4))
    hand_x = hx + 190 + rub; hand_y = hy + 90 + lerp(0, 330, ease((t - dt) / 0.5))
    limb(c, [(600, 1400), (660, 1250), (hand_x, hand_y)], 40, "#8E44AD", hand=True, hand_r=50, skin="#E8C3A0")
    if t < dt:
        for k in range(3):
            bolt(c, hx + 250 + 30 * k, hy - 40 + 60 * k + 6 * math.sin(t * 14 + k), 1.0 + 0.1 * math.sin(t * 12), 1.0)
    # the tooth gets its filling on "fill"
    mini_tooth(c, 830, 1250, 0.42, t, hole=1.0, fill=(t - ft) / 0.3 if t > ft else 0.0)
    if t > ft:
        for k in range(5):
            a = k * 2 * math.pi / 5 + t; sparkle(c, 830 + 150 * math.cos(a), 1150 + 90 * math.sin(a), 18 * back(min(1, (t - ft) / 0.3)))
    def labs(im):
        tag(im, "A CAVITY WON'T HEAL ON ITS OWN", 540, 300, 42, (255, 225, 77))
        tag(im, "TOOTH PAIN? SEE A DENTIST", 540, 370, 30, (255, 255, 255))
        if t > ft: tag(im, "FILLING", 830, 1420, 30, (220, 226, 235))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#A83A50" if who == "acid" else "#FDE3DA")); c.paint()
        if who == "acid": sally_char(c, ax, 575, rr / 210, t, "happy")
        else: tooth_char(c, ax, 480 + 250 * rr / 320, rr / 320, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def brush_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(-0.5 + 0.12 * math.sin(t * 9)); c.scale(s, s)
    rrect(c, -260, -26, 380, 52, 26); fill_stroke(c, "#4A90E2", 8)
    rrect(c, 100, -40, 130, 40, 12); fill_stroke(c, "#FFFFFF", 7)
    for k in range(6): rrect(c, 108 + k * 20, -95, 14, 58, 6); fill_stroke(c, "#E8F6FF", 4)
    c.move_to(110, -100); c.curve_to(150, -140, 190, -90, 230, -120); c.set_source_rgba(*hexc("#7FD0F7")); c.set_line_width(30); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(110, -100); c.curve_to(150, -140, 190, -90, 230, -120); c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.stroke()
    c.restore()

def floss_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for side in (-1, 1):
        c.save(); c.translate(side * 95, 30); c.scale(0.33, 0.33); gloss(c, tooth_path, TOOTHC, lw=20, hl=False); c.restore()
    off = 40 * math.sin(t * 6)
    c.move_to(-160, -160 + off); c.curve_to(-40, -60, 40, -60, 160, -160 - off)
    c.move_to(0, -200); c.line_to(0, 160 + off * 0.5)
    c.set_source_rgb(0, 0, 0); c.set_line_width(14); c.stroke()
    c.move_to(0, -200); c.line_to(0, 160 + off * 0.5); c.set_source_rgb(1, 1, 1); c.set_line_width(7); c.stroke()
    c.restore()

def nosugar_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    candy(c, 0, 0, 1.3, 0.2 * math.sin(t * 3), "#FF5FA2")
    c.arc(0, 0, 160, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0); c.set_line_width(38); c.stroke()
    c.arc(0, 0, 160, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(26); c.stroke()
    c.move_to(-113, -113); c.line_to(113, 113); c.set_source_rgba(0, 0, 0); c.set_line_width(38); c.stroke()
    c.move_to(-113, -113); c.line_to(113, 113); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(26); c.stroke()
    c.restore()

def sc_tips(c, t, ops, st, en):
    M4, F5 = LN["M4"], LN["F5"]
    c.set_source_rgba(*hexc("#E3F4FF")); c.paint()
    for i in range(0, W, 46):
        for j in range(0, 1500, 46):
            ellipse(c, i + (j % 92) / 2, j, 4, 4); c.set_source_rgba(0.45, 0.65, 0.85, 0.3); c.fill()
    c.rectangle(0, 1500, W, 420); c.set_source_rgba(*hexc("#F4FAFF")); c.fill()
    end = ease((t - F5["start"] + 0.2) / 0.5)
    for (sx, sw_) in ((330, 200), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.4, 0.5, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    by = 1170 - bob
    ks = [wtime("M4", "brush", 0.1), wtime("M4", "floss", 0.5), wtime("M4", "cut", 0.8)]
    tooth_char(c, 330, by, 0.5, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 770, 1240
        if q == 0: brush_icon(c, px, py, 0.9 * sc_, t)
        elif q == 1: floss_icon(c, px, py, 0.9 * sc_, t)
        else: nosugar_icon(c, px, py, 0.85 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    if end > 0:
        sally_char(c, 860, 1310 - hop, 0.55, t, "happy", look=(-1, -0.3), arms="up")
        for k in range(4):
            ang = t * 1.4 + k * math.pi / 2
            sparkle(c, 600 + 400 * math.cos(ang), 1060 + 70 * math.sin(ang), 26 * end)
    else:
        sally_char(c, 950, 1420 - hop, 0.42, t, "happy", look=(-1, -0.3), arms="idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw_ = d.textlength(tx, font=f0)
        d.text((540 - tw_ / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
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
                f1 = mont(max(8, int(40 * b_))); m1 = "TOMORROW:"; tw_ = d.textlength(m1, font=f1)
                d.text((540 - tw_ / 2, 372), m1, font=f1, fill=(20, 20, 20))
                f3 = _AF.setdefault(("nx", int(92 * b_)), ImageFont.truetype(ANT, max(8, int(92 * b_)))); tw_ = d.textlength(nxt, font=f3)
                while tw_ > 980 and f3.size > 40:
                    f3 = ImageFont.truetype(ANT, f3.size - 6); tw_ = d.textlength(nxt, font=f3)
                d.text((540 - tw_ / 2 + 5, 430 + 7), nxt, font=f3, fill=(0, 0, 0), stroke_width=11, stroke_fill=(0, 0, 0))
                d.text((540 - tw_ / 2, 430), nxt, font=f3, fill=(255, 225, 77), stroke_width=11, stroke_fill=(0, 0, 0))
            yb = 580 if nxt else 450
            f2 = mont(max(8, int(50 * b_))); msg = "FOLLOW SO YOU DON'T MISS IT" if nxt else "FOLLOW FOR MORE ORGAN DRAMA"; tw_ = d.textlength(msg, font=f2)
            d.rounded_rectangle((540 - tw_ / 2 - 34, yb, 540 + tw_ / 2 + 34, yb + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
            d.text((540 - tw_ / 2, yb + 14), msg, font=f2, fill=(255, 255, 255))
        fc = mont(36); mc = "COMMENT A TOPIC FOR NEXT TIME!"; tw_ = d.textlength(mc, font=fc)
        d.rounded_rectangle((540 - tw_ / 2 - 28, 1690, 540 + tw_ / 2 + 28, 1770), radius=40, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
        d.text((540 - tw_ / 2, 1708), mc, font=fc, fill=(20, 20, 20))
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
        s = int(max(0, at) * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F5 = LN["F5"]
    add(ext("hop"), 0.8, 0.7, 0.3)                                     # candy lands on the tooth
    add(ext("slide"), slide_s() + 0.1, slide_e() - slide_s() - 0.2, 0.3)  # Sally slides in
    add(ext("squeeze"), wake_t(), 0.9, 0.25)                           # bacteria pop up
    add(ext("squeeze"), munch_t(), 1.0, 0.18)                          # munching
    add(ext("slosh"), spit_t(), 1.0, 0.28)                             # acid spat onto the tooth
    add(ext("slosh"), wash_t(), 1.3, 0.38)                             # Sally's wave washes across
    add(ext("hop"), rain_t(), 0.9, 0.25)                               # sugar rain lands
    add(ext("squeeze"), dig_t(), 1.3, 0.28)                            # the hole digs in
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                       # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW_, TH_ = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW_, TH_); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW_ * 0.3, TH_ * 0.55, 40, TW_ * 0.3, TH_ * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFE3EC")[:3]); g.add_color_stop_rgb(1, *hexc("#8E1B3A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW_ * 0.3, TH_ * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 3.3
    tooth_char(c, 360, 420, 0.62, t, "panic", look=(0.5, -0.3), arms="up", hole=1.0)
    for k, (bx, by) in enumerate(((120, 110), (560, 90), (90, 620), (610, 560))):
        candy(c, bx, by, 0.8, k * 0.7, CANDYCOLS[k])
    for k, (bx, by) in enumerate(((290, 250), (440, 245))):
        bacterium(c, bx, by, 30, t, k, 0.8)
    buf = np.ndarray((TH_, TW_, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw_ = d.textlength(txt, font=f)
        while tw_ > 540: sz -= 8; f = ImageFont.truetype(ANT, sz); tw_ = d.textlength(txt, font=f)
        x = 1240 - tw_; y = 30 + k * 190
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


