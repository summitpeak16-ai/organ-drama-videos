"""Organ Drama, self-drawn edition: 'Why do your ears ring after a concert?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "er")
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
INNER = "#FF9A86"
NOTEC = "#35D0C0"
HAIRC = "#FFD36B"

def rings(c, x, y, r, t, n=3, a=1.0, col=(1, 1, 1), lw=7, a0=-0.6, a1=0.6, both=False):
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1; rr = r * (0.55 + ph)
        for off in ((0, math.pi) if both else (0,)):
            c.new_sub_path(); c.arc(x, y, rr, a0 + off, a1 + off)
            c.set_source_rgba(*col, a * (1 - ph)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def cochlea_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False):
    """The Inner Ear: a coral snail-shell guy (cochlea) with canal loops on top. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-340, 60 + sw), (360, -170 - abs(sw))
    elif arms == "up": la, ra = (-330, -200 + sw), (330, -200 - sw)
    elif arms == "point": la, ra = (-340, 150 + sw), (380, -40)
    elif arms == "stop": la, ra = (-350, -120 + sw), (350, -130 - sw)
    else: la, ra = (-330, 220 + sw), (330, 210 - sw)
    # the three balance loops, like a little hairdo
    for lx, ly, rx, ry, rot in ((-150, -175, 66, 88, -0.5), (-60, -235, 60, 90, -0.1)):
        c.save(); c.translate(lx, ly); c.rotate(rot); ellipse(c, 0, 0, rx, ry); c.restore()
        p_ = c.copy_path(); c.set_source_rgb(0, 0, 0); c.set_line_width(46); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc(light(INNER, 0.2))); c.set_line_width(29); c.stroke()
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 180), (side * 80, 270), (side * 80, 340)], 26, INNER)
        for side in (-1, 1): ellipse(c, side * 88, 348, 42, 18); fill_stroke(c, INNER, OWb)
    limb(c, [(-180, 50), (-260, 110), la], 26, INNER, hand=True, hand_r=26)
    limb(c, [(180, 50), (260, 110), ra], 26, INNER, hand=True, hand_r=26)
    gloss(c, lambda cc: ellipse(cc, 110, -165, 135, 130), INNER, hl=False)
    gloss(c, lambda cc: ellipse(cc, 0, 30, 222, 190), INNER, hl_pos=(0.2, 0.24))
    # spiral on the shell
    for k in range(70):
        a = -1.2 + k * 0.21; r = 8 + k * 1.28; px, py = 112 + r * math.cos(a), -172 + r * math.sin(a) * 0.96
        if k == 0: c.move_to(px, py)
        else: c.line_to(px, py)
    c.set_source_rgba(*hexc(dark(INNER, 0.55))); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    hf_face(c, x, y + 30 * s, 0.98 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def note_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Boomy the Loud Music Note: a teal note girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-225, -260 + sw), (225, -240 - sw)
    elif arms == "point": la, ra = (-215, -40 + sw), (250, -150)
    elif arms == "stomp": la, ra = (-235, -190 + sw), (235, -190 - sw)
    else: la, ra = (-205, -40 + sw), (205, -40 - sw)
    # stem and flag
    def stem(cc):
        cc.move_to(92, -170); cc.line_to(92, -455); cc.line_to(126, -455)
        cc.curve_to(140, -390, 250, -370, 228, -235); cc.curve_to(205, -300, 160, -315, 126, -318); cc.line_to(126, -150); cc.close_path()
    gloss(c, stem, NOTEC, hl=False)
    limb(c, [(-110, -110), (-165, -90), la], 14, NOTEC, hand=True, hand_r=15)
    limb(c, [(115, -110), (165, -90), ra], 14, NOTEC, hand=True, hand_r=15)
    for side in (-1, 1): limb(c, [(side * 42, -20), (side * 46, 5), (side * 50, 22)], 14, NOTEC)
    def bp(cc): cc.save(); cc.translate(0, -115); cc.rotate(-0.12); ellipse(cc, 0, 0, 142, 112); cc.restore()
    gloss(c, bp, NOTEC, hl_pos=(0.2, 0.2))
    c.save(); c.translate(-62, -218); c.rotate(-0.3); c.scale(0.55, 0.55)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -120 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def speaker(c, x, y, s, t, beat=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -105, -170, 210, 340, 24); fill_stroke(c, "#3A3350", 8)
    for (cy, r) in ((-88, 46), (62, 80)):
        rr = r * (1 + 0.1 * beat); ellipse(c, 0, cy, rr, rr); fill_stroke(c, "#1F1B2E", 7)
        ellipse(c, 0, cy, rr * 0.66, rr * 0.66); c.set_source_rgba(*hexc("#8C7BC4")); c.fill()
        ellipse(c, 0, cy, rr * 0.3, rr * 0.3); c.set_source_rgba(*hexc("#FFE14D")); c.fill()
    c.restore()

