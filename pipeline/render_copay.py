"""Insurance Drama (insurance series), self-drawn edition: "Copay vs coinsurance?" (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "b")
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



# ===== NEW SERIES PILOT: Is it too late to get health insurance in California? =====
SHC = "#3D8BFD"      # Coverage the shield (male)
SH_D = "#1E5BB8"
COINC = "#FFC93C"    # Penny the coin (female)
IC0 = (835, 1290)
TILES = [("NOV", 30), ("DEC", 290), ("JAN", 550), ("FEB", 810)]   # x of each month tile
TY0, TY1, TW_ = 640, 900, 240
GROUND = 1040

def shield_path(cc):
    cc.move_to(0, -215); cc.curve_to(80, -170, 160, -165, 205, -170)
    cc.curve_to(215, 20, 150, 150, 0, 230)
    cc.curve_to(-150, 150, -215, 20, -205, -170)
    cc.curve_to(-160, -165, -80, -170, 0, -215); cc.close_path()

def shield_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False):
    """Coverage: a friendly blue shield guy with a gold rim and a little heart badge."""
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = SHC
    c.save(); c.translate(x, y); c.scale(s, s)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-430, -60), (400, 140 + sw)
    elif arms == "stop": la, ra = (-380, 160 + sw), (360, -120)
    else: la, ra = (-370, 200 + sw), (370, 190 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 60, 190), (side * 75, 260), (side * 80, 320)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 328, 42, 18); fill_stroke(c, "#2C3E50", OWb)
    limb(c, [(-190, -40), (-290, 60), la], 26, col, hand=True, hand_r=26)
    limb(c, [(190, -40), (290, 60), ra], 26, col, hand=True, hand_r=26)
    # gold rim then the blue face plate
    c.save(); c.scale(1.08, 1.06); shield_path(c); fill_stroke(c, "#F5C542", OWb); c.restore()
    gloss(c, shield_path, col, hl_pos=(0.26, 0.14))
    # heart badge low on the shield
    c.save(); c.translate(0, 150); c.scale(0.55, 0.55)
    c.move_to(0, 30); c.curve_to(-70, -20, -45, -75, 0, -40); c.curve_to(45, -75, 70, -20, 0, 30); c.close_path()
    fill_stroke(c, "#FF6B8B", 9); c.restore()
    c.restore()
    hf_face(c, x, y - 30 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def coin_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Penny: a small shiny gold coin girl with a pink bow."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = COINC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    g = cairo.RadialGradient(0, 0, 40, 0, 0, 260); g.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(g); c.arc(0, 0, 260, 0, 2 * math.pi); c.fill()
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-140, 30), (-170, 60), la], 15, col, hand=True, hand_r=17)
    limb(c, [(140, 30), (170, 60), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 50, 140), (side * 52, 170), (side * 54, 200)], 15, col)
        ellipse(c, side * 60, 207, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 160, 160), col, hl_pos=(0.26, 0.2))
    ellipse(c, 0, 0, 128, 128); c.set_source_rgba(*hexc("#E0A21E")); c.set_line_width(7); c.stroke()
    for k in range(36):  # rim ridges
        a = k * math.pi / 18
        c.move_to(140 * math.cos(a), 140 * math.sin(a)); c.line_to(156 * math.cos(a), 156 * math.sin(a))
    c.set_source_rgba(*hexc("#C98A12")); c.set_line_width(4); c.stroke()
    c.save(); c.translate(-70, -135); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 0, 0.66 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()


# ===== EPISODE in03: Copay vs coinsurance (the price tag and the pie) =====
IC0 = (850, 1290)
GROUND = 1100
PX0 = 150
MONEY = "#7BD389"
CX, CY = 560, 720            # stage centre for receipts and the pie
TAGC = "#FFC23D"
PLANC = "#8EC5FF"

def jar_path(cc, x=0, top=-110, bot=110, w=100):
    cc.move_to(x - w * 0.62, top); cc.line_to(x + w * 0.62, top)
    cc.curve_to(x + w * 0.62, top + 40, x + w, top + 50, x + w, top + 120)
    cc.line_to(x + w, bot - 50); cc.curve_to(x + w, bot, x + w - 40, bot, x + w - 60, bot)
    cc.line_to(x - w + 60, bot); cc.curve_to(x - w + 40, bot, x - w, bot, x - w, bot - 50)
    cc.line_to(x - w, top + 120); cc.curve_to(x - w, top + 50, x - w * 0.62, top + 40, x - w * 0.62, top); cc.close_path()

# ---------------- timing ----------------
def tag_t(): return wtime("M1", "copay", 0.3)
def fixed_t(): return wtime("M1", "fixed", 0.45)
def rec_ts(): return [wtime("M2", "same", 0.2), wtime("M2", "no", 0.45), wtime("M2", "big", 0.7)]
def pie_t(): return LN["F3"]["start"] - 0.1
def pct_t(): return wtime("M3", "percentage", 0.3)
def ded_t(): return wtime("M3", "deductible", 0.5)
def grow_t():
    b = wtimes("M3", "big"); return b[0] if b else LN["M3"]["start"] + LN["M3"]["dur"] * 0.75
def slice_t(): return wtime("M3", "slice", 0.9)
REC_S = [0.62, 0.9, 1.22]
SLIDE = 0.45

def hop(u, h): return -h * 4 * u * (1 - u)

def penny_pos(t):
    if t < 1.0:
        u = ease(t / 1.0); return lerp(-120, PX0, u), GROUND + hop(u, 160), -0.6 * (1 - u), "up"
    for r in rec_ts():
        if r + SLIDE - 0.1 < t < r + SLIDE + 0.45: return PX0, GROUND + hop(min(1, (t - r - SLIDE + 0.1) / 0.55), 70), 0.0, "up"
    pt = pct_t()
    if pt < t < pt + 0.6: return PX0, GROUND + hop((t - pt) / 0.6, 60), 0.0, "up"
    if LN["F3"]["start"] - 0.2 < t < pt: return PX0, GROUND, 0.0, "point"
    return PX0 + 5 * math.sin(t * 2), GROUND + 5 * math.sin(t * 3), 0.0, "idle"

def price_tag(c, x, y, s=1.0, rot=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(-120, -70); c.line_to(80, -70); c.line_to(140, 0); c.line_to(80, 70); c.line_to(-120, 70); c.close_path()
    c.set_source_rgba(*hexc(TAGC, a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(8); c.stroke()
    ellipse(c, 85, 0, 14, 14); c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(5); c.stroke()
    c.restore()

def tag_state(t):
    """Where the fixed $20 tag is: hovering above Penny, or riding on the current receipt."""
    tt = tag_t()
    if t < tt - 0.2: return None
    sc = back(min(1, (t - tt + 0.2) / 0.35))
    hx, hy = 300, 820 + 10 * math.sin(t * 3)
    rs = rec_ts()
    k = sum(t >= r + SLIDE for r in rs) - 1
    if t > pie_t() - 0.3:
        u = ease(min(1, (t - pie_t() + 0.3) / 0.4)); return hx, lerp(hy, 1500, u), sc * (1 - u), 0.0
    if k < 0: return hx, hy, sc, 0.0
    r = rs[k]; u = ease(min(1, (t - r - SLIDE) / 0.45))
    rh = 260 * REC_S[k]
    tx, ty = CX - 20, CY + rh - 70 * REC_S[k] + 10
    return lerp(hx, tx, u), lerp(hy, ty, u) + hop(u, 160), sc * lerp(1, 0.7, u), 0.0

def rec_state(t, k):
    rs = rec_ts(); r = rs[k]
    if t < r: return None
    u = ease(min(1, (t - r) / SLIDE))
    nxt = rs[k + 1] if k + 1 < len(rs) else pie_t() - 0.35
    v = ease(min(1, max(0, (t - nxt) / 0.4)))
    if v >= 1: return None
    return lerp(W + 300, CX, u) + v * 900, CY + 10 * math.sin(t * 2 + k), REC_S[k]

def receipt(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -170, -260, 340, 520, 18); fill_stroke(c, "#FFFFFF", 9 / s ** 0.5)
    for k in range(5):
        c.move_to(-120, -130 + k * 55); c.line_to(120 - (70 if k % 2 else 0), -130 + k * 55); c.set_source_rgba(0.72, 0.76, 0.82); c.set_line_width(14); c.stroke()
    c.move_to(-170, 150); c.line_to(170, 150); c.set_dash([16, 12]); stroke(c, 5); c.set_dash([])
    c.restore()

def pie_state(t):
    pt = pie_t()
    if t < pt: return None
    u = ease(min(1, (t - pt) / 0.5))
    g = ease((t - grow_t()) / 0.6)
    r = 200 * (1 + 0.42 * g)
    return lerp(-400, CX + 40, u), CY + 40 + 30 * g, r, ease((t - pct_t()) / 0.45), g

def draw_pie(c, t):
    ps = pie_state(t)
    if not ps: return
    x, y, r, sep, g = ps
    a0, a1 = math.pi * 0.9, math.pi * 0.9 + 2 * math.pi * 0.2   # the 20% slice faces Penny
    c.move_to(x, y); c.arc(x, y, r, a1, a0 + 2 * math.pi); c.close_path(); fill_stroke(c, PLANC, OWb)
    am = (a0 + a1) / 2; ox, oy = math.cos(am) * 70 * sep, math.sin(am) * 70 * sep
    if sep > 0:
        glow = 0.35 + 0.25 * math.sin(t * 6)
        gr = cairo.RadialGradient(x + ox, y + oy, 10, x + ox, y + oy, r * 0.9); gr.add_color_stop_rgba(0, 1, 0.85, 0.3, glow * sep); gr.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
        c.set_source(gr); c.arc(x + ox, y + oy, r * 0.9, 0, 2 * math.pi); c.fill()
    c.move_to(x + ox, y + oy); c.arc(x + ox, y + oy, r, a0, a1); c.close_path(); fill_stroke(c, TAGC, OWb)
    ellipse(c, x, y, r * 0.18, r * 0.18); c.set_source_rgba(1, 1, 1, 0.35); c.fill()

def ded_icon(c, t):
    dt = ded_t()
    if t < dt - 0.1 or t > grow_t() - 0.1: return
    s_ = back(min(1, (t - dt + 0.1) / 0.3)) * 0.55
    x, y = 905, 520
    c.save(); c.translate(x, y); c.scale(s_, s_)
    jar_path(c); c.set_source_rgba(0.85, 0.95, 1, 0.85); c.fill()
    c.save(); jar_path(c); c.clip(); c.rectangle(-120, -60, 240, 180); c.set_source_rgba(*hexc(MONEY)); c.fill(); c.restore()
    jar_path(c); stroke(c, 9)
    ellipse(c, 70, 90, 46, 46); fill_stroke(c, "#2ECC71", 7)
    c.move_to(48, 90); c.line_to(64, 108); c.line_to(94, 72); c.set_source_rgb(1, 1, 1); c.set_line_width(11); c.stroke()
    c.restore()

def coverage_pos(t):
    x0, y0 = IC0; gt = grow_t()
    if gt < t < gt + 0.7: u = (t - gt) / 0.7; return x0, y0 + hop(u, 90)
    return x0, y0 + 5 * math.sin(t * 2.4)

# ---------------- scene 1: the price tag and the pie ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    z = 1.0 + (0.08 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.04 * ease((t - M2["start"]) / 2.0) - 0.04 * ease((t - F3["start"]) / 0.8) + 0.03 * ease((t - grow_t()) / 1.0)
    shk = 9 * pulse(t, grow_t(), 0.03, 0.4)
    sx, sy = shake(t, shk)
    c.translate(W / 2 + sx, H * 0.45 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#BFE3FF")[:3]); g.add_color_stop_rgb(1, *hexc("#FFE7B8")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(540, 1650)
    for k in range(18):
        a = math.pi + k * math.pi / 17 + 0.02 * math.sin(t); c.move_to(0, 0); c.arc(0, 0, 1800, a, a + 0.07); c.close_path(); c.set_source_rgba(1, 1, 1, 0.22); c.fill()
    c.restore()
    for k in range(3):  # palm trees in the distance
        px = 120 + k * 420; c.move_to(px, 1180); c.curve_to(px + 10, 1100, px + 25, 1060, px + 20, 1010); c.set_source_rgba(0.45, 0.35, 0.25, 0.35); c.set_line_width(14); c.stroke()
        for j in range(5):
            a = -math.pi / 2 + (j - 2) * 0.55; c.move_to(px + 20, 1010); c.curve_to(px + 20 + 60 * math.cos(a), 1000 + 50 * math.sin(a), px + 20 + 90 * math.cos(a), 1010 + 60 * math.sin(a) + 30, px + 20 + 110 * math.cos(a), 1040 + 60 * math.sin(a))
            c.set_source_rgba(0.2, 0.5, 0.3, 0.3); c.set_line_width(12); c.stroke()
    c.rectangle(-200, GROUND + 10, W + 400, 900); c.set_source_rgba(*hexc("#F2D49B")); c.fill()
    c.move_to(-200, GROUND + 10); c.line_to(W + 200, GROUND + 10); stroke(c, 7)
    recs = []
    for k in range(3):
        rs_ = rec_state(t, k)
        if rs_: receipt(c, *rs_, t); recs.append((k, rs_))
    ts = tag_state(t)
    if ts and ts[2] > 0.02: price_tag(c, ts[0], ts[1], ts[2], ts[3])
    draw_pie(c, t)
    ded_icon(c, t)
    px, py, prot, parms = penny_pos(t)
    gt = grow_t()
    pm = "panic" if t < 1.0 else "shock" if gt < t < gt + 1.2 else "worried" if F3["start"] <= t < pct_t() else "happy"
    coin_char(c, px, py - 210 * 0.38, 0.38, t, pm, (0.5, -0.3), parms, prot)
    if t < M1["start"]: em, ar = "worried", "idle"
    elif t < M1["start"] + 1.2: em, ar = "happy", "wave"
    elif t < pct_t(): em, ar = "happy", "point"
    elif t < gt: em, ar = "happy", "stop"
    else: em, ar = "happy", "up"
    cx, cy = coverage_pos(t)
    shield_char(c, cx, cy, 0.5, t, em, (-0.6, -0.3), ar)
    def labs(im):
        d = ImageDraw.Draw(im)
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k_, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 215 + k_ * 140
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k_ else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        rs = rec_ts(); pt = pct_t()
        if t < M1["start"] - 0.1: tag(im, "CALIFORNIA HEALTH INSURANCE", 540, 290, 44, (255, 194, 61))
        elif t < F2["start"] - 0.1: tag(im, "COPAY = A FIXED AMOUNT", 540, 290, 48, (255, 194, 61))
        elif t < rs[0]: tag(im, "SAME PRICE TAG?", 540, 290, 48, (255, 255, 255))
        elif t < pie_t(): tag(im, "SMALL BILL OR BIG BILL: SAME COPAY", 540, 290, 38, (46, 204, 113), (255, 255, 255))
        elif t < pt: tag(im, "AND COINSURANCE?", 540, 290, 48, (255, 255, 255))
        elif t < gt: tag(im, "COINSURANCE = A PERCENTAGE", 540, 290, 44, (61, 139, 253), (255, 255, 255))
        else: tag(im, "BIGGER BILL = BIGGER SLICE FOR YOU", 540, 290, 38, (231, 76, 60), (255, 255, 255))
        if ts and ts[2] > 0.15:
            f = _AF.setdefault(("tg", int(80 * ts[2])), ImageFont.truetype(ANT, max(8, int(80 * ts[2])))); tw = d.textlength("$20", font=f)
            d.text((ts[0] - 10 * ts[2] - tw / 2, ts[1] - 52 * ts[2]), "$20", font=f, fill=(20, 20, 20))
            if t < rs[0] + SLIDE and t > fixed_t(): tag(im, "COPAY", ts[0], ts[1] - 115 * ts[2], 28, (255, 255, 255))
        for k, (x_, y_, s_) in recs:
            f = mont(int(30 * s_ ** 0.6)); txt = ("SMALL BILL", "BIGGER BILL", "BIG BILL")[k]; tw = d.textlength(txt, font=f)
            d.text((x_ - tw / 2, y_ - 235 * s_), txt, font=f, fill=(20, 20, 20))
            if t > rs[k] + SLIDE + 0.3 and s_ > 0.8:
                f2 = mont(int(26 * s_ ** 0.5)); tw = d.textlength("PLAN PAYS THE REST", font=f2)
                d.text((x_ - tw / 2, y_ - 175 * s_), "PLAN PAYS THE REST", font=f2, fill=(30, 91, 184))
        ps = pie_state(t)
        if ps:
            x, y, r, sep, g = ps
            if sep > 0.3:
                am = math.pi * 1.1; lx, ly = x + math.cos(am) * (r * 0.62 + 70 * sep), y + math.sin(am) * (r * 0.62 + 70 * sep)
                f = _AF.setdefault(("pc", int(r * 0.4)), ImageFont.truetype(ANT, int(r * 0.4))); tw = d.textlength("20%", font=f)
                d.text((lx - tw / 2, ly - r * 0.27), "20%", font=f, fill=(20, 20, 20), stroke_width=4, stroke_fill=(255, 255, 255))
                tag(im, "YOU", x - r - 20, y + r * 0.55, 28, (255, 225, 120))
                tag(im, "PLAN", x + r * 0.45, y + r * 0.2, 30, (190, 215, 255))
            else:
                f = mont(36); tw = d.textlength("THE BILL", font=f); d.text((x + 30 - tw / 2, y + 40), "THE BILL", font=f, fill=(20, 20, 20))
        if ded_t() - 0.1 < t < gt - 0.1: tag(im, "USUALLY AFTER THE DEDUCTIBLE", 540, 395, 30, (255, 255, 255))
        if gt < t < gt + 1.3: hic_text(im, 560, 1010, int(100 * back(min(1, (t - gt) / 0.25))), 1.0, "BIGGER!", (231, 76, 60))
        if fixed_t() < t < fixed_t() + 1.0: hic_text(im, 300, 650, int(90 * back(min(1, (t - fixed_t()) / 0.25))), 1.0, "FIXED!", (255, 225, 77))
        tag(im, "COVERAGE", min(940, cx + 60), cy - 150, 28, (190, 215, 255))
        if t > 1.0: tag(im, "PENNY (YOUR $)", px + 40, py + 45, 24, (255, 225, 120))
    ops.append(labs)

# ---------------- scene 2: a Californian reads the plan summary ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFF4DC")[:3]); g.add_color_stop_rgb(1, *hexc("#FFE0B0")[:3]); c.set_source(g); c.paint()
    rrect(c, 640, 760, 340, 300, 16); fill_stroke(c, "#9ED8F5", 8)  # window: sunny day, palm tree
    ellipse(c, 900, 830, 40, 40); c.set_source_rgba(*hexc("#FFD23F")); c.fill()
    c.move_to(720, 1060); c.curve_to(730, 980, 745, 940, 740, 880); c.set_source_rgba(*hexc("#7A5230")); c.set_line_width(12); c.stroke()
    for j in range(5):
        a = -math.pi / 2 + (j - 2) * 0.6; c.move_to(740, 880); c.curve_to(740 + 50 * math.cos(a), 870 + 40 * math.sin(a), 740 + 80 * math.cos(a), 880 + 50 * math.sin(a) + 25, 740 + 95 * math.cos(a), 905 + 50 * math.sin(a))
        c.set_source_rgba(*hexc("#2E8B57")); c.set_line_width(12); c.stroke()
    c.move_to(810, 760); c.line_to(810, 1060); stroke(c, 8)
    c.rectangle(0, 1660, W, 260); c.set_source_rgba(*hexc("#B07A4F")); c.fill()  # table
    c.move_to(0, 1660); c.line_to(W, 1660); stroke(c, 7)
    hx, hy, s = 330, 1070, 1.3
    c.move_to(80, 1920); c.curve_to(80, 1450, 190, 1340, 330, 1330); c.curve_to(470, 1340, 580, 1450, 580, 1920); c.close_path(); fill_stroke(c, "#8E44AD", OWb)
    c.save(); c.translate(hx, hy); c.rotate(0.03 * math.sin(t * 3)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 140), "#C68E62", lw=6, hl=False)
    c.move_to(-132, -10); c.curve_to(-150, -190, 150, -190, 132, -10); c.curve_to(110, -110, -90, -120, -132, -10); c.close_path(); fill_stroke(c, "#1E1410", 6)
    for side in (-1, 1):
        ex = side * 48
        ellipse(c, ex, 0, 30, 34); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, ex + 12, 8, 15, 16); c.set_source_rgb(0.15, 0.1, 0.08); c.fill()
        ellipse(c, ex + 7, 2, 5, 5); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(ex - 26, -58); c.curve_to(ex - 10, -70, ex + 10, -70, ex + 26, -58); stroke(c, 6)
    ellipse(c, 0, 75, 26, 20 + 6 * abs(math.sin(t * 5))); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 5)
    c.restore()
    # the plan summary, rows light up one by one
    c.save(); c.translate(780, 1290); c.rotate(0.05 + 0.025 * math.sin(t * 2.5))
    rrect(c, -230, -300, 460, 600, 16); fill_stroke(c, "#FFFFFF", 8)
    r1 = ease((t - wtime("F4", "copay", 0.5) + 0.1) / 0.3); r2 = ease((t - wtimes("F4", "coinsurance")[-1] + 0.1) / 0.3)
    for k, (yy, on, col) in enumerate(((-90, r1, TAGC), (60, r2, PLANC))):
        rrect(c, -200, yy - 50, 400, 100, 16); c.set_source_rgba(*hexc(mixc("#EEF1F5", col, on))); c.fill_preserve(); stroke(c, 5)
    for k in range(3):
        c.move_to(-180, 170 + k * 40); c.line_to(150 - (70 if k == 2 else 0), 170 + k * 40); c.set_source_rgba(0.72, 0.76, 0.82); c.set_line_width(12); c.stroke()
    c.restore()
    limb(c, [(330 + 190, 1420), (330 + 280, 1480), (330 + 360, 1450)], 50, "#8E44AD", hand=True, hand_r=38, skin="#C68E62")
    def labs(im):
        tag(im, "CHECK YOUR PLAN SUMMARY", 540, 300, 44, (255, 194, 61))
        d = ImageDraw.Draw(im); f = mont(34); f2 = mont(30)
        d.text((780 - 140, 1290 - 255), "MY PLAN", font=f, fill=(20, 20, 20))
        d.text((780 - 175, 1290 - 112), "VISIT: COPAY $", font=f2, fill=(20, 20, 20))
        d.text((780 - 175, 1290 + 38), "SURGERY: %", font=f2, fill=(20, 20, 20))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF3D1" if who == "acid" else "#DCEBFF")); c.paint()
        if who == "acid": coin_char(c, ax, 575, rr / 200, t, "happy")
        else: shield_char(c, ax, 590, rr / 260, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: MONEY FIX ----------------
def cal_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -100, 220, 210, 24); fill_stroke(c, "#FFFFFF", 9)
    c.save(); rrect(c, -110, -100, 220, 70, 24); c.clip(); c.rectangle(-110, -100, 220, 70); c.set_source_rgba(*hexc("#E74C3C")); c.fill(); c.restore()
    c.move_to(-110, -30); c.line_to(110, -30); stroke(c, 6)
    c.restore()

def tag_icon(c, x, y, s, t):
    price_tag(c, x, y + 5 * math.sin(t * 4) * s, s * 0.95, -0.15)

def pie_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    a0, a1 = math.pi * 0.9, math.pi * 1.3
    c.move_to(0, 0); c.arc(0, 0, 105, a1, a0 + 2 * math.pi); c.close_path(); fill_stroke(c, PLANC, 8)
    o = 18 + 6 * math.sin(t * 5); am = math.pi * 1.1
    c.move_to(math.cos(am) * o, math.sin(am) * o); c.arc(math.cos(am) * o, math.sin(am) * o, 105, a0, a1); c.close_path(); fill_stroke(c, TAGC, 8)
    c.restore()

ICON_TXT = {}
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
    by = 1190 - bob
    ks = [wtime("M4", "know", 0.1), wtime("M4", "watch", 0.4), wtime("M4", "compare", 0.7)]
    shield_char(c, 370, by, 0.48, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    q = -1
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 800, by - 75
        if q == 0: tag_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: pie_icon(c, px, py, 0.95 * sc_, t)
        else: cal_icon(c, px, py, 0.95 * sc_, t)
        ICON_TXT["q"] = (q, px, py, sc_)
    hop_ = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    coin_char(c, 870, 1330 - hop_, 0.5, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        if q >= 0:
            txt = ("$", "%", "31")[q]; _, px, py, sc_ = ICON_TXT["q"]
            sz = max(8, int((80, 60, 90)[q] * sc_)); f = _AF.setdefault(("ic", q, sz), ImageFont.truetype(ANT, sz)); tw = d.textlength(txt, font=f)
            ox, oy = ((-15, -50), (-55, -60), (0, -5))[q]
            d.text((px + ox * sc_ - tw / 2, py + oy * sc_), txt, font=f, fill=(20, 20, 20))
        tx = "MONEY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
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
            f2 = mont(max(8, int(50 * b_))); msg = "FOLLOW SO YOU DON'T MISS IT"; tw = d.textlength(msg, font=f2)
            d.rounded_rectangle((540 - tw / 2 - 34, yb, 540 + tw / 2 + 34, yb + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
            d.text((540 - tw / 2, yb + 14), msg, font=f2, fill=(255, 255, 255))
        fc = mont(36); mc = "COMMENT A TOPIC FOR NEXT TIME!"; tw = d.textlength(mc, font=fc)
        d.rounded_rectangle((540 - tw / 2 - 28, 1690, 540 + tw / 2 + 28, 1770), radius=40, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
        d.text((540 - tw / 2, 1708), mc, font=fc, fill=(20, 20, 20))
        fs = mont(24); ms = "General info, not legal or financial advice. Details: CoveredCA.com"; tw = d.textlength(ms, font=fs)
        d.text((540 - tw / 2, 1800), ms, font=fs, fill=(60, 90, 80))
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
    add(ext("hop"), 0.55, 0.8, 0.35)                                  # Penny bounces in
    for r in rec_ts():
        add(ext("slide"), r, 0.5, 0.3)                                # each receipt slides in
        add(ext("hop"), r + SLIDE, 0.5, 0.25)                         # the $20 tag hops onto it
    add(ext("slide"), pie_t(), 0.6, 0.3)                              # the pie rolls in
    add(ext("squeeze"), pct_t(), 0.45, 0.35)                          # the 20% slice pops out
    add(ext("squeeze"), grow_t(), 0.6, 0.4)                           # the pie swells
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                      # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#DDEBFF")[:3]); g.add_color_stop_rgb(1, *hexc("#2F6FD0")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.25, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.15); c.fill()
    c.restore(); t = 99.0
    x, y, r = 290, 410, 230
    a0, a1 = math.pi * 0.9, math.pi * 1.3
    c.move_to(x, y); c.arc(x, y, r, a1, a0 + 2 * math.pi); c.close_path(); fill_stroke(c, PLANC, 10)
    am = math.pi * 1.1; ox, oy = math.cos(am) * 60, math.sin(am) * 60
    c.move_to(x + ox, y + oy); c.arc(x + ox, y + oy, r, a0, a1); c.close_path(); fill_stroke(c, TAGC, 10)
    price_tag(c, 330, 600, 0.9, -0.12)
    shield_char(c, 760, 570, 0.32, t, "happy", look=(-0.6, -0.3), arms="point")
    coin_char(c, 1110, 600, 0.38, t, "shock", look=(-1, -0.1), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(ANT, 90); d.text((x + ox - 150, y + oy - 120), "20%", font=f, fill=(20, 20, 20))
    f = ImageFont.truetype(ANT, 62); d.text((300 - 40, 600 - 42), "$20", font=f, fill=(20, 20, 20))
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
        while tw > 760: sz -= 6; f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f)
        x_ = 1250 - tw; y_ = 30 + k * 180
        d.text((x_ + 8, y_ + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x_, y_), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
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
    bt = "INSURANCE DRAMA"; bw = d.textlength(bt, font=f); d.rounded_rectangle((36, 150, 84 + bw, 202), radius=26, fill=(0, 0, 0)); d.text((60, 159), bt, font=f, fill=(255, 225, 77))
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


