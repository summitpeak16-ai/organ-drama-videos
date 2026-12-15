"""Organ Drama, self-drawn edition: 'Why do you get hangry?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "bh")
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



# ---------------- characters ----------------
BRAIN = "#F7A3BD"
BRAIN_D = "#C9708A"
BLOODC = "#D93444"

def blend(h1, h2, u):
    a, b = hexc(h1), hexc(h2); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * (a[i] + (b[i] - a[i]) * u)) for i in range(3))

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

def cub(P, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; cc = 3 * (1 - u) * u * u; d = u ** 3
    return (a * P[0][0] + b * P[1][0] + cc * P[2][0] + d * P[3][0], a * P[0][1] + b * P[1][1] + cc * P[2][1] + d * P[3][1])

def tube_line(c, P, w, col, u0=0.0, u1=1.0, n=40, wfun=None):
    pts = [cub(P, u0 + (u1 - u0) * k / n) for k in range(n + 1)]
    for pass_, (lw, cl) in enumerate(((16, (0, 0, 0)), (0, hexc(col)[:3]))):
        for k in range(n):
            ww = wfun(u0 + (u1 - u0) * k / n) if wfun else w
            c.move_to(*pts[k]); c.line_to(*pts[k + 1]); c.set_line_width(ww + lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgb(*cl); c.stroke()

def rbc(c, x, y, r, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, 0.62)
    ellipse(c, 0, 0, r, r); c.set_source_rgba(*hexc("#F25563")); c.fill_preserve(); stroke(c, 4)
    ellipse(c, 0, 0, r * 0.45, r * 0.45); c.set_source_rgba(*hexc("#B8202F")); c.fill(); c.restore()

def cube(c, x, y, r, rot=0.0, a=1.0):
    """A small sugar cube."""
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -r, -r, 2 * r, 2 * r, r * 0.35); c.set_source_rgba(1, 0.97, 0.88, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke()
    for gx, gy in ((-0.4, -0.35), (0.35, -0.1), (-0.15, 0.4)):
        ellipse(c, gx * r, gy * r, r * 0.13, r * 0.13); c.set_source_rgba(0.95, 0.75, 0.45, a); c.fill()
    c.restore()

def hormone(c, x, y, r, t):
    """Stress hormone: a spiky orange ball with a bolt."""
    c.save(); c.translate(x, y); c.rotate(t * 3); c.move_to(r, 0)
    for k in range(1, 21):
        rr = r if k % 2 == 0 else r * 0.72; c.line_to(rr * math.cos(k * math.pi / 10), rr * math.sin(k * math.pi / 10))
    c.close_path(); fill_stroke(c, "#FF9A2E", 4); c.restore(); bolt(c, x, y, r / 42)

def sugar_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Sugar: a sparkly sugar-cube girl with a pink bow. Origin at her bottom centre."""
    col = "#FFF3DC"
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-195, -310 + sw), (195, -310 - sw)
    elif arms == "point": la, ra = (-235, -190 + sw), (200, -90)
    else: la, ra = (-200, -80 + sw), (200, -90 - sw)
    limb(c, [(-120, -140), (-160, -120), la], 15, "#FFE2B0", hand=True, hand_r=16)
    limb(c, [(120, -140), (160, -120), ra], 15, "#FFE2B0", hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 48, -20), (side * 50, 4), (side * 52, 24)], 15, "#FFE2B0")
    # 3D cube: top face, then the front
    c.move_to(-112, -232); c.line_to(-72, -282); c.line_to(142, -282); c.line_to(112, -232); c.close_path(); fill_stroke(c, "#FFFFFF", OWb)
    c.move_to(112, -232); c.line_to(142, -282); c.line_to(142, -55); c.line_to(112, -14); c.close_path(); fill_stroke(c, "#EBCB94", OWb)
    gloss(c, lambda cc: rrect(cc, -122, -240, 240, 234, 30), col, hl_pos=(0.2, 0.12))
    for gx, gy in ((-95, -60), (-70, -30), (92, -205), (95, -40), (60, -22), (-98, -130)):
        ellipse(c, gx, gy, 6, 6); c.set_source_rgba(*hexc("#EDBE78")); c.fill()
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(70 * s, -262 * s); c.rotate(0.2); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, -2 * s, -140 * s * (1 - 0.2 * squash), 0.8 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 165 * s * math.cos(a), y - 150 * s + 165 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

