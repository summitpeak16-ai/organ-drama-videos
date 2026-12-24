"""Organ Drama, self-drawn edition: "Why do your eyes water when you yawn?" (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "yw")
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

# ===== NEW EPISODE CODE: Why do your eyes water when you yawn? =====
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

GLC = "#FFB3A3"
TEARC = "#7FD0F7"
SKINF = "#F2B48F"

def gland_body(cc):
    cc.save(); cc.scale(1.3, 0.78); fluff(cc, 0, 0, 200, 0, 12); cc.restore()

def gland_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, squish=0.0):
    """The Tear Gland: a glossy pink lobed blob. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.16 * squish), s * (1 - 0.22 * squish))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = mixc(GLC, "#FF7F7F", squish)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "point": la, ra = (-400, 140 + sw), (430, -60)
    elif arms == "stop": la, ra = (-410, -130 + sw), (410, -140 - sw)
    else: la, ra = (-380, 220 + sw), (380, 210 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 130), (side * 80, 230), (side * 80, 300)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 308, 42, 18); fill_stroke(c, col, OWb)
    limb(c, [(-220, 40), (-300, 100), la], 26, col, hand=True, hand_r=26)
    limb(c, [(220, 40), (300, 100), ra], 26, col, hand=True, hand_r=26)
    gloss(c, gland_body, col, hl_pos=(0.22, 0.16))
    c.set_source_rgba(*hexc(dark(col, 0.72))); c.set_line_width(6)  # lobule lines
    for fx, fy in ((-170, -60), (170, -60), (-120, -120), (120, -120)):
        c.move_to(fx - 26, fy); c.curve_to(fx - 8, fy - 22, fx + 8, fy + 22, fx + 26, fy); c.stroke()
    c.restore()
    hf_face(c, x, y + 10 * s, 0.82 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def drip_body(cc):
    cc.move_to(0, -200); cc.curve_to(40, -120, 125, -60, 125, 30)
    cc.arc(0, 30, 125, 0, math.pi)
    cc.curve_to(-125, -60, -40, -120, 0, -200); cc.close_path()

def drippy_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Drippy the Tear: a small sky-blue droplet girl with a pink bow. Origin at her centre."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    col = TEARC
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    elif arms == "shrug": la, ra = (-230, -40 + sw * 0.3), (230, -40 - sw * 0.3)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-115, 50), (-160, 70), la], 15, col, hand=True, hand_r=17)
    limb(c, [(115, 50), (160, 70), ra], 15, col, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 45, 145), (side * 48, 170), (side * 50, 195)], 15, col)
        ellipse(c, side * 56, 202, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, drip_body, col, hl_pos=(0.24, 0.3))
    c.save(); c.translate(-50, -95); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 25 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def inward_arrow(c, x0, y0, x1, y1, a=1.0):
    ang = math.atan2(y1 - y0, x1 - x0)
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(0, 0, 0, a); c.set_line_width(22); c.stroke()
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(1, 0.88, 0.3, a); c.set_line_width(12); c.stroke()
    c.save(); c.translate(x1, y1); c.rotate(ang); c.move_to(24, 0); c.line_to(-14, -22); c.line_to(-14, 22); c.close_path()
    c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(5); c.stroke(); c.restore()

# ---------------- scene 1: inside the face, around the eye ----------------
E = (540, 1010)
GL = (790, 615)
DUCT = [(745, 700), (720, 790)]
PUNCT = (275, 1000)
DRAIN = [(275, 1000), (235, 1090), (200, 1220), (185, 1340)]
HOV = (620, 800)

def yawn_t(): return wtime("M1", "yawn", 0.6)
def squish_t(): return wtime("M2", "squish", 0.5)
def slide_t(): return wtime("F3", "slide", 0.2)
def pinch_t(): return wtime("M3", "pinch", 0.4)
def spill_t(): return wtime("M3", "spill", 0.75)

def squeeze(t): return ease((t - yawn_t()) / 0.9)
def pinch(t): return ease((t - pinch_t()) / 0.35)
def lake(t): return ease((t - squish_t() - 0.3) / 2.0)