def hair_cell(c, x, y, t, ang, tired, k):
    """One hair cell: a little golden guy with three bristles. (x, y) = foot on the membrane."""
    col = mixc(HAIRC, "#B9A7A0", tired); top = y - 96 + 10 * tired
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, cc in ((17, "#000000"), (8, mixc("#FFF3C4", "#D9CCC4", tired))):
        for j in (-1, 0, 1):
            L_ = 82 + 10 * (j == 0); a = ang + 0.1 * j + 0.05 * math.sin(t * 3 + k)
            x0 = x + j * 15
            c.move_to(x0, top + 6)
            c.curve_to(x0, top - L_ * 0.45, x0 + L_ * 0.5 * math.sin(a), top - L_ * 0.65 * max(0.35, math.cos(a * 0.6)), x0 + L_ * math.sin(a), top - L_ * math.cos(a) * 0.95)
            c.set_source_rgba(*hexc(cc)); c.set_line_width(lw); c.stroke()
    rrect(c, x - 31, top, 62, y - top + 14, 26); fill_stroke(c, col, 6)
    for side in (-1, 1):
        ex, ey = x + side * 12, top + 36
        if tired > 0.6:
            c.move_to(ex - 6, ey - 6); c.line_to(ex + 6, ey + 6); c.move_to(ex + 6, ey - 6); c.line_to(ex - 6, ey + 6); stroke(c, 4)
        else: ellipse(c, ex, ey, 5.5, 7); c.set_source_rgb(0, 0, 0); c.fill()
    if tired > 0.6: c.arc(x, top + 62, 8, math.pi, 2 * math.pi)
    else: c.arc(x, top + 50, 8, 0, math.pi)
    stroke(c, 4)

# ---------------- scene 1: inside the inner ear ----------------
FY = 1115
CX = [70 + 78 * k for k in range(13)]
SPK = (125, 690)
DRUM = 285
BR = (860, 640)
COC = (850, 1300)
HOVER = (400, 850)
HOPX = [400, 500, 610, 720, 830, 900]
TIPY = 935

def pop_t(): return 0.75
def hop_t(): return wtime("F2", "stomp", 0.55) - 0.15
HOPD = 0.4
def bend_t(): return wtime("M2", "bends", 0.35) - 0.05
def wear_t(): return wtime("M2", "wears", 0.8)
def sig_t(): return wtime("M3", "mixed", 0.15)
def ring_t(): return wtime("M3", "ring", 0.7) - 0.15

def note_state(t):
    pt, ht = pop_t(), hop_t()
    if t < pt: u = ease(t / pt); return lerp(SPK[0], HOVER[0], u), lerp(770, HOVER[1], u) - 60 * math.sin(math.pi * u), 0.0, 0.25 * math.sin(t * 12), "up"
    if t < ht: return HOVER[0], HOVER[1] + 10 * math.sin(t * 3), pulse(t, pt, 0.07, 0.25), 0.0, "idle"
    q = (t - ht) / HOPD; n = len(HOPX) - 1
    if q < n:
        i = int(q); f = q - i; y0 = HOVER[1] if i == 0 else TIPY
        return lerp(HOPX[i], HOPX[i + 1], f), lerp(y0, TIPY, f) - 120 * math.sin(math.pi * f), max(0, 1 - f * 5) if i else 0, 0.12 * math.sin(math.pi * 2 * f), "stomp"
    return HOPX[-1], TIPY + 20 * ease((t - wear_t()) / 0.5), max(0, 1 - (q - n) * 5), 0.0, "idle"

