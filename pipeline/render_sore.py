"""Organ Drama, self-drawn edition: 'Why do you get sore after a workout?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "so")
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

# ===== NEW EPISODE CODE: Why do you get sore after a workout? =====
def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

MUSC = "#F0706A"
MUSS = "#D9302E"
LACC = "#FFD93B"
FIBC = "#E8545A"

def muscle_body(cc):
    cc.move_to(-255, 0)
    cc.curve_to(-215, -150, 215, -150, 255, 0)
    cc.curve_to(215, 150, -215, 150, -255, 0); cc.close_path()

def muscle_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, sore=0.0, swell=0.0):
    """The Thigh Muscle: a glossy red muscle belly with white tendons. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.08 * swell), s * (1 + 0.1 * swell))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    col = mixc(MUSC, MUSS, sore)
    if arms == "wave": la, ra = (-400, 40 + sw), (420, -190 - abs(sw))
    elif arms == "up": la, ra = (-390, -220 + sw), (390, -220 - sw)
    elif arms == "flex": la, ra = (-330, -170 + sw * 0.3), (330, -170 - sw * 0.3)
    elif arms == "point": la, ra = (-400, 140 + sw), (430, -60)
    elif arms == "stop": la, ra = (-410, -130 + sw), (410, -140 - sw)
    else: la, ra = (-380, 220 + sw), (380, 210 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 110), (side * 80, 220), (side * 80, 300)], 26, col)
        for side in (-1, 1): ellipse(c, side * 88, 308, 42, 18); fill_stroke(c, col, OWb)
    for side in (-1, 1):  # white tendons
        rrect(c, side * 250 - 45, -34, 90, 68, 30); fill_stroke(c, "#FFF4EA", OWb)
    limb(c, [(-200, 40), (-290, 100), la], 26, col, hand=True, hand_r=26)
    limb(c, [(200, 40), (290, 100), ra], 26, col, hand=True, hand_r=26)
    if arms == "flex":
        for side in (-1, 1): ellipse(c, side * 300, -110, 40, 30); fill_stroke(c, col, 6)
    gloss(c, muscle_body, col, hl_pos=(0.22, 0.16))
    c.save(); muscle_body(c); c.clip()  # fibre striations
    c.set_source_rgba(*hexc(dark(col, 0.7))); c.set_line_width(5)
    for k in range(-4, 5):
        yy = k * 30; c.move_to(-250, yy * 0.4); c.curve_to(-120, yy, 120, yy, 250, yy * 0.4); c.stroke()
    c.restore()
    c.restore()
    hf_face(c, x, y - 10 * s, 0.82 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried") or sore > 0.5)
    if sore > 0.3:
        for k, (bx, by) in enumerate(((-230, -150), (240, -140))):
            bolt(c, x + bx * s, y + by * s + 6 * math.sin(t * 9 + k), 1.6 * s, min(1, sore))

def lacky_body(cc):
    cc.move_to(0, -200); cc.curve_to(40, -120, 125, -60, 125, 30)
    cc.arc(0, 30, 125, 0, math.pi)
    cc.curve_to(-125, -60, -40, -120, 0, -200); cc.close_path()

def lacky_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", rot=0.0):
    """Lacky the Lactic Acid: a small yellow droplet girl with a pink bow. Origin at her centre."""
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (24 if talk else 8)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if arms == "up": la, ra = (-230, -150 + sw), (230, -150 - sw)
    elif arms == "point": la, ra = (-220, 90 + sw), (250, -60)
    elif arms == "shrug": la, ra = (-230, -40 + sw * 0.3), (230, -40 - sw * 0.3)
    else: la, ra = (-210, 110 + sw), (210, 110 - sw)
    limb(c, [(-115, 50), (-160, 70), la], 15, LACC, hand=True, hand_r=17)
    limb(c, [(115, 50), (160, 70), ra], 15, LACC, hand=True, hand_r=17)
    for side in (-1, 1):
        limb(c, [(side * 45, 145), (side * 48, 170), (side * 50, 195)], 15, LACC)
        ellipse(c, side * 56, 202, 28, 13); fill_stroke(c, "#FF5FA2", 6)
    gloss(c, lacky_body, LACC, hl_pos=(0.24, 0.3))
    c.save(); c.translate(-50, -95); c.rotate(-0.4); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, 25 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def helper_cell(c, x, y, s, t, k, hammer=0.0):
    """Tiny repair-crew cell: white blob with a yellow hard hat."""
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 42, 38); fill_stroke(c, "#FFFFFF", 6)
    c.move_to(-40, -18); c.curve_to(-38, -62, 38, -62, 40, -18); c.close_path(); fill_stroke(c, "#FFC93C", 6)
    rrect(c, -48, -22, 96, 12, 5); fill_stroke(c, "#FFC93C", 5)
    for side in (-1, 1): ellipse(c, side * 13, 4, 5, 7); c.set_source_rgb(0, 0, 0); c.fill()
    c.arc(0, 14, 9, 0.2, math.pi - 0.2); stroke(c, 4)
    if hammer > 0:
        a = -0.9 + 0.9 * abs(math.sin(t * 10 + k))
        c.save(); c.translate(36, 6); c.rotate(a)
        c.move_to(0, 0); c.line_to(0, -44); stroke(c, 7)
        rrect(c, -16, -58, 32, 18, 5); fill_stroke(c, "#8A8A8A", 5); c.restore()
    c.restore()