def almond(cc, sq, ox=0, oy=0):
    x0, x1, cy = 235, 860, E[1]
    tu, bu = 770 + 110 * sq, 1250 - 90 * sq
    cc.move_to(x0 + ox, cy + oy); cc.curve_to(330 + ox, tu + oy, 760 + ox, tu - 10 + oy, x1 + ox, cy - 30 + oy)
    cc.curve_to(770 + ox, bu + oy, 330 + ox, bu + 10 + oy, x0 + ox, cy + oy); cc.close_path()

def drippy_pos(t):
    st, pt, sp = slide_t(), pinch_t(), spill_t()
    if t < 1.0:
        u = ease(t / 1.0); return lerp(GL[0], HOV[0], u), lerp(GL[1], HOV[1], u) - 120 * math.sin(math.pi * u), 0.4 * (1 - u)
    if t < st: return HOV[0] + 14 * math.sin(t * 1.3), HOV[1] + 12 * math.sin(t * 2.1), 0.05 * math.sin(t * 1.7)
    if t < st + 1.3:
        u = ease((t - st) / 1.3); return lerp(HOV[0], 330, u), lerp(HOV[1], 905, u) - 70 * math.sin(math.pi * u), -0.5 * math.sin(math.pi * u)
    if t < sp:
        dx = 10 * math.sin(t * 50) * pulse(t, pt, 0.05, 0.4); return 330 + dx, 905 + 6 * math.sin(t * 3), 0.0
    u = ease((t - sp) / 1.0)
    return lerp(330, 440, u), lerp(905, 1330, u) - 60 * math.sin(math.pi * u * 0.6), 0.3 * math.sin(math.pi * u)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    yt, qt, st, pt, sp = yawn_t(), squish_t(), slide_t(), pinch_t(), spill_t()
    sq = squeeze(t); pq = pinch(t); lk = lake(t)
    z = 1.0 + (0.07 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * sq - 0.03 * ease((t - st) / 1.0)
    sx, sy = shake(t, 9 * pulse(t, qt, 0.04, 0.4) + 5 * pulse(t, yt, 0.05, 0.5) + 6 * pulse(t, pt, 0.04, 0.3))
    c.translate(W / 2 + sx, H * 0.5 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, "#A8574A", "#E09A7E")
    # face muscle ring (orbicularis), contracts when you yawn
    k = 1 - 0.07 * sq
    c.save(); c.translate(*E); c.scale(k, k)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ellipse(c, 0, -10, 440, 345); ellipse(c, 0, -10, 345, 262)
    c.set_source_rgba(*hexc(mixc("#D9534F", "#E8302B", sq), 0.9)); c.fill_preserve(); stroke(c, 6); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.set_source_rgba(0.45, 0.05, 0.08, 0.45); c.set_line_width(5)
    for j in range(40):
        a = j * 2 * math.pi / 40; c.move_to(352 * math.cos(a), -10 + 268 * math.sin(a)); c.line_to(433 * math.cos(a), -10 + 338 * math.sin(a)); c.stroke()
    c.restore()
    if sq > 0.05 and t < sp + 0.8:
        a_ = min(1, sq) * (0.7 + 0.3 * math.sin(t * 8)); d_ = 18 * math.sin(t * 8)
        for (x0, y0, x1, y1) in ((540, 560, 540, 640), (540, 1470, 540, 1385), (60, 1000, 130, 1000), (1020, 1000, 950, 1000)):
            inward_arrow(c, x0 + (x1 - x0) * d_ / 80, y0 + (y1 - y0) * d_ / 80, x1 + (x1 - x0) * d_ / 80, y1 + (y1 - y0) * d_ / 80, a_)
    # skin around the eye socket
    c.save(); ellipse(c, E[0], E[1] - 10, 345 * k, 262 * k); c.clip()
    g = cairo.RadialGradient(E[0], E[1], 50, E[0], E[1], 360); g.add_color_stop_rgb(0, *hexc(SKINF)[:3]); g.add_color_stop_rgb(1, *hexc(dark(SKINF, 0.85))[:3]); c.set_source(g); c.paint()
    c.restore()
    # tear drain tube (to the nose)
    w_ = lerp(40, 10, pq)
    c.move_to(*DRAIN[0]); c.curve_to(*DRAIN[1], *DRAIN[2], *DRAIN[3]); c.set_source_rgba(0, 0, 0); c.set_line_width(w_ + 14); c.stroke()
    c.move_to(*DRAIN[0]); c.curve_to(*DRAIN[1], *DRAIN[2], *DRAIN[3]); c.set_source_rgba(*hexc("#F8D3C2")); c.set_line_width(w_); c.stroke()
    if pq > 0.3:
        c.save(); c.translate(230, 1130); c.rotate(0.2); s_ = back(min(1, (t - pt) / 0.3)) * 1.0
        for a in (0.785, -0.785):
            c.save(); c.rotate(a); rrect(c, -48 * s_, -10, 96 * s_, 20, 9); fill_stroke(c, "#E74C3C", 5); c.restore()
        c.restore()
    # the eye
    c.save(); almond(c, sq); c.clip()
    g = cairo.RadialGradient(E[0] - 60, E[1] - 60, 30, E[0], E[1], 330); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.85, 0.82, 0.86); c.set_source(g); c.paint()
    c.set_source_rgba(0.9, 0.3, 0.35, 0.5); c.set_line_width(3)
    for j in range(5):
        yy = E[1] - 60 + j * 30; c.move_to(255, yy); c.curve_to(300, yy - 20, 330, yy + 15, 370, yy - 5); c.stroke()
        c.move_to(840, yy - 20); c.curve_to(790, yy - 40, 770, yy, 730, yy - 20); c.stroke()
    ix, iy = E[0] - 20 + 25 * math.sin(t * 0.7), E[1]
    ellipse(c, ix, iy, 135, 135); g = cairo.RadialGradient(ix, iy, 20, ix, iy, 135); g.add_color_stop_rgb(0, *hexc("#2E86C1")[:3]); g.add_color_stop_rgb(1, *hexc("#154360")[:3]); c.set_source(g); c.fill_preserve(); stroke(c, 6)
    c.set_source_rgba(0.6, 0.85, 1, 0.5); c.set_line_width(4)
    for j in range(16):
        a = j * math.pi / 8; c.move_to(ix + 70 * math.cos(a), iy + 70 * math.sin(a)); c.line_to(ix + 125 * math.cos(a), iy + 125 * math.sin(a)); c.stroke()
    ellipse(c, ix, iy, 62, 62); c.set_source_rgb(0.03, 0.03, 0.05); c.fill()
    ellipse(c, ix - 50, iy - 55, 34, 26); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    # tear film / lake along the lower lid
    if lk > 0:
        lvl = 1250 - 90 * sq - 18 - 110 * lk
        c.rectangle(0, lvl + 6 * math.sin(t * 4), W, 600); c.set_source_rgba(0.5, 0.82, 0.97, 0.65); c.fill()
        c.move_to(0, lvl + 6 * math.sin(t * 4)); c.line_to(W, lvl + 6 * math.sin(t * 4)); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(5); c.stroke()
    c.restore()
    # flowing tear drops from the gland duct over the eye
    if t > qt:
        for j in range(12):
            t0 = qt + j * 0.28; u = (t - t0) / 1.1
            if 0 < u < 1 and t < sp + 2:
                x_ = lerp(720, 520 + (j % 4) * 70, u); y_ = lerp(790, 1150 - 90 * sq, ease(u))
                wdrop(c, x_, y_, 18, 1.0, TEARC)
    almond(c, sq); stroke(c, 12)
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(9):  # lashes on the upper lid
        u = 0.12 + j * 0.095; x_ = lerp(300, 820, u); y_ = 800 + 110 * sq - 150 * math.sin(math.pi * u) * 0.28 + (60 if u < 0.2 or u > 0.85 else 0) * 0.5
        c.move_to(x_, y_); c.line_to(x_ + 10, y_ - 46); stroke(c, 8)
    c.restore()
    ellipse(c, PUNCT[0] + 18, PUNCT[1], 14, 10); c.set_source_rgba(0.2, 0.02, 0.05); c.fill()
    # overflow at "spill": drops fall over the lower lid down the cheek
    if t > sp:
        for j in range(14):
            t0 = sp + j * 0.17; u = (t - t0) / 0.9
            if 0 < u < 1:
                x_ = 420 + (j * 97) % 330; y_ = lerp(1170, 1420, u * u)
                wdrop(c, x_, y_, 20, 1.0, TEARC)
    # gland duct + the Tear Gland
    c.move_to(*DUCT[0]); c.line_to(*DUCT[1]); c.set_source_rgba(0, 0, 0); c.set_line_width(30); c.stroke()
    c.move_to(*DUCT[0]); c.line_to(*DUCT[1]); c.set_source_rgba(*hexc("#FFD3C9")); c.set_line_width(18); c.stroke()
    gsq = max(0.55 * sq, pulse(t, qt, 0.08, 0.6))
    if t < M1["start"]: em, ar = "happy", "wave"
    elif t < F2["start"]: em, ar = ("happy", "point") if t < yt else ("worried", "idle")
    elif t < M2["start"]: em, ar = "worried", "idle"
    elif t < F3["start"]: em, ar = ("panic", "stop") if t > qt - 0.15 else ("worried", "idle")
    elif t < M3["start"]: em, ar = "happy", "idle"
    else: em, ar = ("happy", "point") if t < pt else ("worried", "idle")
    gland_char(c, GL[0], GL[1] + 4 * math.sin(t * 2.4), 0.42, t, em, (-0.7, 0.5), ar, squish=gsq)
    lm = "happy" if t < 1.2 else "sass" if t < M1["start"] else "happy" if t < F2["start"] else "shock" if t < M2["start"] else "shock" if t < qt + 1.0 else "happy" if t < pt else "panic" if t < sp + 1.0 else "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    dx, dy, drot = drippy_pos(t)
    drippy_char(c, dx, dy - bob, 0.42, t, lm, (0.6, 0.3), "up" if t < M1["start"] or (sp < t < sp + 1.0) else "point" if F3["start"] < t < pt else "shrug" if F2["start"] < t < M2["start"] else "idle", drot)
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
        if t < M1["start"] - 0.1: tag(im, "A BIG YAWN IS COMING!", 540, 290, 48, (255, 217, 59))
        elif t < F2["start"] - 0.1: tag(im, "TEAR GLAND = YOUR TEAR MAKER", 540, 290, 44, (255, 217, 59))
        elif t < M2["start"] - 0.1: tag(im, "YAWN = FACE MUSCLES SQUEEZE", 540, 290, 44, (231, 76, 60), (255, 255, 255))
        elif t < F3["start"] - 0.1: tag(im, "SQUEEZED GLAND = EXTRA TEARS", 540, 290, 44, (127, 208, 247))
        elif t < M3["start"] - 0.1: tag(im, "TEARS USUALLY DRAIN INTO THE NOSE", 540, 290, 40, (255, 255, 255))
        else: tag(im, "DRAIN PINCHED = TEARS SPILL OVER", 540, 290, 42, (255, 225, 77))
        if t > M1["start"] + 0.2: tag(im, "TEAR GLAND", GL[0], GL[1] - 118, 30, (255, 179, 163))
        tag(im, "TEAR", dx, dy - 112, 26, (127, 208, 247))
        if t > yt: tag(im, "FACE MUSCLES", 880, 1360, 30, (231, 76, 60), (255, 255, 255))
        if t > F3["start"]: tag(im, "TEAR DRAIN", 170, 1190, 28, (255, 255, 255))
        if t > F3["start"]: tag(im, "TO THE NOSE", 200, 1390, 28, (248, 211, 194))
        if yt < t < yt + 1.4: hic_text(im, 740, 1330, int(110 * back(min(1, (t - yt) / 0.25))), 1.0, "YAAAWN!", (255, 225, 77))
        if qt < t < qt + 1.2: hic_text(im, 880, 520, int(110 * back(min(1, (t - qt) / 0.2))), 1.0, "SQUISH!", (255, 90, 120))
        if pt < t < pt + 1.0: hic_text(im, 470, 1290, int(90 * back(min(1, (t - pt) / 0.2))), 1.0, "BLOCKED!", (255, 90, 80))
        if sp < t < sp + 1.3: hic_text(im, 760, 1300, int(110 * back(min(1, (t - sp) / 0.25))), 1.0, "SPLASH!", (127, 208, 247))
    ops.append(labs)