def apple(c, x, y, r):
    def ap(cc):
        cc.move_to(x, y - r * 0.65); cc.curve_to(x + r * 0.7, y - r * 1.2, x + r * 1.3, y - r * 0.1, x + r * 0.55, y + r * 0.85)
        cc.curve_to(x + r * 0.3, y + r * 1.05, x + r * 0.1, y + r * 0.9, x, y + r * 0.85)
        cc.curve_to(x - r * 0.1, y + r * 0.9, x - r * 0.3, y + r * 1.05, x - r * 0.55, y + r * 0.85)
        cc.curve_to(x - r * 1.3, y - r * 0.1, x - r * 0.7, y - r * 1.2, x, y - r * 0.65); cc.close_path()
    c.move_to(x, y - r * 0.6); c.curve_to(x, y - r, x + r * 0.1, y - r * 1.2, x + r * 0.2, y - r * 1.3); stroke(c, max(3, r * 0.14), (0.35, 0.2, 0.1))
    gloss(c, ap, "#E9413F", lw=6)
    c.move_to(x + r * 0.1, y - r); c.curve_to(x + r * 0.4, y - r * 1.5, x + r * 0.8, y - r * 1.3, x + r * 0.9, y - r * 1.1); c.curve_to(x + r * 0.6, y - r * 0.85, x + r * 0.3, y - r * 0.8, x + r * 0.1, y - r); c.close_path(); fill_stroke(c, "#5CC85A", 4)

def steam(c, x, y, d, t, a=1.0, s=1.0):
    for k in range(3):
        ph = (t * 1.3 + k / 3) % 1; r = (14 + 30 * ph) * s
        ellipse(c, x + d * 110 * ph * s, y - 40 * ph * s + 8 * math.sin(k * 2 + t * 5), r, r * 0.8); c.set_source_rgba(1, 1, 1, 0.85 * a * (1 - ph)); c.fill()

# ---------------- timings ----------------
def drop_t(): return 0.45
def low_t(): return wtime("M1", "low", 0.85)
def alarm_t(): return wtime("M2", "alarm", 0.12)
def rush_t(): return wtime("M2", "rush", 0.4)
def liver_t(): return wtime("M2", "liver", 0.65)
def release_t(): return wtime("M2", "release", 0.75)
def snap_t(): return wtime("M3", "snap", 0.9)

BX, BY, BS = 385, 690, 0.8
VY = 985
LVR, GLD = (800, 1245), (205, 1260)
FLOW_S = [(LVR[0], 1180), (LVR[0], VY + 45), (LVR[0] - 45, VY + 8), (BX + 45, VY - 8), (BX, VY - 45), (BX, 840)]   # liver -> brain
FLOW_H = [(GLD[0] + 10, 1180), (GLD[0] + 10, VY + 25), (GLD[0] + 55, VY - 8), (LVR[0] - 45, VY + 8), (LVR[0], VY + 45), (LVR[0], 1180)]  # gland -> liver
FLOW_B = [(GLD[0] + 10, 1180), (GLD[0] + 10, VY + 25), (GLD[0] + 55, VY - 12), (BX - 45, VY - 12), (BX - 8, VY - 45), (BX - 8, 840)]  # gland -> brain

def along(P, u):
    """Point at fraction u of a poly-line."""
    d = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L_ = max(0, min(1, u)) * sum(d)
    for k, s_ in enumerate(d):
        if L_ <= s_ or k == len(d) - 1: v = min(1, L_ / s_); return lerp(P[k][0], P[k + 1][0], v), lerp(P[k][1], P[k + 1][1], v)
        L_ -= s_

