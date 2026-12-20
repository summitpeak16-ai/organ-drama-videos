"""Organ Drama, self-drawn edition: 'Why do eyes look red in photos?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "re")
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
EYEW = "#FFFFFF"
IRIS = "#3FA9F5"
FLASHC = "#FFE66B"
REDC = "#FF4A4A"

def eye_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, pupil=0.45, redpupil=0.0):
    """The Eye: a glossy white eyeball guy with a blue iris cap and red veins. Origin at his centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-340, 60 + sw), (360, -170 - abs(sw))
    elif arms == "up": la, ra = (-330, -200 + sw), (330, -200 - sw)
    elif arms == "point": la, ra = (-340, 150 + sw), (380, -40)
    elif arms == "cover": la, ra = (-120, -20 + 0.3 * sw), (130, -30 - 0.3 * sw)
    else: la, ra = (-330, 220 + sw), (330, 210 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 190), (side * 80, 290), (side * 80, 350)], 26, "#F2F2F2")
        for side in (-1, 1): ellipse(c, side * 88, 358, 42, 18); fill_stroke(c, "#3A3A55", OWb)
    limb(c, [(-180, 40), (-260, 110), la], 26, "#F2F2F2", hand=True, hand_r=26)
    limb(c, [(180, 40), (260, 110), ra], 26, "#F2F2F2", hand=True, hand_r=26)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 225, 225), "#F4F1F4", hl_pos=(0.26, 0.2))
    # little red veins at the sides
    c.set_source_rgba(*hexc("#E05A6A")); c.set_line_width(5)
    for side in (-1, 1):
        for k in range(3):
            a = side * (0.15 + 0.35 * k); x0 = side * 222 * math.cos(a * 0.3); y0 = 40 + 60 * (k - 1)
            c.move_to(side * 215, y0); c.curve_to(side * 185, y0 - 12, side * 170, y0 + 14, side * 145, y0 - 4); c.stroke()
            c.move_to(side * 185, y0 - 6); c.line_to(side * 168, y0 - 26); c.stroke()
    # iris cap on top
    ix, iy = look[0] * 14, -128 + look[1] * 8
    ellipse(c, ix, iy, 100, 66); c.set_source_rgba(*hexc(IRIS)); c.fill_preserve(); stroke(c, 7)
    for k in range(12):
        a = k * math.pi / 6; c.move_to(ix + 46 * math.cos(a), iy + 30 * math.sin(a)); c.line_to(ix + 88 * math.cos(a), iy + 58 * math.sin(a))
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4); c.stroke()
    pr = 20 + 50 * pupil
    if redpupil > 0.02:
        g = cairo.RadialGradient(ix, iy, 4, ix, iy, pr * 2.2); g.add_color_stop_rgba(0, 1, 0.2, 0.15, redpupil); g.add_color_stop_rgba(1, 1, 0.2, 0.15, 0)
        c.set_source(g); c.arc(ix, iy, pr * 2.2, 0, 2 * math.pi); c.fill()
    ellipse(c, ix, iy, pr, pr * 0.8); c.set_source_rgba(*hexc(mixc("#120A10", "#FF3030", redpupil))); c.fill()
    ellipse(c, ix - pr * 0.4, iy - pr * 0.35, pr * 0.28, pr * 0.22); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()
    hf_face(c, x, y + 45 * s, 0.92 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def star_path(cc, r, n=8, k=0.72, t=0.0):
    for j in range(2 * n + 1):
        a = -math.pi / 2 + j * math.pi / n; rr = r if j % 2 == 0 else r * k
        x, y = rr * math.cos(a), rr * math.sin(a)
        if j == 0: cc.move_to(x, y)
        else:
            am = a - math.pi / (2 * n); rm = (r + rr) / 2 * 1.02
            cc.curve_to(rm * math.cos(am - 0.05), rm * math.sin(am - 0.05), rm * math.cos(am + 0.05), rm * math.sin(am + 0.05), x, y)
    cc.close_path()

def flash_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", red=0.0, squash=0.0, rot=0.0):
    """Flashy the Camera Flash: a glowing yellow star girl with a pink bow. Turns red after bouncing. Origin at her centre."""
    col = mixc(FLASHC, REDC, red)
    g = cairo.RadialGradient(x, y, 10 * s, x, y, 260 * s); rr_, gg_, bb_, _ = hexc(col)
    g.add_color_stop_rgba(0, rr_, gg_, bb_, 0.55); g.add_color_stop_rgba(1, rr_, gg_, bb_, 0)
    c.set_source(g); c.arc(x, y, 260 * s, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.22 * squash), s * (1 - 0.22 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-190, -190 + sw), (190, -190 - sw)
    elif arms == "point": la, ra = (-190, 40 + sw), (220, -60)
    elif arms == "fly": la, ra = (-210, -60 + sw), (210, -80 - sw)
    else: la, ra = (-180, 70 + sw), (180, 60 - sw)
    limb(c, [(-100, 20), (-150, 40), la], 14, col, hand=True, hand_r=15)
    limb(c, [(100, 20), (150, 40), ra], 14, col, hand=True, hand_r=15)
    for side in (-1, 1): limb(c, [(side * 40, 110), (side * 46, 150), (side * 50, 180)], 14, col)
    gloss(c, lambda cc: star_path(cc, 140, 8, 0.74), col, hl_pos=(0.28, 0.25))
    c.save(); c.translate(70, -112); c.rotate(0.35); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -5 * s, 0.62 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()

def camera(c, x, y, s, t, fire=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -70, 220, 150, 26); fill_stroke(c, "#3A3A4A", 7)
    rrect(c, -70, -100, 70, 40, 10); fill_stroke(c, "#3A3A4A", 7)
    ellipse(c, 10, 8, 56, 56); fill_stroke(c, "#20202A", 7); ellipse(c, 10, 8, 34, 34); c.set_source_rgba(*hexc("#4A6FA5")); c.fill()
    ellipse(c, -2, -6, 10, 8); c.set_source_rgb(1, 1, 1); c.fill()
    rrect(c, 58, -58, 40, 26, 6); fill_stroke(c, mixc("#DDDDDD", "#FFFFFF", fire), 5)
    c.restore()
    if fire > 0.02:
        c.save(); c.translate(x + 78 * s, y - 45 * s); c.scale(s, s)
        star_path(c, 70 + 90 * fire, 10, 0.4); c.set_source_rgba(1, 1, 0.85, fire); c.fill(); c.restore()

# ---------------- scene 1: inside the eye ----------------
EX, EY, ER = 600, 880, 330
PUPX = 332
LENS = (378, 880)
RET = (868, 880)
CAM = (115, 905)
HOV = (175, 650)
PATH_IN = [HOV, (255, 800), (PUPX, 880), (LENS[0] + 10, 880), (RET[0], RET[1])]
PATH_OUT = [(RET[0], RET[1]), (LENS[0] + 10, 885), (PUPX, 885), (240, 790), (160, 655)]
EYEC = (870, 1320)

def pop_t(): return 0.8
def wide_t(): return wtime("M1", "wide", 0.8) - 0.4
def in_t(): return wtime("F2", "through", 0.3) - 0.25
def ret_t(): return wtime("M2", "retina", 0.3)
def blood_t(): return wtime("M2", "blood", 0.6)
def bounce_t(): return wtime("F3", "bounce", 0.15)
def shrink_t(): return wtime("M3", "shrink", 0.7) - 0.15

def pupil_h(t):
    h = lerp(62, 118, ease((t - wide_t()) / 0.5))
    return lerp(h, 34, ease((t - shrink_t()) / 1.3))

def dark_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#141833")[:3]); g.add_color_stop_rgb(1, *hexc("#3A2F5B")[:3])
    c.set_source(g); c.paint()
    for i in range(14):
        bx = (i * 271) % W; by = 120 + (i * 433) % 1700; r = 30 + (i * 37) % 50
        c.arc(bx + 12 * math.sin(t * 0.7 + i), by, r, 0, 2 * math.pi)
        cols = ((1, 0.8, 0.4), (0.6, 0.7, 1), (1, 0.5, 0.8)); c.set_source_rgba(*cols[i % 3], 0.1); c.fill()

def eyeball_xsec(c, t, glow, vp):
    ph = pupil_h(t)
    # optic nerve
    c.move_to(EX + ER - 20, EY + 40); c.curve_to(EX + ER + 60, EY + 50, EX + ER + 100, EY + 90, 1100, EY + 110)
    p_ = c.copy_path(); c.set_source_rgb(0, 0, 0); c.set_line_width(96); c.stroke(); c.append_path(p_); c.set_source_rgba(*hexc("#F2A0A8")); c.set_line_width(80); c.stroke()
    # sclera
    ellipse(c, EX, EY, ER, ER); c.set_source_rgba(*hexc("#FFF6F0")); c.fill_preserve(); stroke(c, 10)
    # retina band (red, full of blood vessels)
    rc = mixc("#C8323C", "#FF5A50", glow)
    c.arc(EX, EY, ER - 38, -1.95, 1.95); c.set_source_rgba(*hexc(rc)); c.set_line_width(48); c.stroke()
    if glow > 0.02:
        g = cairo.RadialGradient(RET[0], RET[1], 10, RET[0], RET[1], 260); g.add_color_stop_rgba(0, 1, 0.3, 0.25, 0.55 * glow); g.add_color_stop_rgba(1, 1, 0.3, 0.25, 0)
        c.set_source(g); c.arc(RET[0], RET[1], 260, 0, 2 * math.pi); c.fill()
    # blood vessels from the optic disc
    dx_, dy_ = EX + ER - 48, EY + 40
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, a in enumerate((-1.6, -1.1, -0.55, 0.35, 0.85, 1.4)):
        tx, ty = EX + (ER - 70) * math.cos(a), EY + (ER - 70) * math.sin(a)
        mx, my = lerp(dx_, tx, 0.5) - 30 * math.sin(a * 3), lerp(dy_, ty, 0.5)
        c.move_to(dx_, dy_); c.curve_to(mx, my, mx, my, tx, ty)
        c.set_source_rgba(*hexc(mixc("#8E1020", "#FF2030", vp))); c.set_line_width(9 + 5 * vp); c.stroke()
    ellipse(c, dx_, dy_, 26, 22); c.set_source_rgba(*hexc("#FFD9A0")); c.fill_preserve(); stroke(c, 5)
    # lens
    ellipse(c, LENS[0], LENS[1], 40, 122); c.set_source_rgba(0.85, 0.93, 1, 0.75); c.fill_preserve(); stroke(c, 7)
    # iris flaps around the pupil opening
    top = EY - 188; bot = EY + 188
    for (y0, y1) in ((top, EY - ph), (EY + ph, bot)):
        rrect(c, PUPX - 14, y0, 30, y1 - y0, 12); fill_stroke(c, IRIS, 7)
    # cornea dome
    c.move_to(PUPX - 4, EY - 186); c.curve_to(215, EY - 130, 215, EY + 130, PUPX - 4, EY + 186)
    c.set_source_rgba(0.8, 0.94, 1, 0.35); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(8); c.stroke()

def flash_state(t):
    pt, it, bt = pop_t(), in_t(), bounce_t()
    if t < pt:
        u = back(min(1, t / pt)); return lerp(CAM[0] + 70, HOV[0], u), lerp(CAM[1] - 50, HOV[1], u), 0.0, 0.0, "up", 0.15 * math.sin(t * 10)
    if t < it: return HOV[0], HOV[1] + 10 * math.sin(t * 3), 0.0, 0.0, "idle", 0
    if t < it + 1.6:
        x, y = along(PATH_IN, ease((t - it) / 1.6)); return x, y, 0.0, 0.0, "fly", 0.2 * math.sin(t * 7)
    if t < bt: return RET[0] - 10 + 6 * math.sin(t * 4), RET[1] + 8 * math.sin(t * 3), 0.0, 0.0, "idle", 0
    red = ease((t - bt) / 0.35)
    if t < bt + 0.2: return RET[0] - 10, RET[1], red, pulse(t, bt, 0.06, 0.2), "up", 0
    if t < bt + 1.6:
        x, y = along(PATH_OUT, ease((t - bt - 0.2) / 1.4)); return x, y, red, 0.0, "fly", 0.2 * math.sin(t * 7)
    return PATH_OUT[-1][0], PATH_OUT[-1][1] + 10 * math.sin(t * 3), red, 0.0, "point", 0

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    it, bt, st_ = in_t(), bounce_t(), shrink_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0)
    c.translate(W / 2, H * 0.5); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    dark_bg(c, t)
    glow = max(pulse(t, ret_t(), 0.15, 0.8), pulse(t, blood_t(), 0.15, 0.8), pulse(t, bt, 0.08, 1.0), 0.35 * ease((t - bt) / 0.3) * (1 - ease((t - bt - 2.0) / 0.6)))
    vp = pulse(t, blood_t(), 0.12, 1.2)
    eyeball_xsec(c, t, glow, vp)
    fx, fy, red, sq, fa, rot = flash_state(t)
    # light beams: yellow going in, red coming back out
    if it < t:
        u = min(1, (t - it) / 1.6); n = 24
        c.move_to(*PATH_IN[0])
        for k in range(1, n + 1): c.line_to(*along(PATH_IN, u * k / n))
        c.set_source_rgba(1, 0.95, 0.5, 0.55 * (1 - ease((t - bt - 1.4) / 0.6))); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if bt + 0.2 < t:
        u = min(1, (t - bt - 0.2) / 1.4); n = 24
        c.move_to(*PATH_OUT[0])
        for k in range(1, n + 1): c.line_to(*along(PATH_OUT, u * k / n))
        c.set_source_rgba(1, 0.25, 0.2, 0.7); c.set_line_width(22); c.stroke()
    camera(c, CAM[0], CAM[1], 0.62, t, max(pulse(t, 0.0, 0.05, 0.45), pulse(t, PATH_OUT and bt + 1.55, 0.05, 0.3) * 0.5))
    # the Eye, bottom right
    if t < M1["start"]: em, ar = "happy", "idle"
    elif t < F2["start"]: em, ar = "happy", "wave"
    elif t < M2["start"]: em, ar = "shock" if t < it + 1.6 else "happy", "idle"
    elif t < F3["start"]: em, ar = "happy", "point"
    elif t < M3["start"]: em, ar = "shock", "up"
    elif t < st_: em, ar = "worried", "point"
    else: em, ar = "panic", "cover"
    eye_char(c, EYEC[0], EYEC[1] + 5 * math.sin(t * 2.4), 0.42, t, em, (-0.7, -0.4), ar, pupil=lerp(0.3, 0.75, ease((t - wide_t()) / 0.5)) * (1 - 0.6 * ease((t - st_) / 1.3)))
    pm = "happy" if t < M1["start"] else "sass" if t < M2["start"] else "shock" if t < F3["start"] else "happy" if t < M3["start"] else "sass"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    flash_char(c, fx, fy - bob, 0.4, t, pm, (1, 0.0) if t < bt else (-1, 0), fa, red=red, squash=sq, rot=rot)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                while d.textlength(max((" ".join(words[:mid]), " ".join(words[mid:])), key=len), font=f) > 1000: sz -= 4; f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 145
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 90, 80) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < M1["start"] - 0.1: tag(im, "FLASH = SUPER FAST LIGHT", 540, 290, 46, (255, 230, 107))
        elif t < F2["start"] - 0.1: tag(im, "DARK ROOM = WIDE PUPIL", 540, 290, 48, (255, 255, 255))
        elif t < M2["start"] - 0.1: tag(im, "LIGHT GOES IN THE PUPIL", 540, 290, 48, (255, 230, 107))
        elif t < F3["start"] - 0.1: tag(im, "RETINA = FULL OF BLOOD", 540, 290, 48, (255, 120, 110))
        elif t < M3["start"] - 0.1: tag(im, "RED LIGHT BOUNCES BACK", 540, 290, 48, (231, 76, 60), (255, 255, 255))
        else: tag(im, "PUPIL TOO SLOW TO SHRINK", 540, 290, 46, (255, 255, 255))
        if t > M1["start"] + 0.3: tag(im, "PUPIL", PUPX - 30, EY + 262, 30, (255, 255, 255)); tag(im, "LENS", LENS[0] + 70, EY + 150, 26, (220, 235, 255))
        if t > M1["start"] + 0.3: tag(im, "EYE", EYEC[0] - 190, EYEC[1] - 80, 30, (255, 255, 255))
        if t > M2["start"]: tag(im, "RETINA", EX + 150, EY - 290, 30, (255, 150, 140))
        if t > blood_t() - 0.2: tag(im, "BLOOD VESSELS", EX + 60, EY + 250, 28, (255, 210, 200))
        if t > st_ + 0.3: hic_text(im, 470, 1300, 76, 1.0, "TOO SLOW!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: the real flash photo ----------------
def phone(c, x, y, s, t, fire):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.12)
    rrect(c, -80, -140, 160, 280, 26); fill_stroke(c, "#2D2D3A", 7)
    ellipse(c, -40, -100, 18, 18); fill_stroke(c, "#20202A", 5); ellipse(c, 0, -100, 12, 12); c.set_source_rgba(*hexc(mixc("#DDDDDD", "#FFFFFF", fire))); c.fill()
    c.restore()
    if fire > 0.02:
        c.save(); c.translate(x, y - 100 * s); star_path(c, 60 + 110 * fire, 10, 0.4); c.set_source_rgba(1, 1, 0.85, fire); c.fill(); c.restore()

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    dark_bg(c, t)
    # polaroid photo
    c.save(); c.translate(540, 1020); c.rotate(-0.04 + 0.01 * math.sin(t * 2))
    rrect(c, -300, -330, 600, 680, 18); fill_stroke(c, "#FFFFFF", 8)
    c.rectangle(-260, -290, 520, 520); c.set_source_rgba(*hexc("#2A2350")); c.fill()
    c.save(); c.rectangle(-260, -290, 520, 520); c.clip()
    c.move_to(-200, 240); c.curve_to(-190, 120, -100, 80, -30, 76); c.line_to(30, 76); c.curve_to(100, 80, 190, 120, 200, 240); c.close_path(); fill_stroke(c, "#E84393", 6)
    c.save(); c.translate(0, -60); c.scale(1.15, 1.15)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, "#F7A8A0", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    c.move_to(-126, -10); c.curve_to(-160, -160, -40, -190, 20, -170); c.curve_to(120, -160, 160, -90, 126, -10); c.curve_to(90, -80, -60, -110, -126, -10); c.close_path(); fill_stroke(c, "#6B3A1E", 6)
    glow = 0.7 + 0.3 * math.sin(t * 6)
    for side in (-1, 1):
        ex = side * 46
        ellipse(c, ex, 4, 28, 30); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, ex, 6, 16, 17); c.set_source_rgba(*hexc("#5B3A1A")); c.fill()
        g = cairo.RadialGradient(ex, 6, 2, ex, 6, 34); g.add_color_stop_rgba(0, 1, 0.15, 0.1, 1); g.add_color_stop_rgba(0.35, 1, 0.15, 0.1, 0.9); g.add_color_stop_rgba(1, 1, 0.15, 0.1, 0)
        c.set_source(g); c.arc(ex, 6, 34 * glow, 0, 2 * math.pi); c.fill()
        ellipse(c, ex - 4, 0, 4, 4); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(ex - 22, -42); c.curve_to(ex - 8, -50, ex + 8, -50, ex + 22, -42); stroke(c, 6)
    c.move_to(-34, 62); c.curve_to(-14, 84, 14, 84, 34, 62); stroke(c, 6)
    c.restore(); c.restore()
    c.restore()
    phone(c, 905, 1300 + 6 * math.sin(t * 3), 0.85, t, pulse(t, st + 0.05, 0.05, 0.45))
    def labs(im):
        tag(im, "FLASH PHOTO = RED EYES", 540, 300, 44, (255, 120, 110))
        szk = int(86 * back(min(1, max(0, (t - wtime("F4", "spooky", 0.6)) / 0.35))))
        if szk > 8: hic_text(im, 540, 1300, szk, 1.0, "SPOOKY!", (255, 90, 80))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#5B4B9A" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": flash_char(c, ax, 580, rr / 170, t, "happy")
        else: eye_char(c, ax, 560 + rr * 0.35, rr / 250, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def bulb(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(8):
        a = k * math.pi / 4 + 0.2 * math.sin(t * 3); c.move_to(110 * math.cos(a), -20 + 110 * math.sin(a)); c.line_to(150 * math.cos(a), -20 + 150 * math.sin(a))
    c.set_source_rgba(*hexc("#FFD24A")); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, 0, -30, 80, 84); fill_stroke(c, "#FFF3A0", 7)
    rrect(c, -36, 46, 72, 50, 10); fill_stroke(c, "#9AA0A8", 6)
    c.restore()

def look_past(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    camera(c, -60, 40, 0.55, t)
    c.move_to(-10, -90); c.curve_to(40, -150, 110, -140, 140, -80); stroke(c, 18); c.move_to(-10, -90); c.curve_to(40, -150, 110, -140, 140, -80); c.set_source_rgba(*hexc("#2ECC71")); c.set_line_width(10); c.stroke()
    c.move_to(118, -100); c.line_to(150, -70); c.line_to(156, -112); c.close_path(); fill_stroke(c, "#2ECC71", 6)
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
    ks = [wtime("M4", "turn", 0.05), wtime("M4", "use", 0.4), wtime("M4", "look", 0.75)]
    eye_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True, pupil=0.4)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 680, by - 90
        if q == 0: bulb(c, px, py, 0.85 * sc_, t)
        elif q == 1:
            camera(c, px, py, 1.0 * sc_, t, pulse((t - ks[1]) % 0.7, 0.0, 0.05, 0.3) * sc_)
        else: look_past(c, px, py, 1.0 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    flash_char(c, 860, 1400 - hop, 0.5, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.05, 0.7, 0.2)                     # Flashy pops out of the camera
    add(ext("hop"), pop_t() - 0.05, 0.4, 0.4)             # and lands in the air
    add(ext("squeeze"), wide_t(), 0.5, 0.25)              # pupil opens wide
    add(ext("slide"), in_t(), 1.6, 0.3)                   # flies through the pupil to the retina
    add(ext("hop"), bounce_t() - 0.05, 0.45, 0.5)         # bounces off the retina
    add(ext("slide"), bounce_t() + 0.2, 1.4, 0.3)         # shoots back out to the camera
    add(ext("squeeze"), shrink_t(), 1.0, 0.22)            # pupil shrinks, too late
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFD6C9")[:3]); g.add_color_stop_rgb(1, *hexc("#2A1F55")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    eye_char(c, 330, 420, 0.95, t, "panic", look=(0.2, 0.0), arms="up", pupil=0.8, redpupil=1.0)
    camera(c, 700, 580, 0.9, t, 0.0)
    flash_char(c, 120, 600, 0.45, t, "sass", look=(1, -0.1), arms="point", red=0.8)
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