# ---------------- scene 2: a real person yawning ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#2C3E70")[:3]); g.add_color_stop_rgb(1, *hexc("#6C7FB8")[:3]); c.set_source(g); c.paint()
    rrect(c, 690, 680, 300, 340, 20); fill_stroke(c, "#1B2647", OWb)  # window with moon
    c.arc(840, 820, 70, 0, 2 * math.pi); c.set_source_rgba(1, 0.93, 0.6); c.fill()
    c.arc(870, 800, 60, 0, 2 * math.pi); c.set_source_rgba(*hexc("#1B2647")); c.fill()
    c.move_to(840, 680); c.line_to(840, 1020); c.move_to(690, 850); c.line_to(990, 850); stroke(c, 8)
    yo = 0.5 + 0.5 * math.sin(min(1, (t - st) / 0.6) * math.pi / 2)  # mouth opens wide
    hx, hy, s = 480, 1060, 1.45
    # body + stretching arms
    c.move_to(220, 1920); c.curve_to(220, 1450, 330, 1340, 480, 1330); c.curve_to(630, 1340, 740, 1450, 740, 1920); c.close_path(); fill_stroke(c, "#8E44AD", OWb)
    for side in (-1, 1):
        wv = 10 * math.sin(t * 3 + side)
        limb(c, [(480 + side * 200, 1420), (480 + side * 290, 1150), (480 + side * 300 + wv, 860)], 52, "#8E44AD", hand=True, hand_r=40, skin=R.SKIN)
    c.save(); c.translate(hx, hy); c.rotate(-0.05 + 0.03 * math.sin(t * 2)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 125, 140), R.SKIN, lw=6, hl=False)
    c.move_to(-128, -40); c.curve_to(-125, -185, 125, -185, 128, -40); c.curve_to(60, -95, -60, -95, -128, -40); c.close_path(); fill_stroke(c, "#3B2A1E", 6)
    for side in (-1, 1):  # squeezed-shut eyes
        c.move_to(side * 48 - 26, -4); c.curve_to(side * 48 - 8, -18, side * 48 + 8, -18, side * 48 + 26, -4); stroke(c, 7)
        c.move_to(side * 26, -40); c.line_to(side * 70, -30); stroke(c, 6)
        for j in range(3):  # tears streaming
            ph = ((t - st) * 1.4 + j / 3) % 1
            x_ = side * (64 + 6 * j); y_ = 6 + ph * 120
            c.save(); c.scale(1 / s, 1 / s); wdrop(c, x_ * s, y_ * s, 13, 1 - ph * 0.6, TEARC); c.restore()
        ellipse(c, side * 86, 34, 20, 11); c.set_source_rgba(1, 0.35, 0.45, 0.6); c.fill()
    ellipse(c, 0, 72, 40 * (0.7 + 0.3 * yo), 50 * yo + 8); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 6)
    ellipse(c, 0, 72 + 30 * yo, 24, 12 * yo + 2); c.set_source_rgba(*hexc("#F2708A")); c.fill()
    c.restore()
    def labs(im):
        tag(im, "BIG YAWN = SQUEEZED TEAR GLANDS", 540, 300, 40, (127, 208, 247))
        hic_text(im, 790, 1230, int((96 + 5 * math.sin(t * 14)) * back(min(1, (t - st) / 0.35))), 1.0, "YAAAWN!", (255, 225, 77))
        tag(im, "WATERY EYES ALL THE TIME? SEE A DOCTOR", 540, 1385, 32, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#A8574A" if who == "acid" else "#FFE3D6")); c.paint()
        if who == "acid": drippy_char(c, ax, 575, rr / 210, t, "happy")
        else: gland_char(c, ax, 575, rr / 240, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def blink_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    op = 1 - abs(math.sin(t * 3.2)) ** 6
    c.move_to(-110, 0); c.curve_to(-50, -80 * op - 2, 50, -80 * op - 2, 110, 0); c.curve_to(50, 80 * op + 2, -50, 80 * op + 2, -110, 0); c.close_path(); fill_stroke(c, "#FFFFFF", 7)
    if op > 0.25:
        c.save(); c.move_to(-110, 0); c.curve_to(-50, -80 * op, 50, -80 * op, 110, 0); c.curve_to(50, 80 * op, -50, 80 * op, -110, 0); c.clip()
        ellipse(c, 0, 0, 48, 48); c.set_source_rgba(*hexc("#2E86C1")); c.fill(); ellipse(c, 0, 0, 22, 22); c.set_source_rgb(0, 0, 0); c.fill(); c.restore()
    for j in range(5):
        xx = -80 + j * 40; c.move_to(xx, -60 * op - 4); c.line_to(xx + 6, -60 * op - 34); stroke(c, 6)
    c.restore()

def tissue_icon(c, x, y, s, t):
    c.save(); c.translate(x + 14 * math.sin(t * 7), y - 10 * abs(math.sin(t * 7))); c.scale(s, s); c.rotate(-0.15)
    rrect(c, -95, -70, 190, 150, 24); fill_stroke(c, "#FFFFFF", 7)
    c.move_to(-60, -70); c.curve_to(-30, -120, 30, -40, 60, -110); stroke(c, 6)
    c.move_to(-70, 20); c.line_to(70, 20); c.set_source_rgba(0.7, 0.85, 0.95, 1); c.set_line_width(8); c.stroke()
    c.restore()
    c.save(); c.translate(x - 130, y - 60); c.rotate(0.3)
    c.move_to(-40, -40); c.line_to(40, 40); c.move_to(40, -40); c.line_to(-40, 40)
    c.set_source_rgb(0, 0, 0); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(*hexc("#E74C3C")); c.set_line_width(12); c.stroke(); c.restore()
    c.save(); c.translate(x - 130, y + 40); c.scale(s * 0.8, s * 0.8)
    for side in (-1,): pass
    c.restore()

def moon_icon(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, 90, 0, 2 * math.pi); c.set_source_rgba(*hexc("#FFE14D")); c.fill_preserve(); stroke(c, 7)
    c.arc(45, -30, 80, 0, 2 * math.pi); c.set_source_rgba(*hexc("#B3F0DA")); c.fill()
    c.restore()
    for j in range(3):
        ph = (t * 0.8 + j / 3) % 1
        hic_txt = None
        c.save(); c.translate(x + 80 + 40 * j + 20 * ph, y - 80 - 60 * j - 40 * ph); sc_ = (0.5 + 0.2 * j) * s
        c.move_to(-20 * sc_ * 2, -20 * sc_ * 2); c.line_to(20 * sc_ * 2, -20 * sc_ * 2); c.line_to(-20 * sc_ * 2, 20 * sc_ * 2); c.line_to(20 * sc_ * 2, 20 * sc_ * 2)
        c.set_source_rgba(0, 0, 0, 1 - ph); c.set_line_width(16 * sc_); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1 - ph); c.set_line_width(7 * sc_); c.stroke(); c.restore()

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
    ks = [wtime("M4", "blink", 0.25), wtime("M4", "dab", 0.45), wtime("M4", "get", 0.75)]
    gland_char(c, 370, by, 0.56, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 720, by - 150
        if q == 0: blink_icon(c, px, py, 0.95 * sc_, t)
        elif q == 1: tissue_icon(c, px, py, 0.95 * sc_, t)
        else: moon_icon(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    drippy_char(c, 870, 1330 - hop, 0.6, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 0.9, 0.25)            # Drippy pops out of the gland
    add(ext("squeeze"), yawn_t(), 0.9, 0.25)      # face muscle ring contracts
    add(ext("squeeze"), squish_t() - 0.02, 0.6, 0.35)  # gland squished
    add(ext("slosh"), squish_t() + 0.3, 1.4, 0.22)     # tears flow over the eye
    add(ext("slide"), slide_t(), 1.3, 0.3)        # Drippy slides to the drain
    add(ext("squeeze"), pinch_t(), 0.4, 0.3)      # drain pinched shut
    add(ext("slosh"), spill_t(), 1.4, 0.35)       # tears spill over the lid
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)  # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#9FE3FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1E4A7A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    gland_char(c, 360, 430, 0.75, t, "panic", look=(0.4, -0.2), arms="up", squish=0.6)
    for j, (x_, y_) in enumerate(((250, 560), (330, 610), (450, 580), (520, 640))): wdrop(c, x_, y_, 22, 1.0, TEARC)
    drippy_char(c, 1070, 560, 0.5, t, "shock", look=(-1, -0.1), arms="up")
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