def liver(c, x, y, s, t, sq, fill):
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.1 * sq), s * (1 - 0.14 * sq))
    def lp_(cc):
        cc.move_to(-225, -40); cc.curve_to(-215, -125, -60, -125, 40, -105); cc.curve_to(130, -100, 225, -75, 235, -20)
        cc.curve_to(225, 25, 110, 40, 50, 75); cc.curve_to(-20, 125, -150, 140, -200, 80); cc.curve_to(-232, 45, -232, 0, -225, -40); cc.close_path()
    gloss(c, lp_, "#B5503C", hl_pos=(0.2, 0.2))
    c.move_to(45, -100); c.curve_to(25, -40, 30, 10, 50, 70); stroke(c, 6, (0.4, 0.13, 0.1))
    # pantry window full of stored sugar
    for k in range(8):
        if k < fill * 8 + 0.01: cube(c, -160 + (k % 4) * 46, 60 - (k // 4) * 44 - 10, 18, 0.1 * math.sin(k * 3))
    for ex in (95, 145):  # sleepy little face
        ellipse(c, ex, -45, 11, 13 if R.blink(t, 5) >= 0.5 else 2); c.set_source_rgb(0.1, 0.03, 0.02); c.fill()
    c.move_to(108, -22); c.curve_to(114, -12, 126, -12, 132, -22); stroke(c, 5)
    c.restore()

def gland(c, x, y, t, act):
    """Adrenal gland: a yellow cap sitting on a kidney."""
    k = 1 + 0.06 * act * math.sin(t * 22)
    c.save(); c.translate(x, y); c.scale(k, k)
    def kd(cc): cc.move_to(-85, 20); cc.curve_to(-90, -50, 80, -60, 85, 20); cc.curve_to(95, 110, 55, 118, 0, 114); cc.curve_to(-60, 118, -100, 95, -58, 62); cc.curve_to(-40, 45, -62, 30, -85, 20); cc.close_path()
    gloss(c, kd, "#C9566A", hl=False)
    def gp(cc): cc.move_to(-85, -8); cc.curve_to(-60, -50, -30, -85, 5, -100); cc.curve_to(40, -80, 65, -50, 88, -8); cc.curve_to(40, -38, -35, -38, -85, -8); cc.close_path()
    gloss(c, gp, "#FFC23D", hl=False)
    c.restore()

def gauge(c, x, y, w, h, lev, t):
    rrect(c, x - w / 2, y, w, h, w / 2); fill_stroke(c, "#3A1526", OWb)
    c.save(); rrect(c, x - w / 2 + 8, y + 8, w - 16, h - 16, w / 2 - 8); c.clip()
    col = blend("#F0433A", "#6FD36A", (lev - 0.2) / 0.4); lv = y + h - 8 - (h - 16) * lev
    c.rectangle(x - w, lv + 3 * math.sin(t * 6), 2 * w, h); c.set_source_rgba(*hexc(col)); c.fill()
    c.rectangle(x - w / 2 + 16, y, 10, h); c.set_source_rgba(1, 1, 1, 0.3); c.fill(); c.restore()
    for k in range(1, 4): c.move_to(x + w / 2 - 24, y + h * k / 4); c.line_to(x + w / 2, y + h * k / 4); stroke(c, 5, (1, 1, 1))

def siren(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    a = t * 7
    for d in (0, math.pi):
        c.move_to(0, -30); c.arc(0, -30, 210, a + d - 0.28, a + d + 0.28); c.close_path(); c.set_source_rgba(1, 0.35, 0.25, 0.4); c.fill()
    c.move_to(-42, 0); c.line_to(-42, -30); c.curve_to(-42, -85, 42, -85, 42, -30); c.line_to(42, 0); c.close_path(); fill_stroke(c, "#FF4B3E" if math.sin(t * 14) > 0 else "#FF9A8F", 7)
    rrect(c, -56, -6, 112, 24, 8); fill_stroke(c, "#5A6B7C", 7); c.restore()

# ---------------- scene 1: inside the body ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    lo, al, ru, li, re_, sn = low_t(), alarm_t(), rush_t(), liver_t(), release_t(), snap_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0)
    k3 = ease((t - M3["start"]) / 1.2); z += 0.16 * k3
    cx_, cy_ = lerp(W / 2, 330, k3), lerp(H * 0.45, 640, k3)
    c.translate(cx_, cy_); c.scale(z, z); c.translate(-cx_, -cy_)
    tissue_bg(c, t, top="#4A1C40", bot="#A24A5C")
    # blood vessels: one big pipe, with branches to the Brain, the liver and the gland
    P = [(-80, VY + 10), (300, VY - 25), (760, VY + 25), (W + 120, VY - 10)]
    br_ = [[(BX, 830), (BX, 870), (BX, 920), (BX, VY)], [(LVR[0], VY), (LVR[0], 1050), (LVR[0], 1120), (LVR[0], 1180)], [(GLD[0] + 10, VY), (GLD[0] + 10, 1050), (GLD[0] + 10, 1120), (GLD[0] + 10, 1180)]]
    for lw, cl in ((1, (0, 0, 0)), (0, hexc(BLOODC)[:3])):
        for Q, w in [(P, 130)] + [(b, 74) for b in br_]:
            c.move_to(*Q[0]); c.curve_to(*Q[1], *Q[2], *Q[3]); c.set_line_width(w + 17 * lw); c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_source_rgb(*cl); c.stroke()
    c.move_to(P[0][0], P[0][1] - 40); c.curve_to(P[1][0], P[1][1] - 40, P[2][0], P[2][1] - 40, P[3][0], P[3][1] - 40); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(10); c.stroke()
    for k in range(8):
        x, y = cub(P, (0.09 * t + k / 8) % 1); rbc(c, x, y + 24 * math.sin(k * 2.4), 25, 0.4 * math.sin(t * 2 + k))
    # the last few sugars get used up by the Brain
    for k in range(3):
        u = ease((t - 0.1 - 0.75 * k) / 1.1)
        if u < 1: x, y = cub([(620 + 130 * k, VY), (520, VY), (BX, VY), (BX, 840)], u); cube(c, x, y, 21 * (1 - 0.4 * u), t * 2 + k)
    # alarm: bolts from the Brain down to the gland
    if al < t < re_:
        for k in range(3):
            u = ((t - al) * 1.6 + k / 3) % 1; bolt(c, lerp(BX - 190, GLD[0] - 70, u), lerp(BY + 160, 1170, u), 0.95, a=math.sin(math.pi * u))
    # stress hormones rush through the blood to the liver, later up to the Brain as well
    if ru - 0.1 < t < re_ + 1.5:
        for k in range(5):
            u = (t - ru + 0.1) * 0.95 - k * 0.2
            if 0 < u < 1: x, y = along(FLOW_H, u); hormone(c, x, y, 28, t + k)
    if t > F3["start"]:
        for k in range(5):
            u = ((t - F3["start"]) * 0.5 + k / 5) % 1
            x, y = along(FLOW_B, u); hormone(c, x, y, 24, t + k)
    # stored sugar pours out of the liver and up to the Brain
    if t > re_:
        for k in range(8):
            u = (t - re_) * 0.55 - k * 0.125
            if t > re_ + 1.9: u = u % 1
            if 0 < u < 1: x, y = along(FLOW_S, u); cube(c, x, y, 23, t * 2 + k)
    gland(c, GLD[0], GLD[1], t, 1.0 if al < t < re_ + 0.6 else 0.0)
    liver(c, LVR[0], LVR[1], 0.95, t, pulse(t, li, 0.15, 0.5) + 0.5 * pulse(t, re_ + 0.3, 0.15, 0.5), 1.0 - 0.6 * ease((t - re_) / 2.0))
    # the Brain
    mad = ease((t - F3["start"] - 0.5) / 0.6)
    low = ease((t - M1["start"] - 0.6) / 1.0) * (1 - ease((t - re_ - 1) / 0.8))
    em = "happy" if t < M1["start"] + 0.9 else "worried" if t < M2["start"] else "panic" if t < re_ + 0.3 else "happy" if t < F3["start"] + 0.4 else "angry"
    arms = "wave" if M1["start"] < t < M1["start"] + 1.0 else "up" if al - 0.1 < t < al + 1.1 or t > sn - 0.2 else "point" if li - 0.2 < t < re_ + 0.6 else "idle"
    look = (0.6, 0.7) if t < M3["start"] else (0.2, 0.2)
    bx_ = BX; by_ = BY + 14 * low + 5 * math.sin(t * 2.4)
    shk = 0.35 * mad + 0.9 * pulse(t, sn - 0.1, 0.1, 0.6)
    if al - 0.1 < t < re_ + 0.2: siren(c, BX, BY - 160, 0.8 * back((t - al + 0.1) / 0.25), t)
    brain_char(c, bx_, by_, BS, t, em, look, arms, shiver=shk, hot=mad)
    if mad > 0.2:
        steam(c, bx_ - 230 * BS, by_ - 130 * BS, -1, t, mad); steam(c, bx_ + 230 * BS, by_ - 130 * BS, 1, t + 0.4, mad)
    # sugar gauge
    lev = 0.62 - 0.14 * ease(t / 3.0) - 0.34 * ease((t - lo + 0.4) / 0.8) + 0.52 * ease((t - re_ - 0.5) / 2.0)
    if t > 2.6: gauge(c, 975, 400, 92, 330, lev, t)
    # Sugar hops onto the vessel and looks around for her friends
    hx, hy = 745, VY - 88; s_ = 0.66; rot = 0.0; sq = pulse(t, drop_t(), 0.08, 0.25)
    if t < drop_t(): u = ease(t / drop_t()); hx, hy = lerp(1000, hx, u), lerp(700, hy, u) - 90 * math.sin(math.pi * u)
    joy = 1.0 if F3["start"] < t < F3["start"] + 1.0 else 0.0
    bob = 4 * math.sin(t * 3) + abs(math.sin(t * 8)) * 8 * R.talking("acid", t) + 55 * joy * abs(math.sin((t - F3["start"]) * math.pi * 2))
    pm = "happy" if t < 1.6 else "worried" if t < M1["start"] else "shock" if F2["start"] - 0.5 < t < M2["start"] else "worried" if t < re_ else "happy" if t < F3["start"] + 1.1 else "sass"
    lk = (math.sin(t * 4.5), 0.2) if 1.6 < t < M1["start"] else (-1, -0.2)
    if t > F3["start"] + 1.1: hx += 0
    sugar_char(c, hx, hy - bob, s_, t, pm, look=lk, arms="up" if t < 0.9 or joy else "point" if F2["start"] < t < M2["start"] or t > F3["start"] + 1.0 else "idle", squash=sq, rot=rot)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(122 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 138
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "SKIPPED LUNCH = LESS SUGAR", 540, 275, 42, (255, 225, 77))
        elif t < lo - 0.3: tag(im, "THE BRAIN RUNS ON SUGAR", 540, 275, 44, (255, 190, 215))
        elif t < al - 0.1: tag(im, "BLOOD SUGAR IS DROPPING!", 540, 275, 44, (231, 76, 60), (255, 255, 255))
        elif t < li - 0.1: tag(im, "STRESS HORMONES RELEASED", 540, 275, 44, (255, 154, 46))
        elif t < F3["start"]: tag(im, "LIVER RELEASES STORED SUGAR", 540, 275, 42, (255, 243, 220))
        elif t < M3["start"]: tag(im, "SUGAR IS BACK...", 540, 275, 46, (111, 211, 106))
        else: tag(im, "STRESS HORMONES = CRANKY", 540, 275, 44, (255, 154, 46))
        if 2.6 < t < M3["start"]:
            tag(im, "SUGAR", 975, 360, 30, (255, 255, 255))
            tag(im, "LIVER", 800, 1398, 28, (255, 255, 255))
            tag(im, "ADRENAL GLAND", 195, 1398, 28, (255, 194, 61))
    ops.append(labs)

# ---------------- scene 2: the real person, stuck behind a slow car ----------------
def wheel(c, x, y, r, rot):
    ellipse(c, x, y, r, r); fill_stroke(c, "#2B2F38", OWb); ellipse(c, x, y, r * 0.52, r * 0.52); fill_stroke(c, "#C8D0DA", 6)
    for k in range(5):
        a = rot + k * 2 * math.pi / 5; c.move_to(x, y); c.line_to(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a)); stroke(c, 6)

def car(c, x, y, s, t, col, rot, driver=None):
    """Side-view car facing right; origin on the ground at its centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    def cab(cc): cc.move_to(-215, -215); cc.curve_to(-195, -440, -150, -480, -20, -480); cc.curve_to(120, -480, 160, -420, 235, -215); cc.close_path()
    cab(c); fill_stroke(c, col, OWb)
    def win(cc): cc.move_to(-180, -215); cc.curve_to(-165, -410, -130, -448, -20, -448); cc.curve_to(100, -448, 135, -400, 190, -215); cc.close_path()
    win(c); fill_stroke(c, "#BFE4F7", 6)
    c.restore()
    if driver:
        c.save(); c.translate(x, y); c.scale(s, s); win(c); c.restore(); c.save(); c.clip(); driver(); c.restore()
        c.save(); c.translate(x, y); c.scale(s, s); win(c); stroke(c, 6); c.restore()
    c.save(); c.translate(x, y); c.scale(s, s)
    def body(cc): rrect(cc, -340, -230, 690, 180, 60)
    gloss(c, body, col, hl=False)
    rrect(c, 296, -190, 50, 44, 14); fill_stroke(c, "#FFF2A8", 5); rrect(c, -338, -190, 34, 44, 12); fill_stroke(c, "#FF4B3E", 5)
    rrect(c, -20, -180, 60, 14, 7); fill_stroke(c, "#FFFFFF", 4)
    c.restore()
    for dx in (-205, 205): wheel(c, x + dx * s, y - 52 * s, 66 * s, rot)

def burger(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -80, 22, 160, 36, 16); fill_stroke(c, "#E9A750", 6)
    rrect(c, -88, 0, 176, 28, 14); fill_stroke(c, "#7A4226", 6)
    c.move_to(-92, -4); 
    for k in range(6): c.curve_to(-92 + k * 31 + 8, 18, -92 + k * 31 + 22, 18, -92 + (k + 1) * 31, -4)
    c.line_to(92, -18); c.line_to(-92, -18); c.close_path(); fill_stroke(c, "#6FD36A", 5)
    c.move_to(-84, -18); c.curve_to(-84, -90, 84, -90, 84, -18); c.close_path(); fill_stroke(c, "#F2B45C", 6)
    for k in range(4): ellipse(c, -42 + k * 28, -50 + 7 * (k % 2), 6, 4); c.set_source_rgb(1, 0.96, 0.85); c.fill()
    c.restore()

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.5); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    g = cairo.LinearGradient(0, 0, 0, 1200); g.add_color_stop_rgb(0, *hexc("#7CC6F2")[:3]); g.add_color_stop_rgb(1, *hexc("#FFE3B8")[:3]); c.set_source(g); c.paint()
    off = (t - st) * 26
    for k in range(7):  # slow-moving city behind
        bx = (k * 190 - off) % 1330 - 160; bh = 260 + 120 * ((k * 37) % 5) / 4
        c.rectangle(bx, 1120 - bh, 160, bh + 20); fill_stroke(c, ("#C6B4DD", "#F2C6A8", "#A8CDE0")[k % 3], 6)
        for a in range(2):
            for b in range(int(bh // 80)): rrect(c, bx + 28 + a * 60, 1140 - bh + b * 76, 40, 46, 6); c.set_source_rgba(1, 1, 0.85, 0.8); c.fill()
    c.rectangle(-60, 1120, W + 120, 900); fill_stroke(c, "#59606E", OWb)
    for k in range(6): rrect(c, (k * 240 - off * 3) % 1440 - 200, 1400, 130, 20, 8); c.set_source_rgb(1, 0.9, 0.5); c.fill()
    # the slow car ahead, with a snail on its roof
    sx, sy = 940 + 4 * math.sin(t * 3), 1290
    car(c, sx, sy, 0.62, t, "#7BCFA6", off / 40)
    rrect(c, 800, 865, 200, 86, 18); fill_stroke(c, "#FFE14D", 6); c.move_to(900, 951); c.line_to(900, 992); stroke(c, 8)
    # our hungry driver
    jx, jy = shake(t, 5); cx0 = 350 + jx * 0.5; cy0 = 1345 + jy
    def drv():
        ellipse(c, cx0 - 10, cy0 - 200, 100, 110); fill_stroke(c, "#3E7BC4", 6)
        R.head(c, cx0 - 5 + jx, cy0 - 385, 0.78, t, "human", "worried", hair="#3B2416", look=(0.9, 0.1))
    car(c, cx0, cy0, 1.0, t, "#F26D5B", off / 60, driver=drv)
    steam(c, cx0 - 190, cy0 - 470, -1, t, 1, 1.0); steam(c, cx0 + 180, cy0 - 480, 1, t + 0.3, 1, 1.0)
    # thought bubble: lunch
    b = back(min(1, (t - st) / 0.4)); bx, by = 540, 735
    for (px, py, pr) in ((430, 850, 12), (465, 822, 18)): ellipse(c, px, py, pr * b, pr * b); fill_stroke(c, "#FFFFFF", 5)
    ellipse(c, bx, by, 150 * b, 92 * b); fill_stroke(c, "#FFFFFF", 7); burger(c, bx, by + 6 * math.sin(t * 5), 0.95 * b)
    def labs(im):
        tag(im, "HUNGRY + TRAFFIC = HANGRY", 540, 330, 44, (255, 225, 77))
        d = ImageDraw.Draw(im); f = mont(44); d.text((540 + 360 * z - d.textlength("SLOW", font=f) / 2, 960 - 52 * z - 28), "SLOW", font=f, fill=(20, 20, 20))
        if t > st + 0.6: hic_text(im, 245, 800 + 6 * math.sin(t * 30), 100, word="GRRR!")
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#8E3A55")); c.paint()
        if who == "acid": sugar_char(c, ax, 560 + rr * 0.85, rr / 175, t, "happy")
        else: brain_char(c, ax, 560 + rr * 0.05, rr / 265, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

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
    by = 1285 - bob
    brain_char(c, 370, by, 0.68, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True)
    ap = back((t - wtime("M4", "pack", 0.75)) / 0.35) if t > wtime("M4", "pack", 0.75) else 0
    if ap > 0.02 and end <= 0: apple(c, 370 + 265, by + 100, 62 * ap)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    sugar_char(c, 850, 1495 - hop, 0.85, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "skip", 0.1), wtime("M4", "pair", 0.35), wtime("M4", "pack", 0.75)]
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
        a, _ = sf.read(f"{B}/{l['id']}.wav", dtype="float32"); s = int(l["start"] * SR); voice[s:s + len(a)] += a[: n - s]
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
    add(ext("hop"), drop_t() - 0.05, 0.4, 0.45)           # Sugar lands on the vessel
    add(ext("slide"), low_t() - 0.3, 0.8, 0.35)           # sugar gauge slides down
    add(ext("slide"), rush_t(), 1.0, 0.4)                 # hormones rush through the blood
    add(ext("squeeze"), liver_t() - 0.05, 0.6, 0.35)      # liver squeezes
    add(ext("slosh"), release_t(), 1.2, 0.4)              # stored sugar pours out
    add(ext("hop"), LN["F3"]["start"], 0.5, 0.4)          # Sugar jumps for joy
    add(ext("climb"), snap_t() - 0.1, 0.6, 0.3)           # brain shakes
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFD27A")[:3]); g.add_color_stop_rgb(1, *hexc("#B3261E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.1); c.fill()
    c.restore(); t = 99.3
    steam(c, 110, 170, -1, t, 1, 1.5); steam(c, 480, 170, 1, t, 1, 1.5)
    brain_char(c, 335, 350, 0.8, t, "angry", look=(0.5, 0.1), arms="up", legs=True, hot=1.0)
    sugar_char(c, 760, 690, 0.7, t, "shock", look=(-1, -0.3), arms="idle")
    burger(c, 1060, 610, 1.15)
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 60 + k * 190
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