# ---------------- scene 1: inside the thigh ----------------
FTOP = 720
FH = 80
FGAP = 12
NF = 5
VY = 640
LP = (760, 1290)
HOV = (210, 545)
TEARS = [(1, 300), (3, 640), (2, 880)]

def squat_t(): return LN["F1"]["start"]
def wash_t(): return wtime("M1", "wash", 0.4)
def rip_ts():
    ws = [w[1] for w in LN["M2"].get("words", []) if w[0].lower().strip(",.!?").startswith("rip")]
    if len(ws) >= 3: return ws[:3]
    s0 = LN["M2"]["start"] + LN["M2"]["dur"] * 0.75; return [s0, s0 + 0.35, s0 + 0.7]
def repair_t(): return wtime("M3", "repair", 0.15)
def swell_t(): return wtime("M3", "swell", 0.4)
def build_t(): return wtime("M3", "rebuild", 0.55)
SQREP = 1.3

def squat(t):
    e = LN["F1"]["start"] + LN["F1"]["dur"] + 0.2
    if t > e: return 0.0
    return 0.5 - 0.5 * math.cos(2 * math.pi * t / SQREP)
def tear_open(k, t):
    rt = rip_ts()[k]
    if t < rt: return 0.0
    return back(min(1, (t - rt) / 0.25)) * (1 - ease((t - build_t() - 0.3 - k * 0.2) / 0.8))
def swell(t): return ease((t - swell_t()) / 0.8)
def stronger(t): return ease((t - build_t()) / 1.0)
def lacky_pos(t):
    if t < 0.9: u = ease(t / 0.9); return lerp(-220, HOV[0], u), lerp(380, HOV[1], u) - 90 * math.sin(math.pi * u), 0.3 * (1 - u)
    return HOV[0] + 14 * math.sin(t * 1.3), HOV[1] + 12 * math.sin(t * 2.1), 0.04 * math.sin(t * 1.7)
def crew_pos(k, t):
    u = ease((t - repair_t() - k * 0.25) / 1.1)
    fi, tx = TEARS[k]; ty = FTOP + fi * (FH + FGAP) - 30
    return lerp(-90, tx, u), ty - 40 * abs(math.sin(u * math.pi * 3)) * (u < 1), u