def cell_ang(i, t):
    x = CX[i]; ht = hop_t(); a = 0.10 * math.sin(t * 2.2 + i * 0.5)
    for k in range(1, len(HOPX)):  # each stomp knocks the nearby hairs flat for a moment
        d = abs(x - HOPX[k])
        if d < 110: a += (1 if x >= HOPX[k] else -1) * (1 - d / 160) * 1.1 * pulse(t, ht + k * HOPD - 0.04, 0.07, 0.45)
    bt = bend_t() + (x - 70) / 940 * 0.35  # the loud blast rolls across from left to right
    b = ease((t - bt) / 0.18)
    wob = 0.18 * math.sin(t * 24 + i) * b * (1 - ease((t - wear_t()) / 0.5))
    droop = ease((t - wear_t() - i * 0.03) / 0.5)
    return a * (1 - b) + b * lerp(1.15, 1.95, droop) + wob
def cell_tired(i, t): return ease((t - wear_t() - i * 0.03) / 0.6)

def nerve_path(): return [(70, FY + 62), (560, FY + 62), (985, FY + 62), (1025, 980), (1000, 800), (930, 700)]

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    bt, wt_, st_, rt = bend_t(), wear_t(), sig_t(), ring_t()
    blast = ease((t - bt + 0.05) / 0.12) * (1 - ease((t - wt_ - 0.1) / 0.5))
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0)
    sx, sy = shake(t, 9 * blast + 7 * pulse(t, 0.05, 0.05, 0.5))
    c.translate(W / 2 + sx, H * 0.5 + sy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t, top="#5A1F4E", bot="#A8446E")
    # the outside world on the left, closed off by the eardrum
    c.move_to(-60, 440); c.curve_to(120, 430, 260, 480, DRUM, 560); c.line_to(DRUM, 830); c.curve_to(250, 900, 100, 930, -60, 925); c.close_path()
    g = cairo.LinearGradient(0, 440, 0, 925); g.add_color_stop_rgb(0, *hexc("#2B2466")[:3]); g.add_color_stop_rgb(1, *hexc("#6A3FA0")[:3]); c.set_source(g); c.fill_preserve(); stroke(c, 10)
    beat = max(blast, 0.5 + 0.5 * math.sin(t * 12) if t < M1["start"] else 0.25 * (0.5 + 0.5 * math.sin(t * 8)))
    if t > wt_ + 0.6: beat = 0
    dw = 20 * math.sin(t * 40) * max(blast, pulse(t, 0.4, 0.05, 0.5)) + 5 * math.sin(t * 9) * beat
    c.move_to(DRUM, 556); c.curve_to(DRUM + 16 + dw, 630, DRUM + 16 + dw, 760, DRUM, 834); p_ = c.copy_path()
    c.set_source_rgb(0, 0, 0); c.set_line_width(34); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc("#FFD9C2")); c.set_line_width(19); c.stroke()
    speaker(c, SPK[0], SPK[1], 0.95 + 0.05 * beat, t, beat)
    if beat > 0.05: rings(c, SPK[0] + 20, SPK[1] + 30, 130, t * (1.6 if blast > 0.1 else 1), 3, 0.9 * min(1, beat + 0.2), (1, 0.88, 0.3), 9, -0.45, 0.45)
    if blast > 0.02:  # shock waves rolling over the hair cells
        for k in range(5):
            ph = ((t - bt) * 1.5 + k / 5) % 1; r = 80 + 820 * ph
            c.new_sub_path(); c.arc(DRUM, 830, r, -0.25, 0.42); c.set_source_rgba(1, 1, 1, 0.75 * blast * (1 - ph)); c.set_line_width(14); c.stroke()
    # nerve to the brain, under the membrane
    P = nerve_path()
    c.move_to(*P[0]); c.line_to(P[1][0], P[1][1]); c.line_to(940, FY + 62); c.curve_to(1040, FY + 55, 1040, 900, 1000, 800); c.curve_to(980, 740, 960, 720, BR[0] + 40, BR[1] + 40)
    p_ = c.copy_path(); c.set_source_rgb(0, 0, 0); c.set_line_width(36); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc("#FFE8A3")); c.set_line_width(21); c.stroke()
    # membrane the cells stand on
    rrect(c, -40, FY, 1080, 40, 18); fill_stroke(c, "#E8708E", 8)
    for i, x in enumerate(CX): hair_cell(c, x, FY + 8, t, cell_ang(i, t), cell_tired(i, t), i)
    # signals: neat and calm first, jumbled sparks after the damage
    if t > st_ - 0.2:
        for k in range(9):
            u = ((t - st_) * 0.75 + k / 9 + 0.03 * math.sin(k * 7)) % 1
            if (t - st_) * 0.75 + 0.2 < u: continue
            x, y = along(P, u); bolt(c, x + 9 * math.sin(t * 31 + k * 3), y + 13 * math.cos(t * 27 + k * 5), 0.85 + 0.35 * math.sin(t * 9 + k), 1.0)
    ringing = ease((t - rt) / 0.25)
    if ringing > 0.02: rings(c, BR[0], BR[1], 170, t * 1.3, 4, ringing, (1, 0.88, 0.3), 9, -0.7, 0.7, both=True)
    brain_char(c, BR[0], BR[1] + 4 * math.sin(t * 2), 0.42, t, "shock" if t > rt - 0.1 else "worried" if t > st_ else "happy", (0, 0.4), "up" if t > rt - 0.1 else "idle", shiver=0.6 * ringing)
    if t < M1["start"]: em, ar = "shock", "idle"
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = ("panic", "stop") if t > hop_t() else ("happy", "idle")
    elif t < F3["start"]: em, ar = "panic", "stop"
    elif t < M3["start"]: em, ar = "worried", "idle"
    else: em, ar = "worried", "point"
    cochlea_char(c, COC[0], COC[1] + 4 * math.sin(t * 2.4), 0.4, t, em, (-0.6, -0.5), ar)
    nx, ny, sq, rot, na = note_state(t)
    pm = "happy" if t < M2["start"] else "shock" if t < F3["start"] else "worried" if t < M3["start"] else "worried"
    if F1["start"] < t < 1.2: pm = "happy"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t) if not (hop_t() < t < hop_t() + 2) else 0
    if t > M3["start"]: na = "idle"
    note_char(c, nx, ny - bob, 0.46, t, pm, (0.5, 0.6 if t > hop_t() else 0), na, squash=sq, rot=rot)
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
        if t < M1["start"] - 0.1: tag(im, "LOUD MUSIC GOES IN", 540, 290, 48, (53, 208, 192))
        elif t < F2["start"] - 0.1: tag(im, "HAIR CELLS HELP YOU HEAR", 540, 290, 46, (255, 211, 107))
        elif t < M2["start"] - 0.1: tag(im, "SOUND BENDS THE HAIRS", 540, 290, 48, (255, 255, 255))
        elif t < F3["start"] - 0.1: tag(im, "TOO LOUD = BENT TOO HARD", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        elif t < M3["start"] - 0.1: tag(im, "WORN OUT HAIR CELLS", 540, 290, 48, (217, 204, 196))
        else: tag(im, "MIXED UP SIGNALS = RINGING", 540, 290, 44, (255, 225, 77))
        tag(im, "EARDRUM", DRUM + 25, 520, 26, (255, 217, 194))
        if t > M1["start"] + 0.3: tag(im, "INNER EAR", COC[0] - 215, COC[1] + 30, 30, (255, 170, 150))
        if t > wtime("M1", "hair", 0.7) - 0.2: tag(im, "HAIR CELLS", 170, FY + 125, 32, (255, 211, 107))
        if t > M3["start"]: tag(im, "NERVE", 470, FY + 125, 28, (255, 232, 163)); tag(im, "BRAIN", BR[0], BR[1] - 135, 30, (247, 163, 189))
        if bt < t < wt_: hic_text(im, 560, 700, int(130 * back(min(1, (t - bt) / 0.25))), 1.0, "BOOM!", (255, 90, 80))
        if t > rt: hic_text(im, 560, 700, int(100 * back(min(1, (t - rt) / 0.3))), 1.0, "EEEEE!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: back home after the concert ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st); gt = wtime("F4", "dead", 0.5)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#1D2458")[:3]); g.add_color_stop_rgb(1, *hexc("#5C4B9E")[:3]); c.set_source(g); c.paint()
    for i in range(18):
        x = (i * 263) % W; y = 330 + (i * 149) % 560; r = 4 + 3 * math.sin(t * 3 + i); ellipse(c, x, y, r, r); c.set_source_rgba(1, 1, 0.8, 0.8); c.fill()
    # pillow and bed
    rrect(c, 110, 900, 860, 520, 150); fill_stroke(c, "#EAF0FF", OWb)
    hx, hy, s = 540, 1030, 1.35
    c.move_to(250, 1500); c.curve_to(260, 1330, 380, 1265, 480, 1250); c.line_to(600, 1250); c.curve_to(700, 1265, 820, 1330, 830, 1500); c.close_path(); fill_stroke(c, "#E74C6F", OWb)
    c.move_to(-40, 1960); c.line_to(-40, 1450); c.curve_to(250, 1400, 830, 1400, 1120, 1450); c.line_to(1120, 1960); c.close_path(); fill_stroke(c, "#F4A940", OWb)
    rings(c, hx, hy, 270, t * 1.2, 4, 1.0, (1, 0.88, 0.3), 12, -0.6, 0.6, both=True)
    c.save(); c.translate(hx, hy); c.rotate(0.05 * math.sin(t * 6)); c.scale(s, s)
    c.move_to(-135, 20); c.curve_to(-180, -190, 180, -190, 135, 20); c.curve_to(165, 110, 150, 160, 120, 170); c.line_to(-120, 170); c.curve_to(-150, 160, -165, 110, -135, 20); c.close_path(); fill_stroke(c, "#4A2A6B", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 130), R.SKIN, lw=6, hl=False)
    c.move_to(-124, -4); c.curve_to(-136, -188, 136, -188, 124, -4); c.curve_to(90, -80, 20, -95, -20, -90); c.curve_to(-70, -85, -100, -60, -122, -10); c.close_path(); fill_stroke(c, "#4A2A6B", 6)
    for side in (-1, 1):
        ellipse(c, side * 46, 4, 27, 30); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        lx = 9 * math.sin(t * 5); ellipse(c, side * 46 + lx, 6, 12, 13); c.set_source_rgba(*hexc("#3A2116")); c.fill()
        c.move_to(side * 26, -50); c.line_to(side * 66, -38); stroke(c, 6)
        ellipse(c, side * 80, 48, 18, 10); c.set_source_rgba(1, 0.45, 0.55, 0.5); c.fill()
    c.move_to(-32, 82)
    for k in range(4): c.rel_curve_to(5, -12, 11, -12, 16, 0) if k % 2 == 0 else c.rel_curve_to(5, 12, 11, 12, 16, 0)
    stroke(c, 6)
    c.restore()
    for side in (-1, 1):  # hands over the ears
        limb(c, [(540 + side * 215, 1400), (540 + side * 330, 1230), (540 + side * 178, 1050 + 5 * math.sin(t * 6))], 58, "#E74C6F", hand=True, hand_r=44, skin=R.SKIN)
    def labs(im):
        if t < gt - 0.1: tag(im, "USUALLY FADES IN 1-2 DAYS", 540, 300, 46, (255, 225, 77))
        else: tag(im, "LOST HAIR CELLS = GONE FOR GOOD", 540, 300, 40, (231, 76, 60), (255, 255, 255))
        hic_text(im, 540, 700, int((92 + 5 * math.sin(t * 14)) * back(min(1, (t - st) / 0.35))), 1.0, "EEEEE!", (255, 225, 77))
        if t > gt + 0.2: tag(im, "STILL RINGING? SEE A DOCTOR", 540, 1365, 38, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": note_char(c, ax - 8, 560 + rr * 0.8, rr / 215, t, "worried")
        else: cochlea_char(c, ax, 560 + rr * 0.28, rr / 270, t, "worried")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def plugs(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-60, 60); c.curve_to(-60, 150, 60, 150, 60, 60); p_ = c.copy_path(); c.set_source_rgb(0, 0, 0); c.set_line_width(20); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc("#4AA3FF")); c.set_line_width(9); c.stroke()
    for side in (-1, 1):
        c.save(); c.translate(side * 60, 0); c.rotate(side * 0.12)
        c.move_to(-34, 60); c.line_to(-28, -40); c.curve_to(-26, -95, 26, -95, 28, -40); c.line_to(34, 60); c.close_path(); fill_stroke(c, "#FF8A2B", 7)
        ellipse(c, -9, -40, 6, 20); c.set_source_rgba(1, 1, 1, 0.6); c.fill(); c.restore()
    c.restore()

