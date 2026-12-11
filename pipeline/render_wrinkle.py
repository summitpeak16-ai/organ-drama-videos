"""Organ Drama, self-drawn edition: 'Why do your fingers wrinkle in water?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "bw")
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
SKINC = "#F6C39E"
NAIL = "#FFE3E8"
DRIP = "#5EC8FF"

def skin_path(cc, wr, t=0.0):
    pts = []
    for k in range(121):
        th = k * 2 * math.pi / 120
        cs, sn = math.cos(th), math.sin(th)
        x = 150 * math.copysign(abs(cs) ** 0.8, cs)
        y = -260 + 215 * math.copysign(abs(sn) ** (0.55 if sn > 0 else 1.0), sn)
        r = 1 + 0.028 * wr * math.sin(th * 18)
        pts.append((x * r, -260 + (y + 260) * r))
    cc.move_to(*pts[0])
    for p in pts[1:]: cc.line_to(*p)
    cc.close_path()

def skin_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=True, wr=0.0):
    """Skin: a peachy fingertip guy with a shiny nail. Origin at his feet."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (22 if talk else 7)
    if arms == "wave": la, ra = (-250, -140 + sw), (250, -420 - abs(sw))
    elif arms == "point": la, ra = (-250, -120 + sw), (280, -300)
    elif arms == "up": la, ra = (-240, -430 + sw), (240, -430 - sw)
    else: la, ra = (-245, -110 + sw), (245, -120 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 55, -80), (side * 60, -35), (side * 62, -8)], 22, SKINC)
        for side in (-1, 1): ellipse(c, side * 70, -6, 34, 15); fill_stroke(c, "#E9A47E", OWb)
    limb(c, [(-140, -230), (-200, -190), la], 22, SKINC, hand=True, hand_r=22)
    limb(c, [(140, -230), (200, -190), ra], 22, SKINC, hand=True, hand_r=22)
    gloss(c, lambda cc: skin_path(cc, wr, t), SKINC, hl_pos=(0.25, 0.3))
    # fingernail on top
    c.save(); c.translate(0, -400)
    def nail(cc): cc.move_to(-95, 10); cc.curve_to(-95, -70, 95, -70, 95, 10); cc.curve_to(60, 30, -60, 30, -95, 10); cc.close_path()
    gloss(c, nail, NAIL, lw=6, hl_pos=(0.3, 0.25)); c.restore()
    # fingerprint swirls on the cheeks + wrinkle creases
    c.set_source_rgba(*hexc("#D9926C")); c.set_line_width(5)
    for side in (-1, 1):
        for k in range(3):
            c.save(); c.translate(side * 112, -150); c.scale(1, 1.4)
            c.arc(0, 0, 10 + k * 9, math.pi * 0.6 if side < 0 else -math.pi * 0.4, math.pi * 1.4 if side < 0 else math.pi * 0.4); c.restore(); c.stroke()
    if wr > 0.15:
        c.set_line_width(6); c.set_source_rgba(*hexc("#C77F5A", min(1, wr * 1.4)))
        for k, yy in enumerate((-320, -95, -70)):
            ww = 70 if k == 0 else 55
            c.move_to(-ww, yy)
            for j in range(1, 7): c.line_to(-ww + j * ww / 3, yy + (8 if j % 2 else -8) * wr)
            c.stroke()
    c.restore()
    hf_face(c, x, y - 225 * s, 0.85 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def drip_path(cc):
    cc.move_to(0, -345); cc.curve_to(55, -260, 122, -215, 122, -125)
    cc.arc(0, -125, 122, 0, math.pi)
    cc.curve_to(-122, -215, -55, -260, 0, -345); cc.close_path()

def drip_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Drip: a little water-drop girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-175, -300 + sw), (175, -300 - sw)
    elif arms == "point": la, ra = (-190, -80 + sw), (-230, -160)
    else: la, ra = (-190, -80 + sw), (190, -90 - sw)
    limb(c, [(-110, -140), (-150, -120), la], 15, DRIP, hand=True, hand_r=16)
    limb(c, [(110, -140), (150, -120), ra], 15, DRIP, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 40, -20), (side * 42, 6), (side * 44, 24)], 15, DRIP)
    gloss(c, drip_path, DRIP, hl_pos=(0.3, 0.45))
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(55 * s, -300 * s); c.rotate(0.35); c.scale(0.5 * s, 0.5 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, -125 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

def bubble(c, x, y, r, a=0.7):
    ellipse(c, x, y, r, r); c.set_source_rgba(1, 1, 1, a * 0.25); c.fill_preserve(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(4); c.stroke()
    ellipse(c, x - r * 0.35, y - r * 0.35, r * 0.22, r * 0.22); c.set_source_rgba(1, 1, 1, a); c.fill()

def water_bg(c, t, y1=H):
    g = cairo.LinearGradient(0, 0, 0, y1); g.add_color_stop_rgb(0, *hexc("#A7E4FA")[:3]); g.add_color_stop_rgb(1, *hexc("#3BA6D9")[:3])
    c.set_source(g); c.rectangle(0, 0, W, y1); c.fill()
    for k in range(9):  # soft light rays
        x0 = (k * 173 + 40 * math.sin(t * 0.7 + k)) % W
        c.move_to(x0, 0); c.line_to(x0 + 90, 0); c.line_to(x0 - 120, y1); c.line_to(x0 - 180, y1); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.07); c.fill()
    for k in range(14):
        bx = (k * 89 + 30) % W + 12 * math.sin(t * 2 + k); by = y1 - ((t * (70 + 11 * k) + k * 137) % y1)
        bubble(c, bx, by, 8 + (k % 4) * 5, 0.65)

def ridges(x, wr):
    return wr * 52 * (0.5 + 0.5 * math.sin(2 * math.pi * x / 170 + 1.2))

# ---------------- timings ----------------
def drop_t(): return 0.45
def wrinkly_t(): return wtime("M1", "wrinkl", 0.8)
def nerve_t(): return wtime("M2", "nerve", 0.3)
def squeeze_t(): return wtime("M2", "squeeze", 0.75)
def sink_t(): return wtime("F3", "sink", 0.4)
def tire_t(): return wtime("M3", "tire", 0.7)
def super_t(): return wtime("F4", "superpower", 0.6)

def wr_at(t):
    return 0.08 + 0.27 * ease((t - wrinkly_t()) / 0.8) + 0.65 * ease((t - sink_t()) / 1.2)

SY = 1080
VES = (1320, 1730)

# ---------------- scene 1: inside the fingertip ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    nt, qt, kt = nerve_t(), squeeze_t(), sink_t()
    z = 1.0 + 0.04 * min(1, t / 16)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    z += 0.06 * ease((t - kt + 0.2) / 0.9)
    c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    water_bg(c, t, SY + 60)
    wr = wr_at(t); sq = ease((t - qt) / 0.6)
    # skin layers (top layer follows the ridges, deeper layer half as much)
    xs = list(range(-40, W + 60, 10))
    c.move_to(xs[0], SY + ridges(xs[0], wr))
    for x in xs[1:]: c.line_to(x, SY + ridges(x, wr))
    c.line_to(W + 60, H + 60); c.line_to(-40, H + 60); c.close_path()
    g = cairo.LinearGradient(0, SY, 0, SY + 200); g.add_color_stop_rgb(0, *hexc("#F9D4B8")[:3]); g.add_color_stop_rgb(1, *hexc("#F0B48F")[:3])
    c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    c.move_to(xs[0], SY + 150 + 0.5 * ridges(xs[0], wr))
    for x in xs[1:]: c.line_to(x, SY + 150 + 0.5 * ridges(x, wr))
    c.line_to(W + 60, H + 60); c.line_to(-40, H + 60); c.close_path()
    c.set_source_rgba(*hexc("#F3A7A0")); c.fill_preserve(); stroke(c, 6)
    for k in range(18):  # little cells texture
        ellipse(c, (k * 131) % W + 30, SY + 230 + (k * 97) % 560, 16, 11); c.set_source_rgba(0.85, 0.45, 0.45, 0.35); c.fill()
    # blood vessels: squeeze tight when the nerve signal arrives
    for vi, vy in enumerate(VES):
        th = lerp(46, 18, sq)
        c.move_to(-40, vy)
        for x in range(0, W + 60, 20): c.line_to(x, vy + 16 * math.sin(x / 140 + vi))
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(th + 14); c.stroke_preserve()
        c.set_source_rgba(*hexc("#E8404F")); c.set_line_width(th); c.stroke()
        for k in range(7):  # blood cells flowing
            bx = ((t * (140 - 60 * sq) + k * 170 + vi * 60) % (W + 100)) - 50
            ellipse(c, bx, vy + 16 * math.sin(bx / 140 + vi), th * 0.42, th * 0.3); c.set_source_rgba(*hexc("#B81E2E")); c.fill()
    # the nerve (yellow) climbing from below, with signals
    npts = [(70, H + 20), (130, 1620), (170, 1430), (230, 1260), (300, 1190)]
    c.move_to(*npts[0])
    for p in npts[1:]: c.line_to(*p)
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(26); c.stroke_preserve(); c.set_source_rgba(*hexc("#FFD84D")); c.set_line_width(14); c.stroke()
    for p, bx in (((170, 1430), 400), ((130, 1620), 380)):
        c.move_to(*p); c.line_to(bx, VES[0] if bx == 400 else VES[1]); c.set_source_rgba(0, 0, 0); c.set_line_width(16); c.stroke_preserve()
        c.set_source_rgba(*hexc("#FFD84D")); c.set_line_width(8); c.stroke()
    if nt - 0.2 < t < kt + 0.5:
        a = min(1, (t - nt + 0.2) * 3)
        for k in range(3):
            u = ((t - nt) * 0.9 + k / 3) % 1
            seg_ = u * 3; i0 = min(3, int(seg_)); f = seg_ - int(seg_)
            p0, p1 = npts[i0], npts[min(4, i0 + 1)]
            bolt(c, lerp(p0[0], p1[0], f) + 30, lerp(p0[1], p1[1], f), 1.4, a)
    # Skin stands on the surface
    sx = 330; sfy = SY + ridges(sx, wr) + 6
    hm = "happy"
    if t > wrinkly_t() - 0.2: hm = "shock" if t < M1["start"] + M1["dur"] else "happy"
    if t > qt - 0.2: hm = "worried" if t < kt else "happy"
    look = (0.8, 0.2) if t < M2["start"] else (-0.3, 0.8) if t < kt else (0.6, 0.6)
    arms = "wave" if M1["start"] < t < M1["start"] + 1.3 else "point" if M2["start"] < t < kt else "idle"
    skin_char(c, sx, sfy, 0.95, t, hm, look, arms, wr=wr)
    # soaked drops falling into the skin during F2
    if F2["start"] < t < F2["start"] + F2["dur"] + 0.3:
        for k in range(5):
            u = ((t - F2["start"]) * 0.9 + k / 5) % 1
            dx_ = 560 + k * 100; dy_ = lerp(760, SY + ridges(dx_, wr), u)
            c.save(); c.translate(dx_, dy_); c.scale(0.18, 0.18); drip_path(c); c.restore()
            c.set_source_rgba(*hexc("#8FD3FF", 1 - u * 0.6)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1 - u * 0.6); c.set_line_width(4); c.stroke()
    # Drip splashes in, then slides down into a groove when the skin folds
    hx = 790
    if t > kt: hx = lerp(790, 860, ease((t - kt) / 1.0))
    hy = SY + ridges(hx, wr) + 4
    if t < 0.6: hy = lerp(500, hy, back(t / 0.6))
    bob = 5 * math.sin(t * 3) + abs(math.sin(t * 8)) * 12 * R.talking("acid", t)
    sqz = pulse(t, 0.6, 0.08, 0.25)
    dm = "shock" if t < F1["start"] + 0.8 else "happy" if t < qt else "shock" if t < kt + 0.3 else "happy"
    drip_char(c, hx, hy - bob, 0.72, t, dm, look=(-1, 0.1), arms="point" if F2["start"] < t < F2["start"] + F2["dur"] else "up" if t < 1.5 else "idle",
              squash=sqz, rot=0.2 * math.sin(math.pi * ease((t - kt) / 1.0)) if t > kt else 0.0)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "20 MINUTES IN THE BATH", 540, 290, 44, (255, 255, 255))
        elif t < F2["start"]: tag(im, "FINGERTIP SKIN", 540, 290, 46, (255, 225, 77))
        elif t < M2["start"]: tag(im, "JUST SOAKED UP WATER?", 540, 290, 44, (120, 200, 255))
        elif t < F3["start"]: tag(im, "NERVES: SQUEEZE TIGHT!", 540, 290, 44, (231, 76, 60), (255, 255, 255))
        else: tag(im, "SKIN SINKS INTO RIDGES", 540, 290, 44, (255, 225, 77))
        if t > 2.6:
            tag(im, "NERVE", 300, 1720, 34, (255, 216, 77))
            tag(im, "BLOOD VESSEL", 800, 1250, 34, (255, 140, 150))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def fingertip_closeup(c, x, y, r, t, wr):
    c.save(); ellipse(c, x, y, r, r); c.clip()
    c.set_source_rgba(*hexc("#CFEFFF")); c.paint()
    c.save(); c.translate(x, y + r * 0.25)
    def tip(cc):
        cc.move_to(-r * 0.6, r); cc.line_to(-r * 0.6, -r * 0.2); cc.curve_to(-r * 0.6, -r * 0.95, r * 0.6, -r * 0.95, r * 0.6, -r * 0.2); cc.line_to(r * 0.6, r); cc.close_path()
    tip(c); fill_stroke(c, SKINC, 6)
    c.set_source_rgba(*hexc("#C77F5A")); c.set_line_width(6)
    for k in range(6):
        yy = -r * 0.55 + k * r * 0.26; ww = r * (0.42 if k == 0 else 0.55)
        c.move_to(-ww, yy)
        for j in range(1, 9): c.line_to(-ww + j * ww / 4, yy + (1 if j % 2 else -1) * 9 * wr)
        c.stroke()
    c.restore(); c.restore()
    ellipse(c, x, y, r, r); stroke(c, 12)
    c.move_to(x - r * 0.7, y + r * 0.7); c.line_to(x - r * 1.25, y + r * 1.25); stroke(c, 30, (0.25, 0.2, 0.15))