def fiber(c, y, x0, x1, h, col, t, k):
    rrect(c, x0, y, x1 - x0, h, h / 2)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *hexc(light(col, 0.25))[:3]); g.add_color_stop_rgb(0.5, *hexc(col)[:3]); g.add_color_stop_rgb(1, *hexc(dark(col, 0.75))[:3])
    c.set_source(g); c.fill_preserve(); stroke(c, 6)
    c.save(); rrect(c, x0, y, x1 - x0, h, h / 2); c.clip()
    c.set_source_rgba(0.45, 0.05, 0.1, 0.35); c.set_line_width(3)
    for xx in range(int(x0) + 20, int(x1), 28):
        c.move_to(xx, y + 6); c.line_to(xx + 4, y + h - 6); c.stroke()
    ellipse(c, (x0 + x1) / 2 - 120, y + h * 0.28, 160, h * 0.1); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    c.restore()

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    rts = rip_ts(); wt, rp, swt, bt = wash_t(), repair_t(), swell_t(), build_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - wtime("M2", "tiny", 0.3)) / 1.5) - 0.05 * ease((t - rp) / 1.0)
    rip_sh = sum(pulse(t, r, 0.04, 0.35) for r in rts)
    sx, sy = shake(t, 10 * rip_sh + 4 * pulse(t, 0.05, 0.05, 0.5))
    c.translate(W / 2 + sx, H * 0.5 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, "#5E1A26", "#A33B4B")
    # blood vessel with flowing red blood cells
    rrect(c, -60, VY - 45, W + 120, 90, 45); fill_stroke(c, "#C2263C", 7)
    c.save(); rrect(c, -60, VY - 45, W + 120, 90, 45); c.clip()
    for k in range(9):
        bx = ((t * 260 + k * 140) % (W + 200)) - 100
        ellipse(c, bx, VY + 10 * math.sin(k * 1.7), 34, 22); fill_stroke(c, "#FF4D5E", 4)
        ellipse(c, bx, VY + 10 * math.sin(k * 1.7), 14, 8); c.set_source_rgba(0.6, 0.05, 0.12, 0.6); c.fill()
    c.restore()
    # muscle fibres: contract on each squat, swell during repair, end thicker
    sq = squat(t); sl = swell(t); stg = stronger(t)
    for k in range(NF):
        h = FH * (1 + 0.1 * sq + 0.14 * sl * (1 - stg) + 0.1 * stg)
        cy = FTOP + k * (FH + FGAP) + FH / 2
        half = 560 * (1 - 0.06 * sq)
        col = mixc(FIBC, "#FF3B3B", 0.7 * sl * (1 - stg))
        fiber(c, cy - h / 2, 540 - half, 540 + half, h, col, t, k)
    # tears
    for k, (fi, tx) in enumerate(TEARS):
        o = tear_open(k, t)
        if o <= 0.01: continue
        cy = FTOP + fi * (FH + FGAP) + FH / 2; hh = FH * (1 + 0.14 * sl) / 2 + 6; wd = 22 * o
        c.move_to(tx - wd, cy - hh)
        for j in range(1, 6): c.line_to(tx + (wd * 0.4 if j % 2 else -wd * 0.4) - (wd * 0.6 if j % 2 == 0 else 0), cy - hh + j * hh * 2 / 6)
        c.line_to(tx - wd * 0.3, cy + hh); c.line_to(tx + wd * 1.3, cy + hh)
        for j in range(5, 0, -1): c.line_to(tx + wd + (wd * 0.4 if j % 2 else -wd * 0.4), cy - hh + j * hh * 2 / 6)
        c.line_to(tx + wd, cy - hh); c.close_path(); fill_stroke(c, "#3A0A12", 5)
    # lactate dots: squeezed out by the squats, washed away by the blood at "wash"
    for k in range(10):
        t0 = 0.3 + k * 0.42; bx0 = 90 + (k * 233) % 900; by0 = FTOP + (k % NF) * (FH + FGAP) - 10
        if t < t0: continue
        a_ = ease((t - t0) / 0.3)
        u = ease((t - wt - k * 0.05) / 0.9)
        px = lerp(bx0, bx0 + 60, u); py = lerp(by0 - 18 * a_, VY, u)
        if u >= 1: px = bx0 + 60 + (t - wt - k * 0.05 - 0.9) * 700; py = VY
        if px < W + 60: wdrop(c, px, py, 15 * a_, 1.0, LACC)
    # repair crew
    if t > rp:
        for k in range(3):
            px, py, u = crew_pos(k, t); hm = 1.0 if u >= 1 and t < bt + 1.2 else 0.0
            if t > bt + 1.2: py -= 30 * abs(math.sin((t - bt) * 7 + k))
            helper_cell(c, px, py, 0.9, t, k, hm)
    if stg > 0:
        for k in range(5): sparkle(c, 140 + k * 200, FTOP - 20 + (k % 2) * 460, 26 * back(min(1, stg * 1.4)) * (0.7 + 0.3 * math.sin(t * 6 + k)))
    # the Muscle
    if t < M1["start"]: em, ar = ("happy", "flex")
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = "worried", "idle"
    elif t < F3["start"]: em, ar = ("panic", "stop") if t > rts[0] - 0.1 else ("worried", "point")
    elif t < M3["start"]: em, ar = "worried", "idle"
    else: em, ar = ("happy", "point") if t < swt else ("worried", "idle") if t < bt else ("happy", "flex")
    muscle_char(c, LP[0], LP[1] + 4 * math.sin(t * 2.4) - 18 * sq, 0.72, t, em, (-0.6, -0.6), ar, sore=0.6 * sl * (1 - 0.5 * stg), swell=sq * 0.5 + sl * (1 - stg))
    lm = "sass" if t < M1["start"] else "shock" if t < wt + 0.8 else "happy" if t < F2["start"] else "sass" if t < M2["start"] else "shock" if t < M3["start"] else "happy"
    if t < 1.2: lm = "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    lx, ly, lrot = lacky_pos(t)
    lacky_char(c, lx, ly - bob, 0.5, t, lm, (0.6, 0.6), "up" if t < M1["start"] else "shrug" if t < F2["start"] else "point" if t < M3["start"] else "idle", lrot)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 215 + k * 140
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < M1["start"] - 0.1: tag(im, "SQUAT DAY = HARD WORK", 540, 290, 48, (255, 217, 59))
        elif t < F2["start"] - 0.1: tag(im, "LACTIC ACID CLEARS IN ~1 HOUR", 540, 290, 44, (255, 217, 59))
        elif t < M2["start"] - 0.1: tag(im, "SORE 1-3 DAYS LATER?", 540, 290, 48, (255, 255, 255))
        elif t < F3["start"] - 0.1: tag(im, "TINY TEARS IN MUSCLE FIBERS", 540, 290, 44, (231, 76, 60), (255, 255, 255))
        elif t < M3["start"] - 0.1: tag(im, "IS THAT BAD?", 540, 290, 48, (255, 255, 255))
        else: tag(im, "REPAIR + SWELLING = THE ACHE", 540, 290, 44, (255, 225, 77))
        tag(im, "BLOOD VESSEL", 860, VY - 75, 28, (255, 160, 170))
        tag(im, "LACTIC ACID", lacky_pos(t)[0] + 30, lacky_pos(t)[1] - 125, 28, (255, 217, 59))
        tag(im, "MUSCLE FIBERS", 230, FTOP + NF * (FH + FGAP) + 22, 30, (255, 194, 176))
        if t > M1["start"] + 0.3: tag(im, "THIGH MUSCLE", LP[0], LP[1] - 150, 30, (240, 112, 106), (255, 255, 255))
        for r in rts:
            if r < t < r + 0.9: hic_text(im, TEARS[rts.index(r)][0] and TEARS[rts.index(r)][1], FTOP + TEARS[rts.index(r)][0] * (FH + FGAP) - 30, int(120 * back(min(1, (t - r) / 0.2))), 1.0, "RIP!", (255, 90, 80))
        if wt < t < wt + 1.3: hic_text(im, 700, 560, int(110 * back(min(1, (t - wt) / 0.25))), 1.0, "WHOOSH!", (255, 217, 59))
        if bt + 0.2 < t < bt + 1.6: hic_text(im, 540, 1010, int(120 * back(min(1, (t - bt - 0.2) / 0.25))), 1.0, "STRONGER!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: the stairs the day after ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFE6C7")[:3]); g.add_color_stop_rgb(1, *hexc("#F7B98B")[:3]); c.set_source(g); c.paint()
    # stairs rising to the right
    for k in range(7):
        x0 = -40 + k * 170; y0 = 1880 - k * 120
        c.rectangle(x0, y0, W + 200, 2000); fill_stroke(c, "#C98B5E" if k % 2 else "#D99A6C", OWb)
        c.rectangle(x0, y0, W + 200, 22); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    lift = 14 * abs(math.sin(t * 2.2))
    c.move_to(-20, 1192); c.line_to(780, 733); c.set_source_rgba(*hexc("#7F8C8D")); c.set_line_width(22); c.stroke()
    hx, hy, s = 470, 1010 - lift, 1.3
    # legs: one on a higher step
    limb(c, [(420, 1500 - lift), (400, 1640), (390, 1760)], 62, "#2C3E50")
    limb(c, [(560, 1500 - lift), (680, 1560), (660, 1640 - lift * 0.3)], 62, "#2C3E50")
    ellipse(c, 380, 1770, 56, 24); fill_stroke(c, "#FFFFFF", 6); ellipse(c, 680, 1650 - lift * 0.3, 56, 24); fill_stroke(c, "#FFFFFF", 6)
    # sore thigh glow
    for r_ in (110, 80):
        ellipse(c, 600, 1530 - lift, r_, r_ * 0.6); c.set_source_rgba(1, 0.2, 0.2, 0.22 + 0.12 * math.sin(t * 9)); c.fill()
    c.move_to(300, 1520 - lift); c.curve_to(300, 1330, 380, 1250, 470, 1240); c.curve_to(560, 1250, 640, 1330, 640, 1520 - lift); c.close_path(); fill_stroke(c, "#E74C3C", OWb)
    c.save(); c.translate(hx, hy); c.rotate(0.04 * math.sin(t * 4)); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 130), R.SKIN, lw=6, hl=False)
    c.move_to(-122, -40); c.curve_to(-120, -170, 120, -170, 122, -40); c.curve_to(60, -80, -60, -80, -122, -40); c.close_path(); fill_stroke(c, "#5A3A22", 6)
    rrect(c, -128, -78, 256, 34, 16); fill_stroke(c, "#3498DB", 6)  # sweatband
    for side in (-1, 1):
        c.move_to(side * 46 - 22, 14); c.curve_to(side * 46 - 8, 2, side * 46 + 8, 2, side * 46 + 22, 14); stroke(c, 6)
        c.move_to(side * 24, -14); c.line_to(side * 66, -2); stroke(c, 6)
        ellipse(c, side * 82, 44, 20, 11); c.set_source_rgba(1, 0.35, 0.45, 0.6); c.fill()
    c.move_to(-34, 78); c.curve_to(-14, 60, 14, 60, 34, 78); c.curve_to(14, 70, -14, 70, -34, 78); c.close_path(); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 5)
    ph = (t * 1.3) % 1; c.save(); c.translate(118, -30 + ph * 46)
    c.move_to(0, -18); c.curve_to(14, 2, 12, 14, 0, 14); c.curve_to(-12, 14, -14, 2, 0, -18); c.close_path()
    c.set_source_rgba(*hexc("#8FD3FF")); c.fill_preserve(); stroke(c, 4); c.restore()
    c.restore()
    limb(c, [(620, 1300), (700, 1420), (610, 1520 - lift)], 52, "#E74C3C", hand=True, hand_r=38, skin=R.SKIN)  # hand on sore thigh
    limb(c, [(320, 1300), (230, 1180), (240 + 6 * math.sin(t * 6), 1040)], 52, "#E74C3C", hand=True, hand_r=38, skin=R.SKIN)  # gripping the rail
    def labs(im):
        tag(im, "SORE 1-3 DAYS AFTER A NEW WORKOUT", 540, 300, 38, (255, 225, 77))
        hic_text(im, 800, 1180, int((96 + 5 * math.sin(t * 14)) * back(min(1, (t - st) / 0.35))), 1.0, "OUCH!", (255, 90, 80))
        tag(im, "SEVERE PAIN OR DARK PEE? SEE A DOCTOR", 540, 1385, 34, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7A2833" if who == "acid" else "#FFE3D6")); c.paint()
        if who == "acid": lacky_char(c, ax, 575, rr / 210, t, "happy")
        else: muscle_char(c, ax, 590, rr / 190, t, "worried", sore=0.7)
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def shoe(c, x, y, s, t):
    c.save(); c.translate(x + 30 * math.sin(t * 4), y - 20 * abs(math.sin(t * 4))); c.scale(s, s)
    c.move_to(-110, 40); c.line_to(-100, -50); c.curve_to(-60, -70, -20, -40, 0, -20); c.curve_to(40, -10, 110, 0, 115, 40); c.close_path(); fill_stroke(c, "#3498DB", 7)
    rrect(c, -118, 30, 240, 30, 14); fill_stroke(c, "#FFFFFF", 7)
    for k in range(3): c.move_to(-70 + k * 22, -40 + k * 8); c.line_to(-50 + k * 22, -30 + k * 8); stroke(c, 5)
    c.restore()

def bath(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1; c.move_to(-40 + k * 40, -40 - 110 * ph)
        for j in range(3): c.rel_curve_to(14, -8, -14, -12, 0, -20)
        c.set_source_rgba(0.6, 0.6, 0.65, 1 - ph); c.set_line_width(7); c.stroke()
    c.move_to(-120, -20); c.line_to(120, -20); c.curve_to(120, 60, 80, 90, 0, 90); c.curve_to(-80, 90, -120, 60, -120, -20); c.close_path(); fill_stroke(c, "#FFFFFF", 7)
    ellipse(c, 0, -20, 118, 14); c.set_source_rgba(*hexc("#7FD0F7")); c.fill_preserve(); stroke(c, 5)
    for side in (-1, 1): limb(c, [(side * 80, 85), (side * 85, 100), (side * 90, 115)], 10, "#B0B0B0")
    c.restore()

def steps_up(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        hh = 50 + k * 45; g_ = back(min(1, max(0, (t % 2.4) / 0.4 - k * 0.5)))
        rrect(c, -105 + k * 75, 80 - hh * g_, 60, hh * g_ + 1, 10); fill_stroke(c, ("#1ABC9C", "#F1C40F", "#E67E22")[k], 6)
    c.move_to(-100, 0); c.line_to(80, -110); stroke(c, 9); c.move_to(80, -110); c.line_to(40, -105); c.move_to(80, -110); c.line_to(72, -72); stroke(c, 9)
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
    by = 1290 - bob
    ks = [wtime("M4", "keep", 0.05), wtime("M4", "try", 0.3), wtime("M4", "build", 0.7)]
    muscle_char(c, 370, by, 0.56, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 700, by - 120
        if q == 0: shoe(c, px, py, 0.95 * sc_, t)
        elif q == 1: bath(c, px, py, 0.95 * sc_, t)
        else: steps_up(c, px, py, 0.95 * sc_, t - ks[2])
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    lacky_char(c, 870, 1330 - hop, 0.6, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 0.8, 0.25)                      # Lacky swoops in
    k = 0
    while (k + 0.5) * SQREP < LN["F1"]["start"] + LN["F1"]["dur"]:
        add(ext("squeeze"), k * SQREP + 0.3, 0.6, 0.12); k += 1   # fibres contract on each squat rep
    add(ext("slosh"), wash_t(), 1.6, 0.3)                    # lactate washed away by the blood
    for r in rip_ts(): add(ext("hop"), r - 0.02, 0.3, 0.4)    # fibres rip
    add(ext("climb"), repair_t(), 1.4, 0.18)                 # repair crew marches in
    add(ext("squeeze"), swell_t(), 0.8, 0.25)                # fibres swell
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)            # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFB199")[:3]); g.add_color_stop_rgb(1, *hexc("#7A1E2C")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    muscle_char(c, 360, 450, 0.85, t, "panic", look=(0.4, -0.2), arms="up", sore=0.9, swell=0.4)
    lacky_char(c, 1070, 560, 0.5, t, "sass", look=(-1, -0.1), arms="point")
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