def stand_back(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    speaker(c, 100, 0, 0.6, t, 0.5 + 0.5 * math.sin(t * 12))
    off = 10 * math.sin(t * 6)
    c.move_to(20 - off, -16); c.line_to(-60 - off, -16); c.line_to(-60 - off, -48); c.line_to(-125 - off, 4); c.line_to(-60 - off, 56); c.line_to(-60 - off, 24); c.line_to(20 - off, 24); c.close_path(); fill_stroke(c, "#2ECC71", 7)
    c.restore()

def quiet(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 105, 105); fill_stroke(c, "#7FD0F7", 8)
    for side in (-1, 1): rrect(c, side * 34 - 17, -50, 34, 100, 10); fill_stroke(c, "#FFFFFF", 6)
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
    by = 1250 - bob
    ks = [wtime("M4", "wear", 0.05), wtime("M4", "stand", 0.3), wtime("M4", "take", 0.7)]
    cochlea_char(c, 370, by, 0.58, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 680, by - 90
        if q == 0: plugs(c, px, py, 0.95 * sc_, t)
        elif q == 1: stand_back(c, px, py, 0.95 * sc_, t)
        else: quiet(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    note_char(c, 860, 1500 - hop, 0.6, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 0.7, 0.25)                    # Boomy shoots out of the speaker
    add(ext("hop"), pop_t() - 0.05, 0.4, 0.4)             # pops through the eardrum
    for k in range(1, len(HOPX)): add(ext("hop"), hop_t() + k * HOPD - 0.05, 0.35, 0.45)  # stomps on the hair cells
    add(ext("slosh"), bend_t() - 0.05, 1.4, 0.35)         # the blast bends every hair
    add(ext("squeeze"), wear_t(), 0.8, 0.25)              # hair cells droop
    add(ext("climb"), sig_t(), 1.6, 0.15)                 # jumbled signals run up the nerve
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFB08A")[:3]); g.add_color_stop_rgb(1, *hexc("#5A1F6E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    rings(c, 330, 420, 330, 0.2, 4, 1.0, (1, 0.88, 0.3), 16, -0.6, 0.6, both=True)
    cochlea_char(c, 330, 420, 0.95, t, "panic", look=(0.2, 0.0), arms="up")
    speaker(c, 1130, 575, 0.8, t, 1.0); rings(c, 1110, 590, 160, 0.3, 3, 1.0, (1, 1, 1), 12, math.pi - 0.5, math.pi + 0.5)
    note_char(c, 780, 705, 0.62, t, "sass", look=(-1, -0.1), arms="point")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 90, 80), 170), (text2, (255, 225, 77), 150))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 50 + k * 200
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