def tire(c, x, y, r, rot):
    c.save(); c.translate(x, y); c.rotate(rot)
    ellipse(c, 0, 0, r, r); fill_stroke(c, "#2E2E33", 8)
    for k in range(14):
        a = k * 2 * math.pi / 14
        c.save(); c.rotate(a); rrect(c, -11, -r - 8, 22, 22, 5); c.set_source_rgba(*hexc("#2E2E33")); c.fill_preserve(); stroke(c, 5); c.restore()
        c.move_to(0.78 * r * math.cos(a), 0.78 * r * math.sin(a)); c.line_to(0.95 * r * math.cos(a + 0.12), 0.95 * r * math.sin(a + 0.12))
        c.set_source_rgba(0.55, 0.55, 0.6, 1); c.set_line_width(6); c.stroke()
    ellipse(c, 0, 0, r * 0.5, r * 0.5); fill_stroke(c, "#B8C2CC", 7)
    for k in range(5):
        a = k * 2 * math.pi / 5; ellipse(c, r * 0.28 * math.cos(a), r * 0.28 * math.sin(a), 7, 7); c.set_source_rgba(0.3, 0.3, 0.35, 1); c.fill()
    c.restore()

def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    c.set_source_rgba(*hexc("#DDF3FA")); c.paint()
    for i in range(0, W, 120):
        for j in range(0, 1400, 120):
            rrect(c, i + 6, j + 6, 108, 108, 12); c.set_source_rgba(*hexc("#C3E8F4")); c.fill()
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#9CC9D9")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    tt_ = tire_t(); sp = super_t()
    px, fy, s = 300, 1390, 0.72
    R.standing_person(c, px, fy, s, t, "human", "happy" if t > sp - 0.3 else "worried", "#8FD0F0", pants="#6C7A89", hair="#3B2416",
                      arm_r=-1.0 + 0.15 * math.sin(t * 3))
    # towel over the shoulder
    c.save(); c.translate(px - 70 * s, fy - 640 * s); rrect(c, 0, 0, 70, 260, 20); fill_stroke(c, "#FFFFFF", 6); c.restore()
    # magnifier on the wrinkly fingertip
    mag = back(min(1, (t - st) / 0.4))
    if mag > 0.02: fingertip_closeup(c, 790, 870, 160 * mag, t, 1.0)
    # rain + tire rolling in under it
    if t > tt_ - 0.3:
        ra = min(1, (t - tt_ + 0.3) * 3)
        for k in range(16):
            rx = 560 + (k * 53) % 500; ry = 1050 + ((t * 700 + k * 97) % 330)
            c.move_to(rx, ry); c.line_to(rx - 8, ry + 30); c.set_source_rgba(0.2, 0.5, 0.85, 0.7 * ra); c.set_line_width(5); c.stroke()
        p = ease((t - tt_ + 0.3) / 1.2); tx = lerp(1260, 800, p)
        rrect(c, 540, 1355, 560, 30, 10); c.set_source_rgba(0.35, 0.38, 0.42, 1); c.fill()
        tire(c, tx, 1250, 105, -(1260 - tx) / 105)
    if sp - 0.1 < t:
        stars(c, 790, 870, 220, t, 5, min(1, (t - sp) * 3))
    def labs(im):
        if t < tt_ - 0.3: tag(im, "WRINKLY RIDGES = GRIP", 540, 330, 46, (255, 225, 77))
        elif t < F4["start"]: tag(im, "LIKE TIRE TREADS IN RAIN", 540, 330, 44, (255, 255, 255))
        else: tag(im, "WET-GRIP SUPERPOWER!", 540, 330, 46, (46, 204, 113), (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#2D6E9E")); c.paint()
        if who == "acid": drip_char(c, ax, 560 + rr * 1.05, rr / 175, t, "happy")
        else: skin_char(c, ax, 560 + rr * 1.15, rr / 250, t, "happy", legs=False, wr=1.0)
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
    skin_char(c, 370, 1525 - bob, 0.85, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True, wr=0.3)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    drip_char(c, 850, 1515 - hop, 0.85, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "dry", 0.1), wtime("M4", "moistur", 0.35), wtime("M4", "wrinkl", 0.75)]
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
    add(ext("hop"), drop_t() + 0.1, 0.4, 0.45)           # Drip splashes down
    add(ext("squeeze"), squeeze_t(), 1.0, 0.45)          # blood vessels squeeze tight
    add(ext("slide"), sink_t(), 1.0, 0.4)                # Drip slides into a groove as the skin folds
    add(ext("slide"), tire_t() - 0.3, 1.2, 0.45)         # tire rolls in
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#BFF0FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1F6FB8")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.3
    for k in range(8): bubble(c, 40 + k * 85, 70 + (k % 3) * 50, 14 + (k % 3) * 6, 0.9)
    skin_char(c, 270, 700, 0.62, t, "shock", look=(0.4, -0.3), arms="up", legs=True, wr=1.0)
    drip_char(c, 560, 700, 0.62, t, "happy", look=(-1, -0.4), arms="up")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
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

