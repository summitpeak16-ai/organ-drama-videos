"""Organ Drama, self-drawn edition: "Why does your heart pound when you're scared?" (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "sc")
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

# ---- heart rate: 72 bpm, jumps to ~150 when adrenaline says "faster" ----
def fast_t(): return wtime("M2", "faster", 0.3)
def phase(t):
    tf = fast_t()
    if t < tf: return t * 1.2
    ramp = min(t - tf, 0.8)
    return tf * 1.2 + ramp * 1.2 + ramp * ramp / 1.6 * 1.3 + max(0, t - tf - 0.8) * 2.5
def beat(t):
    f = phase(t) % 1
    return math.exp(-f * 8) + 0.45 * math.exp(-max(0, f - 0.2) * 12) * (f > 0.2)
def bpm(t):
    tf = fast_t(); return int(72 + 78 * ease((t - tf) / 0.8))

def heart_body(cc):
    cc.move_to(0, 200); cc.curve_to(-130, 115, -245, 25, -245, -70); cc.curve_to(-245, -170, -160, -225, -90, -215)
    cc.curve_to(-35, -208, 0, -170, 0, -135); cc.curve_to(0, -170, 35, -208, 90, -215)
    cc.curve_to(160, -225, 245, -170, 245, -70); cc.curve_to(245, 25, 130, 115, 0, 200); cc.close_path()

def heart_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, bt=None):
    """The Heart: a glossy red heart guy with vessel 'hair'. Origin at his centre."""
    b = beat(t) if bt is None else bt
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.075 * b), s * (1 + 0.06 * b))
    col = HEARTC
    # vessels on top (aorta arch red, vein blue)
    for lw, cc_ in ((62, "#000000"), (46, "#5B8DEF")):
        c.move_to(-120, -150); c.curve_to(-125, -220, -140, -260, -150, -300); c.set_source_rgba(*hexc(cc_)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for lw, cc_ in ((72, "#000000"), (56, "#D63447")):
        c.move_to(-20, -140); c.curve_to(-25, -300, 120, -320, 130, -210); c.set_source_rgba(*hexc(cc_)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-400, 140 + sw), (430, -60)
    elif arms == "flex": la, ra = (-380, -120 + sw * 0.3), (380, -120 - sw * 0.3)
    else: la, ra = (-370, 200 + sw), (370, 190 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 60, 150), (side * 75, 250), (side * 75, 320)], 26, col)
        for side in (-1, 1): ellipse(c, side * 84, 328, 42, 18); fill_stroke(c, col, OWb)
    limb(c, [(-215, -20), (-290, 60), la], 26, "#FF9DAA", hand=True, hand_r=26)
    limb(c, [(215, -20), (290, 60), ra], 26, "#FF9DAA", hand=True, hand_r=26)
    gloss(c, heart_body, col, hl_pos=(0.24, 0.2))
    c.set_source_rgba(*hexc(dark(col, 0.7))); c.set_line_width(6)
    c.move_to(30, -120); c.curve_to(60, -40, 20, 60, 50, 140); c.stroke()
    c.restore()
    hf_face(c, x, y - 20 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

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

def tube(c, P, w, col, alpha=1.0):
    pts = samp(P, 30)
    for lw, cc_ in ((w + 16, "#000000"), (w, col)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(cc_, alpha)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def cell(c, x, y, r, col=BLOODC):
    ellipse(c, x, y, r, r * 0.8); c.set_source_rgba(*hexc(col)); c.fill_preserve(); c.set_source_rgba(0, 0, 0); c.set_line_width(3.5); c.stroke()
    ellipse(c, x, y, r * 0.45, r * 0.32); c.set_source_rgba(*hexc(dark(col, 0.7))); c.fill()

def kidney(c, x, y, s, glow):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -110); c.curve_to(90, -120, 110, 0, 80, 70); c.curve_to(50, 130, -60, 130, -80, 60)
    c.curve_to(-95, 20, -30, 20, -40, -20); c.curve_to(-60, -70, -50, -105, 0, -110); c.close_path()
    gloss(c, lambda cc: (cc.move_to(0, -110), cc.curve_to(90, -120, 110, 0, 80, 70), cc.curve_to(50, 130, -60, 130, -80, 60),
                          cc.curve_to(-95, 20, -30, 20, -40, -20), cc.curve_to(-60, -70, -50, -105, 0, -110), cc.close_path()), "#9E2B3A", lw=6)
    if glow > 0:
        g = cairo.RadialGradient(10, -140, 10, 10, -140, 150); g.add_color_stop_rgba(0, 1, 0.9, 0.3, 0.8 * glow); g.add_color_stop_rgba(1, 1, 0.9, 0.3, 0)
        c.set_source(g); c.arc(10, -140, 150, 0, 2 * math.pi); c.fill()
    c.move_to(-50, -105); c.curve_to(-30, -190, 50, -200, 70, -110); c.curve_to(30, -95, -10, -95, -50, -105); c.close_path()
    fill_stroke(c, mixc("#F5B041", GOLD, glow), 6)
    c.restore()

def muscle(c, x, y, s, flex, t):
    c.save(); c.translate(x, y); c.rotate(-0.5); c.scale(s * (1 + 0.18 * flex), s * (1 + 0.35 * flex))
    def mpath(cc):
        cc.move_to(-170, 0); cc.curve_to(-90, -95, 90, -95, 170, 0); cc.curve_to(90, 95, -90, 95, -170, 0); cc.close_path()
    for side in (-1, 1):
        rrect(c, side * 170 - 30 + side * 20, -16, 60, 32, 14); fill_stroke(c, "#F7E6D0", 6)
    gloss(c, mpath, mixc("#C0392B", "#E74C3C", flex), lw=7)
    c.save(); mpath(c); c.clip(); c.set_source_rgba(0.45, 0.05, 0.08, 0.5); c.set_line_width(4)
    for k in range(-5, 6):
        c.move_to(-170, k * 16); c.curve_to(-60, k * 22 - 6, 60, k * 22 + 6, 170, k * 16); c.stroke()
    c.restore(); c.restore()

H0 = (540, 1010)
HOVA = (215, 830)
ADR = (185, 1265)
MUS = (880, 1270)
BRN = (880, 545)
V_ADR = [(205, 1150), (230, 1020), (330, 1180), (440, 1130)]
V_MUS = [(650, 1120), (760, 1210), (790, 1150), (840, 1235)]
V_BRN = [(640, 840), (700, 720), (860, 740), (880, 640)]
V_TL = [(430, 840), (380, 700), (200, 660), (-30, 640)]

def danger_t(): return wtime("M1", "danger", 0.5)
def adrenal_t(): return wtime("M1", "adrenal", 0.8)
def shot_t(): return wtime("F2", "shot", 0.2)
def whoa_t(): return LN["F3"]["start"]
def rush_t(): return wtime("M3", "rush", 0.1)
def muscles_t(): return wtime("M3", "muscles", 0.5)

def addie_pos(t):
    w, r = whoa_t(), rush_t()
    top = (H0[0] - 10, H0[1] - 225)
    if t < 1.3:
        u = ease(t / 1.3); return lerp(ADR[0], HOVA[0], u) + 90 * math.sin(math.pi * u), lerp(ADR[1] - 80, HOVA[1], u), 0.5 * (1 - u)
    if t < w: return HOVA[0] + 12 * math.sin(t * 1.4), HOVA[1] + 14 * math.sin(t * 2.2), 0.06 * math.sin(t * 1.7)
    if t < w + 0.6:
        u = ease((t - w) / 0.6); return lerp(HOVA[0], top[0], u), lerp(HOVA[1], top[1], u) - 170 * math.sin(math.pi * u), 0.4 * math.sin(math.pi * u)
    if t < r:
        return top[0], top[1] - 40 * beat(t), 0.08 * math.sin(t * 9)
    P = [top, (700, 860), (760, 1090), (745, 1120)]
    u = ease((t - r) / 1.4)
    if u < 1:
        x_, y_ = bez(*P, u); return x_, y_, 0.5 * math.sin(math.pi * u)
    return 745 + 8 * math.sin(t * 3), 1120 + 8 * math.sin(t * 4), 0.0

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    dt, at, sh, w, r, mt = danger_t(), adrenal_t(), shot_t(), whoa_t(), rush_t(), muscles_t()
    thumps = wtimes("M2", "thump")
    b = beat(t)
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.04 * ease((t - fast_t()) / 1.0)
    shk = 8 * pulse(t, dt, 0.04, 0.4) + sum(10 * pulse(t, k, 0.03, 0.25) for k in thumps) + (2.5 * b if t > fast_t() else 0)
    sx, sy = shake(t, shk)
    c.translate(W / 2 + sx, H * 0.5 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, "#5E1A2A", "#A83A4C")
    # rib-cage hints
    c.set_source_rgba(1, 0.9, 0.85, 0.12); c.set_line_width(38); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(5):
        yy = 700 + k * 150
        c.move_to(40, yy + 60); c.curve_to(200, yy - 40, 400, yy - 20, 470, yy + 40); c.stroke()
        c.move_to(1040, yy + 60); c.curve_to(880, yy - 40, 680, yy - 20, 610, yy + 40); c.stroke()
    # vessels
    tube(c, V_TL, 46, "#D63447"); tube(c, V_BRN, 40, "#D63447"); tube(c, V_MUS, 46, "#D63447"); tube(c, V_ADR, 40, "#5B8DEF")
    rate = 1.2 if t < fast_t() else 2.6
    for P, rev, n in ((V_TL, False, 7), (V_BRN, False, 6), (V_MUS, False, 6), (V_ADR, False, 6)):
        pts = samp(P, 30)
        for k in range(n):
            u = (k / n + phase(t) * 0.22 * (1 if rate < 2 else 1.0)) % 1
            x_, y_ = along(pts, u); cell(c, x_, y_, 13, BLOODC if P is not V_ADR else "#8E2436")
    # brain alarm signal
    if M1["start"] < t:
        bs = back(min(1, (t - M1["start"] - 0.6) / 0.35)) if t > M1["start"] + 0.6 else 0
        if t > dt:
            for k in range(4):
                u = ((t - dt) * 0.9 + k / 4) % 1
                if t < sh + 1.0: bolt(c, lerp(BRN[0] - 60, ADR[0] + 30, u), lerp(BRN[1] + 60, ADR[1] - 160, u), 1.1)
        if bs > 0: brain_char(c, BRN[0], BRN[1], 0.3 * bs, t, "panic" if t > dt else "worried", (-0.6, 0.4), "up" if t > dt else "idle")
    # adrenal gland on top of the kidney
    glow = max(pulse(t, at, 0.15, 1.2), ease((t - sh + 0.3) / 0.3) * (1 - ease((t - sh - 1.2) / 0.6)))
    kidney(c, ADR[0], ADR[1], 0.75, glow)
    if t > sh - 0.2:  # adrenaline drops shoot up the vein into the heart
        pts = samp(V_ADR, 30)
        for k in range(9):
            u = (t - sh + 0.2 - k * 0.14) / 1.0
            if 0 < u < 1: x_, y_ = along(pts, u); wdrop(c, x_, y_, 15, 1.0, GOLD)
        if t > sh + 1.0:
            for k in range(6):
                u = (phase(t) * 0.22 + k / 6) % 1
                x_, y_ = along(samp(V_MUS, 30), u); wdrop(c, x_ + 14, y_ - 10, 9, 0.9, GOLD)
    # muscle powers up with incoming blood
    fl = ease((t - mt + 0.2) / 0.4)
    muscle(c, MUS[0], MUS[1], 0.62, fl * (0.85 + 0.15 * math.sin(t * 10)), t)
    # heart: pump rings
    if t > fast_t():
        for k in range(2):
            f = (phase(t) + k * 0.5) % 1
            c.save(); c.translate(*H0); c.scale(1 + 0.5 * f, 1 + 0.5 * f); heart_body(c); c.restore()
            c.set_source_rgba(1, 0.85, 0.85, 0.35 * (1 - f)); c.set_line_width(10); c.stroke()
    if t < M1["start"]: em, ar = "shock", "up"
    elif t < F2["start"]: em, ar = ("happy", "wave") if t < M1["start"] + 0.8 else ("worried", "point")
    elif t < M2["start"]: em, ar = "worried", "idle"
    elif t < F3["start"]: em, ar = ("happy", "point") if t < thumps[0] else ("shock", "flex")
    elif t < M3["start"]: em, ar = "panic", "flex"
    else: em, ar = ("happy", "point") if t < mt else ("happy", "flex")
    heart_char(c, H0[0], H0[1] + 4 * math.sin(t * 2.4), 0.95, t, em, (-0.5, 0.3), ar)
    am = "shock" if t < 1.0 else "sass" if t < M1["start"] else "happy" if t < F2["start"] else "happy" if t < M2["start"] else "shock" if t < w else "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    ax, ay, arot = addie_pos(t)
    addie_char(c, ax, ay - bob, 0.4, t, am, (0.6, 0.2), "up" if t < 1.3 or (w < t < r) else "point" if F2["start"] < t < M2["start"] else "idle", arot)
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
            return
        if t < M1["start"] - 0.1: tag(im, "FEAR HORMONE INCOMING!", 540, 290, 48, (255, 194, 61))
        elif t < F2["start"] - 0.1: tag(im, "BRAIN SEES DANGER = ALARM!", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        elif t < M2["start"] - 0.1: tag(im, "ADRENALINE ENTERS YOUR BLOOD", 540, 290, 44, (255, 210, 63))
        elif t < F3["start"] - 0.1: tag(im, "ADRENALINE = FASTER, HARDER BEATS", 540, 290, 40, (255, 255, 255))
        elif t < M3["start"] - 0.1: tag(im, "HEART RATE SHOOTS UP", 540, 290, 48, (255, 225, 77))
        else: tag(im, "MORE BLOOD + OXYGEN TO MUSCLES", 540, 290, 42, (127, 208, 247))
        hb = bpm(t); col = (255, 255, 255) if hb < 100 else (255, 90, 80)
        tag(im, f"BPM {hb}", 165, 420, 38, (20, 20, 20), col)
        tag(im, "HEART", H0[0] + 150, H0[1] + 175, 30, (255, 179, 186))
        tag(im, "ADRENALINE", ax, ay - 112, 26, (255, 194, 61))
        if t > M1["start"] + 0.8: tag(im, "BRAIN", BRN[0], BRN[1] - 95, 28, (247, 163, 189))
        if t > at - 0.2: tag(im, "ADRENAL GLAND", ADR[0] + 20, ADR[1] - 205, 28, (255, 210, 63))
        if t > mt - 0.3: tag(im, "MUSCLES", MUS[0], MUS[1] - 120, 30, (231, 76, 60), (255, 255, 255))
        if dt < t < dt + 1.3: hic_text(im, 820, 760, int(100 * back(min(1, (t - dt) / 0.25))), 1.0, "DANGER!", (255, 90, 80))
        for k, tk in enumerate(thumps):
            if tk < t < tk + 0.45: hic_text(im, (300, 790, 540)[k % 3], (690, 690, 640)[k % 3], int(110 * back(min(1, (t - tk) / 0.15))), 1.0, "THUMP!", (255, 90, 120))
        if w < t < w + 1.2: hic_text(im, 820, 760, int(100 * back(min(1, (t - w) / 0.25))), 1.0, "WHOA!", (255, 225, 77))
        if mt < t < mt + 1.3: hic_text(im, 820, 1110, int(95 * back(min(1, (t - mt) / 0.25))), 1.0, "POWER!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: a real person scared by a spider ----------------
def spider(c, x, y, s, t):
    c.move_to(x, 0); c.line_to(x, y - 40 * s); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.stroke()
    c.save(); c.translate(x, y); c.scale(s, s)
    for side in (-1, 1):
        for k in range(4):
            a = -0.6 + k * 0.4 + 0.1 * math.sin(t * 10 + k)
            c.move_to(side * 20, 0); c.curve_to(side * 70, -30 + k * 10, side * 90, k * 25 - 20, side * (100 + 6 * k), 40 + k * 18 + 10 * a)
            c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke()
    ellipse(c, 0, 10, 48, 55); c.set_source_rgba(*hexc("#2B2B2B")); c.fill_preserve(); stroke(c, 5)
    ellipse(c, 0, -45, 30, 28); c.set_source_rgba(*hexc("#2B2B2B")); c.fill_preserve(); stroke(c, 5)
    for side in (-1, 1):
        ellipse(c, side * 12, -50, 9, 10); c.set_source_rgb(1, 1, 1); c.fill(); ellipse(c, side * 12, -48, 4, 5); c.set_source_rgb(0, 0, 0); c.fill()
    c.restore()

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    sx, sy = shake(t, 4)
    c.translate(W / 2 + sx, H * 0.55 + sy); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#3D2C5E")[:3]); g.add_color_stop_rgb(1, *hexc("#7E6BB0")[:3]); c.set_source(g); c.paint()
    hx, hy, s = 470, 1020, 1.4
    c.move_to(210, 1920); c.curve_to(210, 1450, 320, 1340, 470, 1330); c.curve_to(620, 1340, 730, 1450, 730, 1920); c.close_path(); fill_stroke(c, "#16A085", OWb)
    # pounding heart in the chest
    b = beat(t)
    for k in range(2):
        f = (phase(t) + k * 0.5) % 1
        c.save(); c.translate(470, 1730); c.scale(0.22 * (1 + 0.9 * f), 0.22 * (1 + 0.9 * f)); heart_body(c); c.restore()
        c.set_source_rgba(1, 0.8, 0.8, 0.6 * (1 - f)); c.set_line_width(6); c.stroke()
    c.save(); c.translate(470, 1730); c.scale(0.22 * (1 + 0.22 * b), 0.22 * (1 + 0.22 * b)); gloss(c, heart_body, HEARTC, lw=OWb / 0.22 * 0.6); c.restore()
    for side in (-1, 1):  # hands up in fright
        wv = 14 * math.sin(t * 30)
        limb(c, [(470 + side * 200, 1420), (470 + side * 300, 1240), (470 + side * 280 + wv, 1010)], 52, "#16A085", hand=True, hand_r=40, skin=R.SKIN)
    c.save(); c.translate(hx, hy); c.rotate(0.06 * math.sin(t * 25)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 140), R.SKIN, lw=6, hl=False)
    for k in range(9):  # hair standing on end
        a = -2.5 + k * 0.12 * 5.5 / 4.5
        x0, y0 = 118 * math.cos(a), 128 * math.sin(a) - 20
        c.move_to(x0 - 18, y0 + 6); c.line_to(x0 * 1.45, y0 * 1.45 - 20 + 6 * math.sin(t * 20 + k)); c.line_to(x0 + 18, y0 + 6); c.close_path(); fill_stroke(c, "#3B2A1E", 5)
    c.move_to(-125, -50); c.curve_to(-120, -165, 120, -165, 125, -50); c.curve_to(60, -100, -60, -100, -125, -50); c.close_path(); fill_stroke(c, "#3B2A1E", 6)
    for side in (-1, 1):
        ellipse(c, side * 46, -5, 30, 34); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 46 + 8, -5, 9, 10); c.set_source_rgb(0, 0, 0); c.fill()
        c.move_to(side * 22, -62); c.line_to(side * 70, -72); stroke(c, 6)
    ellipse(c, 0, 72, 30, 40); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 6)
    c.save(); c.scale(1 / s, 1 / s); wdrop(c, 120 * s, -40 * s, 15, 1.0, "#8FD3FF"); c.restore()
    c.restore()
    spider(c, 860, 1020 + 60 * math.sin((t - st) * 3), 0.9, t)
    def labs(im):
        tag(im, "FEAR = FIGHT-OR-FLIGHT MODE", 540, 300, 44, (255, 194, 61))
        tk = phase(t) % 1
        if tk < 0.35: hic_text(im, 760, 1720, int(80 * back(min(1, tk / 0.1))), 1.0, "THUMP!", (255, 90, 120))
        tag(im, "POUNDING HEART WITH NO SCARE? SEE A DOCTOR", 540, 1385, 30, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#5E1A2A" if who == "acid" else "#FFE3D6")); c.paint()
        if who == "acid": addie_char(c, ax, 575, rr / 210, t, "happy")
        else: heart_char(c, ax, 590, rr / 260, t, "worried")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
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

def shoulders_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    dn = 0.5 + 0.5 * math.sin(t * 2.5)
    c.move_to(-150, 120); c.curve_to(-150, 10 + 30 * dn, -60, -10 + 30 * dn, 0, -10 + 30 * dn); c.curve_to(60, -10 + 30 * dn, 150, 10 + 30 * dn, 150, 120); c.close_path(); fill_stroke(c, "#16A085", 7)
    ellipse(c, 0, -70, 55, 62); fill_stroke(c, R.SKIN, 7)
    for side in (-1, 1):
        ax, ay = side * 115, -80 + 25 * dn
        c.move_to(ax, ay - 40); c.line_to(ax, ay + 10); c.set_source_rgb(0, 0, 0); c.set_line_width(20); c.stroke()
        c.move_to(ax - 22, ay + 2); c.line_to(ax, ay + 30); c.line_to(ax + 22, ay + 2); c.close_path(); fill_stroke(c, "#FFE14D", 5)
    c.restore()

def safe_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); sc_ = s * (1 + 0.05 * math.sin(t * 4)); c.scale(sc_, sc_)
    c.move_to(0, -110); c.curve_to(50, -80, 90, -80, 100, -80); c.curve_to(100, 20, 70, 80, 0, 115); c.curve_to(-70, 80, -100, 20, -100, -80); c.curve_to(-90, -80, -50, -80, 0, -110); c.close_path()
    fill_stroke(c, "#2ECC71", 8)
    c.move_to(-42, 0); c.line_to(-10, 34); c.line_to(48, -32); c.set_source_rgb(1, 1, 1); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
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
    by = 1240 - bob
    ks = [wtime("M4", "breathe", 0.25), wtime("M4", "relax", 0.5), wtime("M4", "remind", 0.75)]
    calm = 0.4 + 0.3 * math.sin(t * 2.2) ** 2  # slower, calmer beat
    heart_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True, bt=calm * 0.5)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 760, by - 110
        if q == 0: breath_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: shoulders_icon(c, px, py, 0.95 * sc_, t)
        else: safe_icon(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    addie_char(c, 870, 1330 - hop, 0.6, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 1.2, 0.3)             # Addie rushes in from the adrenal gland
    add(ext("slosh"), shot_t() - 0.2, 1.2, 0.3)   # adrenaline drops shoot up the vein
    for tk in wtimes("M2", "thump"): add(ext("squeeze"), tk, 0.35, 0.4)  # big heart thumps
    add(ext("hop"), whoa_t() + 0.45, 0.6, 0.45)   # Addie lands on top of the heart
    add(ext("slide"), rush_t(), 1.4, 0.3)         # Addie rides the blood to the muscle
    add(ext("squeeze"), muscles_t() - 0.2, 0.5, 0.3)  # muscle powers up
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)  # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FF9AA2")[:3]); g.add_color_stop_rgb(1, *hexc("#5E1A2A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    for k in range(2):
        c.save(); c.translate(360, 450); c.scale(0.85 + 0.25 * k, 0.85 + 0.25 * k); heart_body(c); c.restore()
        c.set_source_rgba(1, 1, 1, 0.5 - 0.2 * k); c.set_line_width(10); c.stroke()
    heart_char(c, 360, 450, 0.72, t, "panic", look=(0.4, -0.2), arms="up", bt=1.0)
    addie_char(c, 1070, 560, 0.5, t, "shock", look=(-1, -0.1), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 30 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    hic_text(img, 300, 120, 90, 1.0, "THUMP!", (255, 90, 120))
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


