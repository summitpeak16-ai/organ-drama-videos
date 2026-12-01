"""Organ Drama, self-drawn edition: 'Why does your foot fall asleep?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "fa_build")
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
        if mood == "worried" or mood == "panic": c.move_to(ex - 18 * side, -46); c.line_to(ex + 16 * side, -56)
        elif mood == "angry": c.move_to(ex - 20 * side, -50); c.line_to(ex + 16 * side, -40)
        elif mood == "sass": c.move_to(ex - 18, -48 - (6 if side == 1 else 0)); c.line_to(ex + 18, -50 - (10 if side == 1 else 0))
        else: c.move_to(ex - 16, -48); c.curve_to(ex - 6, -55, ex + 6, -55, ex + 16, -48)
        stroke(c, 5.5)
    my = 60
    if op < 0.08 and not wide:
        c.move_to(-20, my - 4); c.curve_to(-10, my + 8, 10, my + 8, 20, my - 4); stroke(c, 5.5)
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

def pop_text(img, txt, x, y, sz, a=1.0, col=(231, 60, 76)):
    if a <= 0.02 or sz < 8: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("pt", sz), ImageFont.truetype(ANT, sz)); tw = d.textlength(txt, font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), txt, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), txt, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))

def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))

# ---------------- characters ----------------
NRV = "#FFD23F"      # nerve: chunky yellow cable guy
NRV_LINE = "#D9A400"
BLD = "#E8384F"      # Bloop: red blood cell girl

def nerve_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle"):
    """Nerve: a plump yellow cable segment with frayed cable ends. Origin at body centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-300, -60 + sw), (300, -170 - abs(sw))
    else: la, ra = (-320, 90 + sw), (320, 70 - sw)
    for side in (-1, 1):  # cable tails
        for lw, col in ((70, "#000000"), (54, NRV)):
            c.move_to(side * 200, 60); c.curve_to(side * 300, 80, side * 330, 170, side * 420, 190)
            c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    limb(c, [(-200, 0), (-260, 20), la], 22, NRV, hand=True, hand_r=22)
    limb(c, [(200, 0), (260, 20), ra], 22, NRV, hand=True, hand_r=22)
    for side in (-1, 1): limb(c, [(side * 90, 120), (side * 100, 180), (side * 95, 235)], 22, NRV)
    for side in (-1, 1): ellipse(c, side * 100, 240, 34, 16); fill_stroke(c, NRV, OWb)
    def body(cc): rrect(cc, -230, -170, 460, 310, 150)
    gloss(c, body, NRV)
    c.save(); body(c); c.clip(); c.set_source_rgba(*hexc(NRV_LINE)); c.set_line_width(6)
    for k in range(-3, 4):  # fibre bundles
        c.move_to(-240, 60 + k * 26); c.curve_to(-80, 40 + k * 30, 80, 80 + k * 30, 240, 60 + k * 26); c.stroke()
    c.restore()
    # little lightning tuft on top
    c.move_to(-10, -165); c.line_to(25, -235); c.line_to(5, -228); c.line_to(30, -290); c.line_to(-25, -215); c.line_to(-5, -220); c.close_path()
    fill_stroke(c, "#FFF27A", 6)
    c.restore()
    hf_face(c, x, y - 40 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def bloop_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0):
    """Bloop: a red-blood-cell girl (dimpled disc) with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.25 * squash), s * (1 - 0.25 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -260 + sw), (150, -260 - sw)
    elif arms == "push": la, ra = (-170, -150 + sw * 0.3), (190, -150 - sw * 0.3)
    else: la, ra = (-180, -90 + sw), (180, -100 - sw)
    limb(c, [(-120, -140), (-155, -130), la], 16, "#C42A3E", hand=True, hand_r=17)
    limb(c, [(120, -140), (155, -130), ra], 16, "#C42A3E", hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, "#C42A3E")
    gloss(c, lambda cc: ellipse(cc, 0, -140, 138, 120), BLD, hl_pos=(0.28, 0.18))
    ellipse(c, 0, -128, 92, 74); c.set_source_rgba(0.55, 0.05, 0.12, 0.22); c.fill()   # the dimple
    c.arc(0, -140, 112, math.pi * 1.08, math.pi * 1.42); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    c.save(); c.translate(x + 60 * s, y - 250 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF8FC8")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 140 * s * (1 - 0.25 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)

def zzz(c, x, y, s, t, a=1.0):
    if a < 0.03: return
    for k in range(3):
        p = (t * 0.6 + k / 3) % 1; zx = x + 40 * k * s + 20 * math.sin(t * 2 + k); zy = y - 120 * p * s - 40 * k * s; sz = (30 + 14 * k) * s
        c.save(); c.translate(zx, zy)
        c.move_to(-sz / 2, -sz / 2); c.line_to(sz / 2, -sz / 2); c.line_to(-sz / 2, sz / 2); c.line_to(sz / 2, sz / 2)
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0, 0, 0, a * (1 - p)); c.set_line_width(sz * 0.42); c.stroke_preserve()
        c.set_source_rgba(0.72, 0.85, 1, a * (1 - p)); c.set_line_width(sz * 0.22); c.stroke(); c.restore()

def tingles(c, x, y, r, t, a=1.0):
    if a < 0.03: return
    for k in range(10):
        ang = k * math.pi / 5 + t * 0.7; ph = (t * 3 + k * 0.37) % 1
        r0 = r * (0.8 + 0.5 * ph); r1 = r0 + 34
        c.move_to(x + r0 * math.cos(ang), y + r0 * math.sin(ang)); c.line_to(x + r1 * math.cos(ang), y + r1 * math.sin(ang))
        c.set_source_rgba(0, 0, 0, a); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve()
        c.set_source_rgba(1, 0.9, 0.3, a); c.set_line_width(6); c.stroke()
    for k in range(6):
        ang = k * 1.05 + t * 1.3; rr = r * 1.25 + 10 * math.sin(t * 9 + k)
        sparkle(c, x + rr * math.cos(ang), y + rr * math.sin(ang), 13 * a)

def foot_shape(c, x, y, s, flip=False, col="#F5CBA7", leg=200):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    c.move_to(-60, -leg); c.line_to(-55, -20); c.curve_to(-70, 40, -40, 70, 20, 70)
    c.curve_to(110, 70, 170, 60, 175, 30); c.curve_to(180, 0, 130, -10, 60, -30); c.line_to(55, -leg); c.close_path()
    fill_stroke(c, col, 8)
    for k in range(4):
        ellipse(c, 160 - k * 26, 22 - k * 4, 16 - k, 14 - k); fill_stroke(c, col, 5)
    c.restore()

# ---------------- scene 1: inside the leg ----------------
NY, VY = 960, 1230          # nerve / blood vessel centre lines
PX = 640                    # pressure point
def press_amt(t):
    return ease((t - 1.0) / 1.6)

def tube_w(x, base, pr):
    return base * (1 - 0.62 * pr * math.exp(-((x - PX) / 110) ** 2))

def draw_tube(c, yc, base, pr, cols, t, wob=0.0):
    xs = list(range(-80, 1170, 20))
    def edge(cc, sign, k):
        for i, x in enumerate(xs):
            yy = yc + sign * tube_w(x, base, pr) * k / 2 + wob * math.sin(x / 90 + t * 3)
            (cc.move_to if i == 0 else cc.line_to)(x, yy)
    def path(cc, k):
        edge(cc, -1, k)
        for x in reversed(xs): cc.line_to(x, yc + tube_w(x, base, pr) * k / 2 + wob * math.sin(x / 90 + t * 3))
        cc.close_path()
    path(c, 1.0 + 16 / base); c.set_source_rgb(0, 0, 0); c.fill()
    path(c, 1.0); c.set_source_rgba(*hexc(cols[0])); c.fill()
    path(c, 0.55); c.set_source_rgba(*hexc(cols[1])); c.fill()
    edge(c, -1, 0.7); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(8); c.stroke()

def sparks_x(t, k):
    return 1100 - ((t * 260 + k * 150) % 1150)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    pr = press_amt(t)
    scram = ease((t - M2["start"] - 0.3) / 0.8)
    endp = F3["start"] + F3["dur"] + 0.3
    # camera: gentle push, then pan right to the sleeping foot on F3
    fz = ease((t - F3["start"] + 0.1) / 0.9)
    z = 1.0 + 0.04 * min(1, t / endp) + 0.1 * fz
    px, py = lerp(540, 740, fz), lerp(1000, 1290, fz)
    shx = 8 * pulse(t, 2.4, 0.1, 0.4) * math.sin(t * 70)
    c.translate(W / 2 + shx, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#6A1E2C", bot="#A8404F")
    # muscle bands + bone behind
    for k in range(6):
        y0 = 560 + k * 220
        c.move_to(-50, y0); c.curve_to(300, y0 - 60, 700, y0 + 60, 1130, y0 - 20)
        c.set_source_rgba(0.95, 0.55, 0.6, 0.12); c.set_line_width(90); c.stroke()
    for lw, col in ((120, "#000000"), (104, "#F3E3C3")):
        c.move_to(-80, 1520); c.line_to(1160, 1500); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(-80, 1505); c.line_to(1160, 1485); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(16); c.stroke()
    # sleeping foot at the far right end
    numb = ease((t - F3["start"] - 0.2) / 0.6)
    # blood vessel and nerve, pinched under pressure
    draw_tube(c, VY, 120, pr, ("#C62839", "#8E1426"), t)
    for k in range(7):  # little cells flowing (stall at the pinch)
        bx = (t * 120 + k * 170) % 1250 - 80
        if pr > 0.5 and PX - 260 < bx < PX + 40: bx = PX - 260 + (bx - (PX - 260)) * 0.25
        ellipse(c, bx, VY + 18 * math.sin(k), 22, 14); c.set_source_rgba(1, 0.55, 0.6, 0.85); c.fill()
    draw_tube(c, NY, 150, pr, (NRV, "#F2B200"), t, wob=4 * scram)
    c.save()  # nerve fibre lines
    c.set_source_rgba(*hexc(NRV_LINE)); c.set_line_width(5)
    for k in (-1, 1):
        for i, x in enumerate(range(-80, 1170, 20)):
            yy = NY + k * tube_w(x, 150, pr) * 0.18
            (c.move_to if i == 0 else c.line_to)(x, yy)
        c.stroke()
    c.restore()
    # nerve signals: sparks run from the foot (right) toward the brain (left); blocked + scrambled at the pinch
    for k in range(8):
        sx = sparks_x(t, k); sy = NY
        if pr > 0.6 and sx < PX + 70:
            if scram > 0.1:
                sx = PX + 70 + 30 * math.sin(t * 13 + k * 2); sy = NY + 40 * math.sin(t * 11 + k * 3)
            else:
                continue
        col = (1, 1, 0.75) if scram < 0.5 or sx > PX + 140 else (1, 0.35, 0.3)
        ellipse(c, sx, sy, 24, 24); c.set_source_rgba(*col, 0.35); c.fill()
        sparkle(c, sx, sy, 20)
    foot_shape(c, 900, 1415, 1.05, col=("#C9D6F0" if numb > 0.5 else "#F5CBA7"), leg=90)
    # pressure pads squeezing from above and below
    pad_dy = 220 * (1 - pr)
    for sign in (-1, 1):
        yy = (NY - 75 - pad_dy) if sign < 0 else (VY + 60 + pad_dy)
        c.save(); c.translate(PX, yy)
        if sign < 0: rrect(c, -140, -620, 280, 620, 120)
        else: rrect(c, -140, 0, 280, 300, 120)
        g = cairo.LinearGradient(0, -300, 0, 300); g.add_color_stop_rgb(0, *hexc("#7C5CC4")[:3]); g.add_color_stop_rgb(1, *hexc("#5B3FA0")[:3])
        c.set_source(g); c.fill_preserve(); stroke(c, OWb); c.restore()
    for sign in (-1, 1):  # big squeeze arrows
        if pr < 0.2: break
        a0 = (NY - 380 - pad_dy) if sign < 0 else (VY + 420 + pad_dy)
        R.arrow(c, PX, a0, PX, a0 - sign * 150 * ease(pr), "#FFE14D", 30)
    # the nerve's face on a bulge left of the pinch
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    fx, fy = 270, NY
    limb(c, [(fx - 120, fy - 40), (fx - 190, fy - 120), (fx - 150, fy - 200 + sw)], 20, NRV, hand=True, hand_r=22)
    limb(c, [(fx + 120, fy - 40), (fx + 190, fy - 120), (fx + 150, fy - 200 - sw)], 20, NRV, hand=True, hand_r=22)
    gloss(c, lambda cc: ellipse(cc, fx, fy, 175, 120), NRV, hl_pos=(0.3, 0.15))
    dm = "happy" if t < 1.6 else "worried"
    if t > M2["start"] + 0.6: dm = "panic"
    if t > F3["start"]: dm = "worried"
    look = (1, 0.2) if t < M2["start"] else (1, -0.2)
    hf_face(c, fx, fy - 10, 0.9, t, "stomach", dm, look, seed=3, sweat=dm != "happy")
    # Bloop rides the blood vessel: travels in, stalls, then squeezes through the pinch on F2
    arrive = F1["start"] + F1["dur"] * 0.85
    if t < arrive:
        bx = lerp(-60, PX - 200, ease(t / arrive)); sq = 0.0; bm = "happy" if t < 1.5 else "shock"; arms = "up"
    elif t < F2["start"] + 0.3:
        bx = PX - 200 + 6 * math.sin(t * 3); sq = 0.0; bm = "shock" if t < M1["start"] + 1 else "worried"; arms = "idle"
    else:
        u = ease((t - F2["start"] - 0.3) / max(0.5, F2["dur"] - 0.2)); bx = lerp(PX - 200, PX + 230, u)
        sq = math.sin(min(1, u) * math.pi) * 1.2; bm = "panic" if u < 0.95 else ("shock" if t > M2["start"] + 0.6 else "happy"); arms = "push" if u < 0.95 else "idle"
    if t > F3["start"]: bm = "shock"
    bloop_char(c, bx, VY + 75 - 8 * abs(math.sin(t * 5)) * (1 if t < arrive else 0), 0.48, t, bm,
               look=(1, -0.3) if t < F3["start"] else (1, 0.2), arms=arms, squash=sq)
    zzz(c, 1010, 1330, 1.1, t, numb)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(110 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 250 + k * 124
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "SITTING ON YOUR FOOT = PRESSURE", 540, 290, 36, bg=(255, 225, 77))
        elif t < F2["start"]: R.label(im, "NERVE = MESSAGE CABLE TO BRAIN", 540, 290, 36, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "BLOOD VESSEL SQUEEZED", 540, 290, 40, bg=(255, 225, 77))
        elif t < F3["start"]: R.label(im, "SIGNALS SCRAMBLED!", 540, 290, 48, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "FOOT GOES NUMB", 540, 290, 48, bg=(255, 216, 74))
        if 2.6 < t < F3["start"]:  # direction tags follow the camera
            for txt, wx in (("< TO BRAIN", 120), ("FROM FOOT >", 960)):
                sx_, sy_ = (wx - px) * z + W / 2, (NY - 150 - py) * z + H / 2
                if 60 < sx_ < W - 60: R.label(im, txt, int(sx_), int(sy_), 30, bg=(255, 255, 255))
        if scram > 0.1 and t < F3["start"]:
            sx_, sy_ = (PX + 80 - px) * z + W / 2, (NY - 110 - py) * z + H / 2
            pop_text(im, "?!", int(sx_), int(sy_), int(90 * back(min(1, scram))), scram, (255, 90, 90))
    ops.append(labs)

# ---------------- scene 2: the person standing up ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFE9C7")[:3]); g.add_color_stop_rgb(1, *hexc("#FFD39A")[:3]); c.set_source(g); c.paint()
    c.rectangle(0, 1420, W, 600); c.set_source_rgba(*hexc("#B98A5E")); c.fill(); c.move_to(0, 1420); c.line_to(W, 1420); stroke(c, 6)
    # couch behind
    gloss(c, lambda cc: rrect(cc, 60, 1030, 960, 330, 70), "#4F86C6", hl=False)
    gloss(c, lambda cc: rrect(cc, 100, 1180, 880, 140, 50), "#6FA3DB", hl=False)
    rise = ease((t - st - 0.15) / 0.7)                 # stands up
    wob = math.sin((t - st) * 7) * 0.06 * rise          # wobbles on the tingly foot
    shirt = "#2ECC71"
    by = lerp(160, 0, rise)
    c.save(); c.translate(540, 1420); c.rotate(wob); c.translate(-540, -1420)
    # standing leg
    limb(c, [(510, 1180 + by), (505, 1300 + by * 0.5), (500, 1415)], 58, "#3D405B")
    ellipse(c, 485, 1420, 50, 20); fill_stroke(c, "#2B2D42", 6)
    # lifted, tingling leg (bare foot)
    lift = rise
    kx, ky = 590, lerp(1300, 1260, lift) + by * 0.5
    limb(c, [(575, 1180 + by), (kx + 40, ky), (kx + 60, ky + 110 - 40 * lift)], 58, "#3D405B")
    fpx, fpy = kx + 60, ky + 140 - 40 * lift + 12 * math.sin(t * 20) * lift
    foot_shape(c, fpx, fpy, 0.55)
    c.save(); c.translate(0, by)
    gloss(c, lambda cc: rrect(cc, 430, 860, 220, 340, 90), shirt, hl=False)
    limb(c, [(450, 900), (380, 1020), (330, 950)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    limb(c, [(630, 900), (700, 1030), (650, 1130)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    R.head(c, 540, 690, 0.95, t, "human", "shock" if rise > 0.5 else "worried", hair="#6B3A1E", skin="#F5CBA7", sweat=rise > 0.5)
    c.restore()
    c.restore()
    ta = ease((t - st - 0.6) / 0.4)
    tingles(c, fpx + 60, fpy - 10, 75, t, ta)
    def labs(im):
        R.label(im, "PINS & NEEDLES!", 540, 330, 56, bg=(231, 76, 60), fg=(255, 255, 255))
        pop_text(im, "TINGLE!", 830, 1210, int(80 * back(min(1, ta))), ta, (255, 225, 77))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#6A1E2C")); c.paint()
        if who == "acid": bloop_char(c, ax, 560 + rr * 1.2, rr / 150, t, "shock")
        else: nerve_char(c, ax, 560 + rr * 0.3, rr / 380, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: body fix + follow ----------------
def sc_tips(c, t, ops, st, en):
    F4, M4, F5 = LN["F4"], LN["M4"], LN["F5"]
    c.set_source_rgba(*hexc("#B3F0DA")); c.paint()
    for i in range(0, W, 46):
        for j in range(0, 1500, 46):
            ellipse(c, i + (j % 92) / 2, j, 4, 4); c.set_source_rgba(0.45, 0.72, 0.62, 0.35); c.fill()
    c.rectangle(0, 1500, W, 420); c.set_source_rgba(*hexc("#E6FBF3")); c.fill()
    end = ease((t - F5["start"] + 0.2) / 0.5)
    for (sx, sw_) in ((370, 240), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    nerve_char(c, 370, 1275 - bob, 0.72, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle")
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    bloop_char(c, 850, 1515 - hop, 0.82, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            for k, it in enumerate(TL["fix"]):
                st_k = M4["start"] + [0.0, 0.33, 0.62][k] * M4["dur"]
                if t < st_k: continue
                sc = back((t - st_k) / 0.3); f = mont(max(8, int(46 * sc))); y = 380 + k * 118
                d.rounded_rectangle((40, y, 1040, y + 100), radius=28, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
                d.ellipse((62, y + 18, 126, y + 82), fill=(26, 188, 156), outline=(0, 0, 0), width=6)
                d.line((78, y + 50, 92, y + 64, 112, y + 36), fill=(255, 255, 255), width=10)
                d.text((146, y + 24), it, font=f, fill=(20, 20, 20))
        if end > 0.02:
            b_ = back(end); f2 = mont(max(8, int(50 * b_))); msg = "FOLLOW FOR MORE ORGAN DRAMA"; tw = d.textlength(msg, font=f2)
            d.rounded_rectangle((540 - tw / 2 - 34, 450, 540 + tw / 2 + 34, 450 + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
            d.text((540 - tw / 2, 464), msg, font=f2, fill=(255, 255, 255))
        if t < M4["start"]: R.label(im, "HOW DO WE STOP IT?", 540, 420, 48, bg=(255, 225, 77))
    ops.append(lst)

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
        if a.ndim > 1: a = a.mean(axis=1)
        return a / (np.max(np.abs(a)) + 1e-6)
    def add(a, at, dur, g):
        a = a[: int(dur * SR)].copy(); k = min(len(a), int(0.15 * SR)); a[-k:] *= np.linspace(1, 0, k)
        s = int(at * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F1, F2, F5 = LN["F1"], LN["F2"], LN["F5"]
    arrive = F1["start"] + F1["dur"] * 0.85
    add(ext("slide"), 0.05, arrive - 0.1, 0.35)                     # Bloop rides in through the vessel
    add(ext("squeeze"), 1.0, 1.6, 0.5)                              # pressure pads clamp down
    add(ext("squeeze"), F2["start"] + 0.3, F2["dur"] - 0.2, 0.5)    # Bloop squeezes through the pinch
    sc_p = next(s for s in TL["scenes"] if s["name"] == "person")
    add(ext("climb"), sc_p["start"] + 0.15, 0.7, 0.4)               # person stands up
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                    # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#7FB2FF")[:3]); g.add_color_stop_rgb(1, *hexc("#2A2F7A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.0
    foot_shape(c, 70, 640, 0.9, col="#C9D6F0")
    nerve_char(c, 330, 420, 0.75, t, "panic", look=(0.3, -0.3), arms="wave")
    bloop_char(c, 600, 715, 0.72, t, "shock", look=(-1, -0.4), arms="up")
    zzz(c, 560, 330, 1.0, 0.4)
    for (x, y, r) in ((600, 110, 20), (560, 300, 16), (60, 80, 22)): sparkle(c, x, y, r)
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    img.save(out, quality=92)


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
