"""Organ Drama, self-drawn edition: "Why do your pupils get bigger in the dark?" (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "pu")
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


# ===== NEW EPISODE CODE: Why do your pupils get bigger in the dark? =====
IRISC = "#45B3D1"
IRIS_D = "#1F6F94"
LUMIC = "#FFF06A"
EC = (540, 800)      # eye centre
IR = 245             # iris radius
HOV = (215, 1215)    # Lumi hover point
IC0 = (835, 1290)    # Iris character

def iris_body(cc):
    ellipse(cc, 0, 0, 225, 215)

def iris_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False):
    """The Iris: a round blue guy with a ring of iris fibres and eyelash hair. Origin at his centre."""
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = IRISC
    c.save(); c.translate(x, y); c.scale(s, s)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-430, -60), (400, 140 + sw)
    elif arms == "shield": la, ra = (-150, -170 + sw * 0.2), (150, -170 - sw * 0.2)
    else: la, ra = (-370, 200 + sw), (370, 190 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 180), (side * 80, 260), (side * 80, 320)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 328, 42, 18); fill_stroke(c, "#2C3E50", OWb)
    limb(c, [(-205, 20), (-290, 80), la], 26, col, hand=True, hand_r=26)
    limb(c, [(205, 20), (290, 80), ra], 26, col, hand=True, hand_r=26)
    # eyelash hair
    for k, a in enumerate((-0.5, -0.15, 0.2)):
        c.move_to(170 * math.sin(a), -205 * math.cos(a)); c.curve_to(250 * math.sin(a) - 20, -290, 300 * math.sin(a) + 30, -300, 330 * math.sin(a) + 40, -270)
        c.set_line_width(OWb * 1.6); c.set_source_rgb(0, 0, 0); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    gloss(c, iris_body, col, hl_pos=(0.24, 0.16))
    # ring of iris fibres around the face
    c.save(); iris_body(c); c.clip()
    for k in range(40):
        a = k * 2 * math.pi / 40
        c.move_to(165 * math.cos(a), 160 * math.sin(a)); c.line_to(222 * math.cos(a), 212 * math.sin(a))
        c.set_source_rgba(*hexc(IRIS_D, 0.55)); c.set_line_width(7); c.stroke()
    c.restore()
    iris_body(c); stroke(c, OWb)
    c.restore()
    hf_face(c, x, y - 5 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def star_path(cc, ro, ri, n=5, rot=-math.pi / 2):
    pts = [((ro if k % 2 == 0 else ri) * math.cos(rot + k * math.pi / n), (ro if k % 2 == 0 else ri) * math.sin(rot + k * math.pi / n)) for k in range(2 * n)]
    m = [((pts[k][0] + pts[(k + 1) % len(pts)][0]) / 2, (pts[k][1] + pts[(k + 1) % len(pts)][1]) / 2) for k in range(len(pts))]
    cc.move_to(*m[-1])
    for k in range(len(pts)):
        cc.curve_to(pts[k][0], pts[k][1], pts[k][0], pts[k][1], *m[k])
    cc.close_path()

def lumi_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Lumi the Light Ray: a small glowing yellow star girl with a pink bow."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = LUMIC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    g = cairo.RadialGradient(0, 0, 40, 0, 0, 300); g.add_color_stop_rgba(0, 1, 0.97, 0.6, 0.55); g.add_color_stop_rgba(1, 1, 0.97, 0.6, 0)
    c.set_source(g); c.arc(0, 0, 300, 0, 2 * math.pi); c.fill()
    for k in range(10):  # little light rays spinning around her
        a = t * 1.2 + k * math.pi / 5
        c.move_to(215 * math.cos(a), 215 * math.sin(a)); c.line_to(255 * math.cos(a), 255 * math.sin(a))
        c.set_source_rgba(1, 0.95, 0.5, 0.9); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if arms == "up": la, ra = (-235, -160 + sw), (235, -160 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (255, -60)
    else: la, ra = (-215, 110 + sw), (215, 110 - sw)
    limb(c, [(-110, 50), (-160, 70), la], 15, col, hand=True, hand_r=17)
    limb(c, [(110, 50), (160, 70), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 45, 135), (side * 48, 165), (side * 50, 195)], 15, col)
        ellipse(c, side * 56, 202, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, lambda cc: star_path(cc, 190, 112), col, hl_pos=(0.3, 0.25))
    c.save(); c.translate(-62, -118); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 15 * s, 0.62 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

# ---------------- timing ----------------
def lightsoff_t(): return wtime("F1", "lights", 0.3)
def pull_t(): return wtime("M2", "pull", 0.4)
def whoa_t(): return LN["F3"]["start"]
def bright_t(): return wtime("M3", "bright", 0.6)
def shrink_t(): return wtime("M3", "shrink", 0.8)
def darkness(t):
    return ease((t - lightsoff_t()) / 0.3) * (1 - ease((t - bright_t()) / 0.3))
def pupil_r(t):
    r = 62 + 113 * ease((t - pull_t()) / 1.3)
    return r - 118 * ease((t - shrink_t() + 0.2) / 0.7)

def lumi_pos(t):
    w = whoa_t(); f2 = LN["F2"]["start"]; sh = shrink_t()
    if t < 1.4:
        u = ease(t / 1.4); return lerp(-160, HOV[0], u), lerp(500, HOV[1], u) - 100 * math.sin(math.pi * u), 0.5 * (1 - u), 0.5
    if t < w: return HOV[0] + 12 * math.sin(t * 1.4), HOV[1] + 14 * math.sin(t * 2.2), 0.06 * math.sin(t * 1.7), 0.5
    if t < w + 1.0:  # zoom into the pupil
        u = ease((t - w) / 1.0)
        x, y = bez(HOV, (HOV[0] - 60, 500), (EC[0] - 200, EC[1] - 200), EC, u)
        return x, y, 2 * math.pi * u, lerp(0.5, 0.13, u)
    if t < sh:  # tiny, glowing inside, at the back of the eye
        return EC[0] + 20 * math.sin(t * 3), EC[1] + 18 + 10 * math.sin(t * 4), 0.1 * math.sin(t * 5), 0.13
    u = ease((t - sh) / 0.7)  # squeezed back out
    return lerp(EC[0], HOV[0], u), lerp(EC[1], HOV[1], u) - 200 * math.sin(math.pi * u), -2 * math.pi * u, lerp(0.13, 0.5, u)

RAYS = [((k * 0.618) % 1, (k * 0.377) % 1, (k * 0.271) % 1) for k in range(60)]
def light_rays(c, t, pr, dk):
    """Little light rays streaming at the eye. Those that hit the pupil go in; the rest bounce off the iris."""
    rate = 3.0
    for k, (a, b, cph) in enumerate(RAYS):
        ph = (t * 0.55 + a) % 1
        sx, sy = -80 + 1240 * b, -60
        ang = 2 * math.pi * cph; rad = 250 * math.sqrt((k * 0.531) % 1)
        tx, ty = EC[0] + rad * math.cos(ang), EC[1] + rad * math.sin(ang) * 0.95
        inside = rad < pr
        if ph < 0.75:
            u = ph / 0.75; x, y = lerp(sx, tx, u), lerp(sy, ty, u)
            r = 11; al = 0.9 if dk > 0.5 else 0.5
        else:
            u = (ph - 0.75) / 0.25
            if inside: x, y, r, al = tx, ty, 11 * (1 - u), 0.9
            else: x, y, r, al = tx + 60 * u * math.cos(ang), ty + 60 * u * math.sin(ang), 11, 0.9 * (1 - u)
        # in the dark only a few rays exist
        if dk > 0.5 and k % 4: continue
        g = cairo.RadialGradient(x, y, 1, x, y, r * 3); g.add_color_stop_rgba(0, 1, 0.97, 0.6, al); g.add_color_stop_rgba(1, 1, 0.97, 0.6, 0)
        c.set_source(g); c.arc(x, y, r * 3, 0, 2 * math.pi); c.fill()
        ellipse(c, x, y, r, r); c.set_source_rgba(1, 1, 0.85, al); c.fill()

def draw_eye(c, t, pr, dk, mus=0.0, ret=0.0):
    ex, ey = EC
    def almond(cc):
        cc.move_to(ex - 480, ey); cc.curve_to(ex - 300, ey - 400, ex + 300, ey - 400, ex + 480, ey)
        cc.curve_to(ex + 300, ey + 380, ex - 300, ey + 380, ex - 480, ey); cc.close_path()
    almond(c); c.set_source_rgb(0.98, 0.97, 0.95); c.fill()
    c.save(); almond(c); c.clip()
    for k in range(5):  # faint veins
        a0 = math.pi * (0.85 + 0.08 * k) if k < 3 else math.pi * (0.05 + 0.08 * (k - 3))
        c.move_to(ex + 470 * math.cos(a0), ey + 200 * math.sin(a0)); c.curve_to(ex + 400 * math.cos(a0), ey + 40, ex + 330 * math.cos(a0), ey + 60, ex + 290 * math.cos(a0), ey + 20)
        c.set_source_rgba(0.9, 0.35, 0.4, 0.35); c.set_line_width(3); c.stroke()
    # iris
    g = cairo.RadialGradient(ex, ey, pr, ex, ey, IR)
    g.add_color_stop_rgb(0, *hexc("#7FD8EA")[:3]); g.add_color_stop_rgb(0.6, *hexc(IRISC)[:3]); g.add_color_stop_rgb(1, *hexc(IRIS_D)[:3])
    ellipse(c, ex, ey, IR, IR); c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    for k in range(64):  # radial muscle fibres (the dilator), glow pink while pulling
        a = k * 2 * math.pi / 64 + 0.02 * math.sin(k * 3.1)
        r0 = pr + 10; r1 = IR - 12
        c.move_to(ex + r0 * math.cos(a), ey + r0 * math.sin(a)); c.line_to(ex + r1 * math.cos(a), ey + r1 * math.sin(a))
        if mus > 0: c.set_source_rgba(1, lerp(0.85, 0.45, mus), lerp(0.9, 0.6, mus), 0.35 + 0.45 * mus)
        else: c.set_source_rgba(*hexc(IRIS_D, 0.45))
        c.set_line_width(5 + 3 * mus); c.stroke()
    # pupil (a hole into the eye)
    ellipse(c, ex, ey, pr, pr); c.set_source_rgb(0.03, 0.03, 0.06); c.fill()
    if ret > 0:  # glimpse of the retina at the back, lighting up
        c.save(); ellipse(c, ex, ey, pr, pr); c.clip()
        gg = cairo.RadialGradient(ex, ey + pr * 0.5, 4, ex, ey + pr * 0.5, pr * 1.1)
        gg.add_color_stop_rgba(0, 1, 0.45, 0.35, 0.85 * ret); gg.add_color_stop_rgba(1, 0.6, 0.1, 0.15, 0.15 * ret)
        c.set_source(gg); c.paint()
        for k in range(5):
            ph = (t * 1.4 + k / 5) % 1
            sparkle(c, ex - pr * 0.6 + pr * 1.2 * ((k * 0.37) % 1), ey + pr * 0.35 + 15 * math.sin(t * 4 + k), 12 * (1 - ph) * ret + 1)
        c.restore()
    ellipse(c, ex, ey, pr, pr); stroke(c, 5)
    ellipse(c, ex - IR * 0.42, ey - IR * 0.45, 34, 26); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
    c.restore()
    almond(c); stroke(c, OWb * 1.4)
    for k in range(9):  # lashes
        u = 0.1 + 0.8 * k / 8; x0, y0 = bez((ex - 480, ey), (ex - 300, ey - 400), (ex + 300, ey - 400), (ex + 480, ey), u)
        c.move_to(x0, y0); c.curve_to(x0 + (u - 0.5) * 60, y0 - 50, x0 + (u - 0.5) * 120, y0 - 80, x0 + (u - 0.5) * 160, y0 - 95)
        c.set_source_rgb(0, 0, 0); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def arrows_out(c, t, pr, a=1.0):
    for k in range(6):
        ang = k * math.pi / 3 + 0.3; ph = (t * 1.5 + k * 0.1) % 1
        r0 = pr + 30 + 40 * ph; r1 = r0 + 55
        x0, y0, x1, y1 = EC[0] + r0 * math.cos(ang), EC[1] + r0 * math.sin(ang), EC[0] + r1 * math.cos(ang), EC[1] + r1 * math.sin(ang)
        c.move_to(x0, y0); c.line_to(x1, y1)
        c.set_source_rgba(0, 0, 0, a); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve()
        c.set_source_rgba(1, 0.88, 0.3, a); c.set_line_width(10); c.stroke()
        hx, hy = math.cos(ang), math.sin(ang)
        c.move_to(x1 + hx * 22, y1 + hy * 22); c.line_to(x1 - hy * 22, y1 + hx * 22); c.line_to(x1 + hy * 22, y1 - hx * 22); c.close_path()
        c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke()

# ---------------- scene 1: inside the eye ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    lo, pt, w, bt, sh = lightsoff_t(), pull_t(), whoa_t(), bright_t(), shrink_t()
    dk = darkness(t); pr = pupil_r(t)
    mus = ease((t - M2["start"] - 1.0) / 0.4) * (1 - ease((t - pt - 1.5) / 0.4))
    ret = ease((t - M3["start"]) / 0.5) * (1 - ease((t - bt) / 0.4))
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.06 * ease((t - pt) / 1.5) - 0.06 * ease((t - sh) / 0.8)
    shk = 5 * pulse(t, lo, 0.04, 0.35) + 6 * pulse(t, bt, 0.04, 0.4)
    sx, sy = shake(t, shk)
    c.translate(W / 2 + sx, H * 0.45 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    # face skin around the giant eye
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#F6CFAE")[:3]); g.add_color_stop_rgb(1, *hexc("#E3A77F")[:3]); c.set_source(g); c.paint()
    c.move_to(110, 420); c.curve_to(330, 300, 750, 300, 980, 410); c.set_line_width(60); c.set_source_rgba(*hexc("#4A3426")); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(150, 1180); c.curve_to(380, 1260, 700, 1260, 930, 1170); c.set_source_rgba(0.75, 0.45, 0.35, 0.5); c.set_line_width(8); c.stroke()
    draw_eye(c, t, pr, dk, mus, ret)
    # darkness
    if dk > 0:
        c.rectangle(-200, -200, W + 400, H + 400); c.set_source_rgba(0.03, 0.05, 0.22, 0.6 * dk); c.fill()
        ellipse(c, 930, 160, 60, 60); c.set_source_rgba(1, 1, 0.85, 0.9 * dk); c.fill()  # moon
        ellipse(c, 955, 140, 52, 52); c.set_source_rgba(0.04, 0.05, 0.16, 0.95 * dk); c.fill()
    else:
        c.rectangle(-200, -200, W + 400, H + 400); c.set_source_rgba(1, 1, 0.85, 0.18 * pulse(t, bt, 0.08, 0.8)); c.fill()
    light_rays(c, t, pr, dk)
    if mus > 0: arrows_out(c, t, pr, mus)
    # the Iris character
    if t < M1["start"]: em, ar = "shock", "idle"
    elif t < F2["start"]: em, ar = ("happy", "wave") if t < M1["start"] + 1.2 else ("happy", "point")
    elif t < M2["start"]: em, ar = "worried", "idle"
    elif t < F3["start"]: em, ar = ("happy", "point") if t < pt else ("happy", "up")
    elif t < M3["start"]: em, ar = "happy", "idle"
    elif t < bt: em, ar = "happy", "point"
    else: em, ar = "shock", "up"
    iris_char(c, IC0[0], IC0[1] + 5 * math.sin(t * 2.4), 0.56, t, em, (-0.6, -0.3), ar)
    lm = "shock" if t < 1.0 else "worried" if F2["start"] < t < M2["start"] else "happy" if t < bt else "shock" if t < sh + 0.7 else "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    lx, ly, lrot, ls = lumi_pos(t)
    lumi_char(c, lx, ly - bob, ls, t, lm, (0.6, -0.3), "up" if t < 1.4 or w < t < w + 1.0 or t > sh else "point" if M1["start"] + 3 < t < F2["start"] else "idle", lrot)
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
            if lo < t: hic_text(im, 800, 1110, int(100 * back(min(1, (t - lo) / 0.25))), 1.0, "CLICK!", (255, 225, 77))
            return
        if t < M1["start"] - 0.1: tag(im, "LIGHTS OFF!", 540, 290, 48, (255, 194, 61))
        elif t < F2["start"] - 0.1: tag(im, "PUPIL = THE HOLE IN YOUR IRIS", 540, 290, 44, (255, 255, 255))
        elif t < M2["start"] - 0.1: tag(im, "DARK = VERY FEW LIGHT RAYS", 540, 290, 46, (120, 140, 255), (255, 255, 255))
        elif t < F3["start"] - 0.1: tag(im, "IRIS MUSCLES PULL THE PUPIL OPEN", 540, 290, 40, (255, 225, 77))
        elif t < bt - 0.1: tag(im, "MORE LIGHT REACHES THE RETINA", 540, 290, 44, (255, 150, 120))
        else: tag(im, "BRIGHT LIGHT = PUPIL SHRINKS", 540, 290, 44, (255, 255, 255))
        mm = 2 + 6 * (pr - 4) / 171
        tag(im, f"PUPIL: {mm:.0f} MM", 190, 420, 36, (20, 20, 20), (255, 225, 77))
        tag(im, "IRIS", EC[0] + IR - 20, EC[1] - IR + 10, 32, (127, 216, 234))
        tag(im, "PUPIL", EC[0], EC[1] + max(pr, 60) + 40, 30, (255, 255, 255))
        if ret > 0.3: tag(im, "RETINA (BACK OF EYE)", EC[0], EC[1] - IR - 50, 30, (255, 150, 120))
        tag(im, "IRIS", IC0[0] + 110, IC0[1] - 175, 28, (127, 216, 234))
        if ls > 0.3: tag(im, "LIGHT RAY", lx, ly - 150, 26, (255, 240, 106))
        wt = wtime("M2", "wide", 0.6)
        if wt < t < wt + 1.3: hic_text(im, 540, 470, int(100 * back(min(1, (t - wt) / 0.25))), 1.0, "WIDE!", (255, 225, 77))
        zt = wtime("F3", "zoom", 0.5)
        if zt < t < zt + 1.2: hic_text(im, 540, 470, int(100 * back(min(1, (t - zt) / 0.25))), 1.0, "ZOOM!", (255, 225, 77))
        if sh < t < sh + 1.2: hic_text(im, 540, 470, int(100 * back(min(1, (t - sh) / 0.25))), 1.0, "SHRINK!", (255, 120, 90))
    ops.append(labs)

# ---------------- scene 2: a real person in a dark bedroom ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#1B2148")[:3]); g.add_color_stop_rgb(1, *hexc("#2E3A6E")[:3]); c.set_source(g); c.paint()
    rrect(c, 640, 760, 340, 420, 16); fill_stroke(c, "#0E1330", 8)  # window with the moon
    c.move_to(810, 760); c.line_to(810, 1180); c.move_to(640, 970); c.line_to(980, 970); stroke(c, 8)
    ellipse(c, 890, 860, 46, 46); c.set_source_rgba(1, 1, 0.85, 0.95); c.fill()
    ellipse(c, 910, 845, 40, 40); c.set_source_rgba(*hexc("#0E1330")); c.fill()
    for k in range(6): sparkle(c, 670 + (k * 53) % 290, 790 + (k * 97) % 160, 7)
    c.rectangle(0, 1660, W, 260); c.set_source_rgba(*hexc("#252B55")); c.fill()
    hx, hy, s = 470, 1070, 1.4
    c.move_to(210, 1920); c.curve_to(210, 1450, 320, 1340, 470, 1330); c.curve_to(620, 1340, 730, 1450, 730, 1920); c.close_path(); fill_stroke(c, "#16A085", OWb)
    c.save(); c.translate(hx, hy); c.rotate(0.04 * math.sin(t * 3)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 140), "#D9B59A", lw=6, hl=False)
    c.move_to(-128, -30); c.curve_to(-130, -175, 130, -175, 128, -30); c.curve_to(70, -95, -60, -100, -128, -30); c.close_path(); fill_stroke(c, "#3B2A1E", 6)
    big = 0.55 + 0.45 * ease((t - st) / 1.0)
    for side in (-1, 1):  # wide eyes with huge pupils
        ex = side * 48
        ellipse(c, ex, 0, 34, 38); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, ex + 4, 3, 24, 26); c.set_source_rgba(*hexc(IRISC)); c.fill()
        ellipse(c, ex + 4, 3, 9 + 11 * big, 10 + 11 * big); c.set_source_rgb(0.03, 0.03, 0.06); c.fill()
        ellipse(c, ex - 4, -8, 6, 6); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(ex - 26, -54); c.curve_to(ex - 10, -64, ex + 10, -64, ex + 26, -54); stroke(c, 6)
    ellipse(c, 0, 82, 16, 12); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 5)  # small "oh"
    c.restore()
    limb(c, [(470 + 200, 1420), (470 + 330, 1250), (470 + 280, 1060)], 52, "#16A085", hand=True, hand_r=40, skin="#D9B59A")
    limb(c, [(470 - 200, 1420), (470 - 270, 1560), (470 - 200, 1640)], 52, "#16A085", hand=True, hand_r=40, skin="#D9B59A")
    def labs(im):
        tag(im, "DARK ROOM = BIG PUPILS", 540, 300, 46, (255, 194, 61))
        tag(im, "SUDDENLY UNEVEN PUPILS? SEE A DOCTOR", 540, 1385, 32, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#2E3A6E" if who == "acid" else "#DDF4FA")); c.paint()
        if who == "acid": lumi_char(c, ax, 575, rr / 230, t, "happy")
        else: iris_char(c, ax, 600, rr / 270, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def clock_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 115, 115); fill_stroke(c, "#FFFFFF", 9)
    for k in range(12):
        a = k * math.pi / 6; c.move_to(92 * math.cos(a), 92 * math.sin(a)); c.line_to(104 * math.cos(a), 104 * math.sin(a))
    stroke(c, 6)
    a = t * 2.5 - math.pi / 2; c.move_to(0, 0); c.line_to(78 * math.cos(a), 78 * math.sin(a)); stroke(c, 9)
    c.move_to(0, 0); c.line_to(0, -55); stroke(c, 11)
    ellipse(c, 0, 0, 10, 10); c.set_source_rgb(0, 0, 0); c.fill()
    c.restore()

def sun_x_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(t * 0.6)
    for k in range(10):
        a = k * math.pi / 5; c.move_to(95 * math.cos(a), 95 * math.sin(a)); c.line_to(135 * math.cos(a), 135 * math.sin(a))
        c.set_source_rgba(*hexc("#F39C12")); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.rotate(-t * 0.6)
    ellipse(c, 0, 0, 80, 80); fill_stroke(c, "#FFD23F", 8)
    for sg in (-1, 1):
        c.move_to(-110, -110 * sg); c.line_to(110, 110 * sg)
        c.set_source_rgb(0, 0, 0); c.set_line_width(36); c.stroke_preserve(); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(22); c.stroke()
    c.restore()

def shades_icon(c, x, y, s, t):
    c.save(); c.translate(x, y + 6 * math.sin(t * 4) * s); c.scale(s, s)
    for side in (-1, 1):
        rrect(c, side * 80 - 62, -45, 124, 95, 40); fill_stroke(c, "#1C1C2E", 8)
        ellipse(c, side * 80 - 25, -15, 20, 12); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
    c.move_to(-20, -20); c.curve_to(-8, -34, 8, -34, 20, -20); stroke(c, 9)
    c.move_to(-142, -25); c.line_to(-175, -45); c.move_to(142, -25); c.line_to(175, -45); stroke(c, 9)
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
    by = 1210 - bob
    ks = [wtime("M4", "give", 0.25), wtime("M4", "never", 0.5), wtime("M4", "wear", 0.75)]
    iris_char(c, 370, by, 0.5, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 770, by - 120
        if q == 0: clock_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: sun_x_icon(c, px, py, 0.85 * sc_, t)
        else: shades_icon(c, px, py, 1.0 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    lumi_char(c, 870, 1330 - hop, 0.55, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 1.3, 0.3)              # Lumi flies in
    add(ext("squeeze"), pull_t() - 0.05, 1.3, 0.35)  # pupil stretches open
    add(ext("slide"), whoa_t(), 1.0, 0.32)         # Lumi zooms into the pupil
    add(ext("squeeze"), shrink_t() - 0.2, 0.8, 0.3)  # pupil squeezes small
    add(ext("hop"), shrink_t() + 0.45, 0.6, 0.4)   # Lumi pops back out and lands
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)   # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#7FD8EA")[:3]); g.add_color_stop_rgb(1, *hexc("#141A40")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    # giant pupil eye on the left
    c.save(); c.translate(380, 390); c.scale(0.62, 0.62); c.translate(-EC[0], -EC[1]); draw_eye(c, t, 185, 0.0); c.restore()
    lumi_char(c, 1080, 590, 0.42, t, "shock", look=(-1, -0.1), arms="up")
    iris_char(c, 760, 600, 0.36, t, "shock", look=(-0.6, -0.3), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 30 + k * 190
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


