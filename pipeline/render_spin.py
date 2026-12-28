"""Organ Drama, self-drawn edition: "Why do you get dizzy after spinning?" (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "sp")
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


# ===== NEW EPISODE CODE: Why do you get dizzy after spinning? =====
EARC = "#F4A08A"      # the Inner Ear (peach-pink)
EAR_D = "#C9665A"
SWC = "#5EC8F2"       # Swirly the fluid drop
TUBEC = "#F7C6B8"     # canal walls
FLUIDC = "#BDEBFA"    # fluid inside the canals
LC = (540, 700)       # main loop centre
LRX, LRY = 185, 235   # main loop radii
HAIR = (540, 935)     # hair cells at the bottom of the loop
IC0 = (835, 1290)     # Inner Ear character

def ear_body(cc):
    ellipse(cc, 0, 0, 215, 205)

def ear_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, dizzy=0.0):
    """The Inner Ear: a round peach guy with a snail-shell (cochlea) swirl on his tummy and three little loops on his head."""
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = EARC
    rot = 0.08 * math.sin(t * 3.1) * dizzy
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-430, -60), (400, 140 + sw)
    elif arms == "head": la, ra = (-170, -230 + sw * 0.2), (170, -230 - sw * 0.2)
    else: la, ra = (-370, 200 + sw), (370, 190 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 175), (side * 80, 255), (side * 80, 320)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 328, 42, 18); fill_stroke(c, "#2C3E50", OWb)
    # three little canal loops on his head
    for k, (lx, ly, rx, ry, a) in enumerate(((0, -250, 55, 80, 0.0), (-95, -215, 60, 42, -0.5), (95, -215, 42, 60, 0.5))):
        c.save(); c.translate(lx, ly); c.rotate(a); ellipse(c, 0, 0, rx, ry)
        c.set_source_rgb(0, 0, 0); c.set_line_width(34); c.stroke_preserve(); c.set_source_rgba(*hexc(TUBEC)); c.set_line_width(20); c.stroke_preserve()
        c.set_source_rgba(*hexc(FLUIDC)); c.set_line_width(8); c.stroke(); c.restore()
    limb(c, [(-200, 20), (-290, 80), la], 26, col, hand=True, hand_r=26)
    limb(c, [(200, 20), (290, 80), ra], 26, col, hand=True, hand_r=26)
    gloss(c, ear_body, col, hl_pos=(0.24, 0.16))
    # cochlea swirl on the lower right of his body
    c.save(); c.translate(120, 110)
    for k in range(60):
        a = k * 0.18; r = 6 + k * 0.9
        if k == 0: c.move_to(r * math.cos(a), r * math.sin(a))
        else: c.line_to(r * math.cos(a), r * math.sin(a))
    c.set_source_rgba(*hexc(EAR_D)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()
    c.restore()
    hf_face(c, x, y - 10 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))
    if dizzy > 0.05:
        stars(c, x, y - 330 * s, 190 * s, t, 4, dizzy)

def swirl_mark(c, x, y, r, a=1.0):
    for k in range(40):
        an = k * 0.3; rr = 2 + k * r / 40
        if k == 0: c.move_to(x + rr * math.cos(an), y + rr * math.sin(an))
        else: c.line_to(x + rr * math.cos(an), y + rr * math.sin(an))
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def swirly_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Swirly: a small sky-blue drop of inner-ear fluid with a pink bow and a swirl."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = SWC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    g = cairo.RadialGradient(0, 0, 40, 0, 0, 260); g.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.35); g.add_color_stop_rgba(1, 0.6, 0.9, 1, 0)
    c.set_source(g); c.arc(0, 0, 260, 0, 2 * math.pi); c.fill()
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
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
    c.restore()
    swirl_mark(c, 62, -95, 30)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 25 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

# ---------------- timing ----------------
def stop_t(): return wtime("M2", "stop", 0.85)
def settle_s(): return wtime("M3", "dizzy", 0.75) - 1.6
def settle_e(): return settle_s() + 2.0
def spin_on(t): return 1 - ease((t - stop_t()) / 0.25)
def dizzy_amt(t): return ease((t - stop_t() - 0.2) / 0.5) * (1 - ease((t - settle_e() - 0.3) / 0.8))

_OM = {}
def omega():
    if "w" not in _OM:
        ts, D = settle_s(), settle_e() - settle_s()
        w0 = 2 * math.pi / 2.0; T = ts + D / 2
        k = round((w0 * T - math.pi / 2) / (2 * math.pi)); _OM["w"] = (math.pi / 2 + 2 * math.pi * k) / T
    return _OM["w"]
def theta(t):
    w = omega(); ts, te = settle_s(), settle_e(); D = te - ts
    if t < ts: return w * t
    if t < te: u = (t - ts) / D; return w * ts + w * D * (u - u * u / 2)
    return w * (ts + D / 2)
def speed(t):  # 0..1 fluid speed
    ts, te = settle_s(), settle_e()
    if t < ts: return 1.0
    return max(0.0, 1 - (t - ts) / (te - ts))

def swirly_pos(t):
    th = theta(t)
    x, y = LC[0] + LRX * math.cos(th), LC[1] + LRY * math.sin(th)
    return x, y, 0.35 * math.sin(2 * th) * speed(t)

def canal(c, cx, cy, rx, ry, rot=0.0, w=150):
    c.save(); c.translate(cx, cy); c.rotate(rot); ellipse(c, 0, 0, rx, ry)
    c.set_source_rgb(0, 0, 0); c.set_line_width(w + 18); c.stroke_preserve()
    c.set_source_rgba(*hexc(TUBEC)); c.set_line_width(w); c.stroke_preserve()
    c.set_source_rgba(*hexc(FLUIDC)); c.set_line_width(w - 34); c.stroke(); c.restore()

def flow_chevrons(c, t, a):
    if a <= 0.02: return
    th0 = theta(t)
    for k in range(10):
        th = th0 + 0.4 + k * 2 * math.pi / 10
        x, y = LC[0] + LRX * math.cos(th), LC[1] + LRY * math.sin(th)
        dx, dy = -LRX * math.sin(th), LRY * math.cos(th); n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
        px, py = -dy, dx
        c.move_to(x - dx * 14 + px * 18, y - dy * 14 + py * 18); c.line_to(x + dx * 14, y + dy * 14); c.line_to(x - dx * 14 - px * 18, y - dy * 14 - py * 18)
        c.set_source_rgba(0.15, 0.5, 0.8, 0.7 * a); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def hair_cells(c, t, bend):
    hx, hy = HAIR
    # jelly dome (cupula) leaning with the flow
    c.move_to(hx - 62, hy + 40); c.curve_to(hx - 55 + bend * 50, hy - 70, hx + 55 + bend * 50, hy - 70, hx + 62, hy + 40); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.45); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.8); c.set_line_width(4); c.stroke()
    for k in range(7):
        bx = hx - 42 + k * 14
        c.move_to(bx, hy + 40); c.curve_to(bx, hy + 5, bx + bend * 30, hy - 20, bx + bend * 58, hy - 42 + abs(bend) * 8)
        c.set_source_rgba(*hexc("#FF6FA0")); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    rrect(c, hx - 70, hy + 34, 140, 22, 10); fill_stroke(c, "#E8798A", 5)

def spin_arrows(c, t, a):
    if a <= 0.02: return
    c.save(); c.translate(LC[0], LC[1] + 80); c.rotate(t * 3.2)
    for k in range(3):
        a0 = k * 2 * math.pi / 3
        c.arc(0, 0, 440, a0, a0 + 1.3)
        c.set_source_rgba(0, 0, 0, a); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.arc(0, 0, 440, a0, a0 + 1.3); c.set_source_rgba(1, 0.88, 0.3, a); c.set_line_width(14); c.stroke()
        ae = a0 + 1.3; x1, y1 = 440 * math.cos(ae), 440 * math.sin(ae); tx, ty = -math.sin(ae), math.cos(ae)
        c.move_to(x1 + tx * 40, y1 + ty * 40); c.line_to(x1 - math.cos(ae) * 30, y1 - math.sin(ae) * 30); c.line_to(x1 + math.cos(ae) * 30, y1 + math.sin(ae) * 30); c.close_path()
        c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(5); c.stroke()
    c.restore()

def cochlea(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    pts = [((14 + k * 2.1) * math.cos(k * 0.16), (14 + k * 2.1) * math.sin(k * 0.16)) for k in range(70)]
    for lw, col in ((70, "#000000"), (54, TUBEC), (22, FLUIDC)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()

def draw_inner_ear(c, t, sp):
    # side canals and the base chamber, then the big loop on top
    canal(c, 300, 990, 210, 95, -0.25, 120)
    canal(c, 800, 1000, 95, 200, 0.45, 120)
    cochlea(c, 230, 1230, 0.9)
    ellipse(c, 540, 975, 150, 95); c.set_source_rgb(0, 0, 0); c.fill()
    ellipse(c, 540, 975, 136, 82); c.set_source_rgba(*hexc(TUBEC)); c.fill()
    ellipse(c, 540, 975, 112, 62); c.set_source_rgba(*hexc(FLUIDC)); c.fill()
    canal(c, LC[0], LC[1], LRX, LRY, 0.0, 150)
    flow_chevrons(c, t, sp)

# ---------------- scene 1: inside the inner ear ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    st = stop_t(); son = spin_on(t); dz = dizzy_amt(t); sp = speed(t)
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0)
    shk = 7 * pulse(t, st, 0.04, 0.35)
    sx, sy = shake(t, shk)
    roll = 0.025 * math.sin(t * 2.6) * dz
    c.translate(W / 2 + sx, H * 0.45 + sy); c.scale(z, z); c.rotate(roll); c.translate(-W / 2, -H * 0.45)
    # warm tissue background; its pattern turns while the body spins
    c.save(); c.translate(W / 2, H * 0.42); c.rotate(min(t, st) * 1.6 + 0.12 * math.sin(t * 2) * dz); c.translate(-W / 2, -H * 0.42)
    tissue_bg(c, t, "#8A3242", "#C25A62"); c.restore()
    g = cairo.RadialGradient(540, 780, 100, 540, 780, 900); g.add_color_stop_rgba(0, 1, 0.9, 0.85, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    c.rectangle(-200, -200, W + 400, H + 400); c.set_source(g); c.fill()
    spin_arrows(c, t, son * ease(t / 0.3))
    draw_inner_ear(c, t, sp)
    lx, ly, lrot = swirly_pos(t)
    # hair cells bend when the fluid rushes past them (flow is leftward at the bottom)
    near = math.exp(-((lx - HAIR[0]) / 260) ** 2) if ly > LC[1] else 0.0
    bend = -(0.55 + 0.45 * near) * sp
    if t < 0.15: bend *= t / 0.15
    hair_cells(c, t, bend)
    # the Inner Ear character
    if t < M1["start"]: em, ar = "happy", "up"
    elif t < F2["start"]: em, ar = ("happy", "wave") if t < M1["start"] + 1.2 else ("happy", "point")
    elif t < M2["start"]: em, ar = "happy", "point"
    elif t < st: em, ar = "happy", "point"
    elif t < F3["start"]: em, ar = "shock", "up"
    elif t < M3["start"]: em, ar = "worried", "idle"
    elif t < settle_e(): em, ar = "worried", "head"
    else: em, ar = "happy", "point"
    ear_char(c, IC0[0], IC0[1] + 5 * math.sin(t * 2.4), 0.56, t, em, (-0.6, -0.3), ar, dizzy=dz)
    lm = "happy" if t < st else "shock" if t < F3["start"] + 0.6 else "worried" if t < settle_s() else "happy"
    bob = abs(math.sin(t * 8)) * 6 * R.talking("acid", t)
    swirly_char(c, lx, ly - bob, 0.4, t, lm, (0.4, -0.3), "up" if sp > 0.5 else "idle", lrot)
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
        if t < M1["start"] - 0.1: tag(im, "YOU'RE SPINNING!", 540, 290, 48, (255, 194, 61))
        elif t < F2["start"] - 0.1: tag(im, "3 FLUID LOOPS IN YOUR INNER EAR", 540, 290, 42, (255, 255, 255))
        elif t < M2["start"] - 0.1: tag(im, "MOVING FLUID BENDS TINY HAIRS", 540, 290, 44, (127, 216, 250))
        elif t < st - 0.1: tag(im, "HAIRS TELL THE BRAIN: SPINNING!", 540, 290, 42, (255, 225, 77))
        elif t < M3["start"] - 0.1: tag(im, "YOU STOP... THE FLUID DOESN'T!", 540, 290, 44, (255, 150, 120))
        else: tag(im, "BRAIN VS EYES = DIZZY", 540, 290, 48, (255, 225, 77))
        tag(im, "FLUID LOOP", LC[0], LC[1] - LRY - 110, 32, (189, 235, 250))
        tag(im, "TINY HAIRS", HAIR[0] - 250, HAIR[1] + 30, 30, (255, 170, 200))
        tag(im, "INNER EAR", IC0[0] + 150, IC0[1] - 235, 28, (244, 160, 138))
        if t < st: tag(im, "SPIN SENSOR: ON", 190, 420, 34, (20, 20, 20), (255, 225, 77))
        if M3["start"] < t < settle_e() + 0.4:
            a_ = ease((t - M3["start"]) / 0.3)
            if a_ > 0.5:
                tag(im, "BRAIN: SPINNING!", 175, 560, 30, (231, 76, 60), (255, 255, 255))
                if t > wtime("M3", "eyes", 0.5): tag(im, "EYES: STOPPED!", 905, 560, 30, (46, 204, 113), (20, 20, 20))
        if st < t < st + 1.2: hic_text(im, 540, 470, int(110 * back(min(1, (t - st) / 0.25))), 1.0, "STOP!", (255, 90, 80))
        wt = wtime("F1", "spin", 0.2)
        ft = wtime("F3", "slosh", 0.6)
        if ft < t < ft + 1.2: hic_text(im, 540, 470, int(100 * back(min(1, (t - ft) / 0.25))), 1.0, "SLOSH!", (127, 216, 250))
        dt = wtime("M3", "dizzy", 0.9)
        if dt < t < dt + 1.4: hic_text(im, 540, 470, int(110 * back(min(1, (t - dt) / 0.25))), 1.0, "DIZZY!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: a kid who just stopped spinning ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.rotate(0.05 * math.sin(t * 2.4)); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#8EC9F0")[:3]); g.add_color_stop_rgb(1, *hexc("#CDEBFF")[:3]); c.set_source(g); c.paint()
    # a playground: a spinning merry-go-round behind the kid, and grass
    c.rectangle(-200, 1560, W + 400, 600); c.set_source_rgba(*hexc("#7BC96F")); c.fill()
    ellipse(c, 820, 1590, 230, 60); fill_stroke(c, "#E74C3C", 8)
    rrect(c, 805, 1380, 30, 210, 10); fill_stroke(c, "#F1C40F", 7)
    for k in range(4):
        a = k * math.pi / 2 + t * 0.6
        c.move_to(820, 1400); c.line_to(820 + 200 * math.cos(a), 1585 + 50 * math.sin(a)); stroke(c, 9)
    for k in range(5):  # clouds
        ellipse(c, (120 + k * 260 + t * 15) % 1300 - 100, 760 + (k % 2) * 90, 90, 40); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    hx, hy, s = 470, 1070, 1.4
    c.move_to(210, 1920); c.curve_to(210, 1450, 320, 1340, 470, 1330); c.curve_to(620, 1340, 730, 1450, 730, 1920); c.close_path(); fill_stroke(c, "#8E44AD", OWb)
    c.save(); c.translate(hx, hy); c.rotate(0.12 * math.sin(t * 2.4)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 140), "#D9B59A", lw=6, hl=False)
    c.move_to(-128, -30); c.curve_to(-130, -175, 130, -175, 128, -30); c.curve_to(70, -95, -60, -100, -128, -30); c.close_path(); fill_stroke(c, "#3B2A1E", 6)
    for side in (-1, 1):  # swirly dizzy eyes
        ex = side * 48
        ellipse(c, ex, 0, 34, 38); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        c.save(); c.translate(ex, 2); c.rotate(-t * 6 * side)
        for k in range(30):
            an = k * 0.4; rr = 1 + k * 0.85
            if k == 0: c.move_to(rr * math.cos(an), rr * math.sin(an))
            else: c.line_to(rr * math.cos(an), rr * math.sin(an))
        c.set_source_rgb(0.1, 0.1, 0.15); c.set_line_width(4.5); c.stroke(); c.restore()
        c.move_to(ex - 26, -58); c.curve_to(ex - 10, -50, ex + 10, -50, ex + 26, -58); stroke(c, 6)
    c.move_to(-30, 85); c.curve_to(-15, 70, 0, 100, 15, 80); c.curve_to(22, 72, 28, 78, 32, 84); stroke(c, 5)  # wobbly mouth
    c.restore()
    stars(c, hx, hy - 230, 190, t, 5, 1.0)
    limb(c, [(470 + 200, 1420), (470 + 330, 1250), (470 + 280, 1060)], 52, "#8E44AD", hand=True, hand_r=40, skin="#D9B59A")
    limb(c, [(470 - 200, 1420), (470 - 330, 1300), (470 - 380, 1180)], 52, "#8E44AD", hand=True, hand_r=40, skin="#D9B59A")
    def labs(im):
        tag(im, "JUST STOPPED = ROOM STILL \"SPINS\"", 540, 300, 42, (255, 194, 61))
        tag(im, "DIZZY OFTEN WITHOUT SPINNING? SEE A DOCTOR", 540, 1385, 30, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#2E6E9E" if who == "acid" else "#FDE3DA")); c.paint()
        if who == "acid": swirly_char(c, ax, 585, rr / 230, t, "happy")
        else: ear_char(c, ax, 580, rr / 330, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def slow_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.rotate(t * 0.8)
    c.arc(0, 0, 105, 0.3, 2 * math.pi - 0.5); c.set_source_rgb(0, 0, 0); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.arc(0, 0, 105, 0.3, 2 * math.pi - 0.5); c.set_source_rgba(*hexc("#1ABC9C")); c.set_line_width(20); c.stroke()
    ae = 2 * math.pi - 0.5; x1, y1 = 105 * math.cos(ae), 105 * math.sin(ae)
    c.move_to(x1 + 45 * -math.sin(ae) * -1, y1 + 45 * math.cos(ae) * -1)
    c.move_to(x1 - 32 * math.cos(ae), y1 - 32 * math.sin(ae)); c.line_to(x1 + 32 * math.cos(ae), y1 + 32 * math.sin(ae)); c.line_to(x1 + 45 * math.sin(ae), y1 - 45 * math.cos(ae)); c.close_path()
    fill_stroke(c, "#1ABC9C", 6); c.restore()
    ft = _AF.setdefault(("slow",), None)
    c.restore()

def spot_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for r, col in ((120, "#E74C3C"), (85, "#FFFFFF"), (50, "#E74C3C"), (18, "#FFFFFF")):
        ellipse(c, 0, 0, r, r); fill_stroke(c, col, 7)
    c.restore()
    ex, ey = x - 230 * s, y + 10 * s  # an eye staring at the target
    c.save(); c.translate(ex, ey); c.scale(s, s)
    c.move_to(-75, 0); c.curve_to(-35, -55, 35, -55, 75, 0); c.curve_to(35, 55, -35, 55, -75, 0); c.close_path(); fill_stroke(c, "#FFFFFF", 7)
    ellipse(c, 18, 0, 26, 26); c.set_source_rgba(*hexc("#45B3D1")); c.fill(); ellipse(c, 20, 0, 12, 12); c.set_source_rgb(0, 0, 0); c.fill()
    c.restore()

def chair_icon(c, x, y, s, t):
    c.save(); c.translate(x, y + 4 * math.sin(t * 3) * s); c.scale(s, s)
    rrect(c, -70, -150, 140, 130, 26); fill_stroke(c, "#F39C12", 8)
    rrect(c, -95, -25, 190, 50, 20); fill_stroke(c, "#E67E22", 8)
    for side in (-1, 1):
        c.move_to(side * 75, 25); c.line_to(side * 85, 120); stroke(c, 14)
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
    ks = [wtime("M4", "spin", 0.2), wtime("M4", "stare", 0.45), wtime("M4", "sit", 0.75)]
    ear_char(c, 370, by, 0.5, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 790, by - 120
        if q == 0: slow_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: spot_icon(c, px + 40, py, 0.75 * sc_, t)
        else: chair_icon(c, px, py + 40, 1.0 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    swirly_char(c, 870, 1330 - hop, 0.55, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slosh"), 0.05, 1.8, 0.3)                    # Swirly whooshes round the loop
    add(ext("slosh"), LN["F2"]["start"] + 0.3, 1.8, 0.28)  # swirling past the hairs
    add(ext("slosh"), LN["F3"]["start"], 2.0, 0.33)       # still sloshing after the stop
    add(ext("slide"), settle_s() + 0.2, 1.6, 0.25)        # she slows down and settles
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFB59E")[:3]); g.add_color_stop_rgb(1, *hexc("#5A1830")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 3.3
    c.save(); c.translate(360, 420); c.scale(0.6, 0.6); c.translate(-LC[0], -LC[1] - 120)
    draw_inner_ear(c, t, 1.0); hair_cells(c, t, -0.8)
    spin_arrows(c, 0.4, 1.0)
    swirly_char(c, LC[0] + LRX, LC[1], 0.34, t, "happy", (0, -0.3), "up", 0.3)
    c.restore()
    ear_char(c, 860, 600, 0.36, t, "worried", look=(-0.6, -0.3), arms="head", dizzy=1.0)
    swirly_char(c, 1130, 610, 0.4, t, "shock", look=(-1, -0.1), arms="up")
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


