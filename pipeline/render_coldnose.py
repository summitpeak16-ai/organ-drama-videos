"""Organ Drama, self-drawn edition: 'Why does your nose run in the cold?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "be")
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
NOSEC = "#F4A98A"
NOSTRIL = "#5A1F2E"
MUCUS = "#B6EBC9"
ICE = "#BFE6FF"
WARMC = "#FFC9A8"

def blend(h1, h2, u):
    a, b = hexc(h1), hexc(h2); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * (a[i] + (b[i] - a[i]) * u)) for i in range(3))

def droplet(c, x, y, r, col=MUCUS, a=1.0, lw=4):
    c.save(); c.translate(x, y)
    c.move_to(0, -r * 1.7); c.curve_to(r * 0.9, -r * 0.4, r, r * 0.2, r, r * 0.35); c.arc(0, r * 0.35, r, 0, math.pi)
    c.curve_to(-r, r * 0.2, -r * 0.9, -r * 0.4, 0, -r * 1.7); c.close_path()
    cc = hexc(col); c.set_source_rgba(cc[0], cc[1], cc[2], a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(lw); c.stroke()
    ellipse(c, -r * 0.35, -r * 0.05, r * 0.22, r * 0.3); c.set_source_rgba(1, 1, 1, 0.7 * a); c.fill()
    c.restore()

def nose_path(cc):
    cc.move_to(-80, -600); cc.curve_to(-80, -665, 80, -665, 80, -600)
    cc.curve_to(95, -450, 150, -365, 205, -255)
    cc.curve_to(262, -170, 225, -88, 140, -92)
    cc.curve_to(80, -58, -80, -58, -140, -92)
    cc.curve_to(-225, -88, -262, -170, -205, -255)
    cc.curve_to(-150, -365, -95, -450, -80, -600); cc.close_path()

def nose_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=True, drip=0.0, cold=0.0, scarf=False, squeeze=0.0):
    """Nose: a big peachy nose guy with two nostrils at the bottom. Origin at his feet."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.04 * squeeze), s * (1 - 0.04 * squeeze))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (22 if talk else 7)
    if arms == "wave": la, ra = (-330, -170 + sw), (320, -470 - abs(sw))
    elif arms == "point": la, ra = (-330, -150 + sw), (360, -330)
    elif arms == "hug": la, ra = (-120, -300 + sw), (120, -300 - sw)
    elif arms == "up": la, ra = (-320, -480 + sw), (320, -480 - sw)
    else: la, ra = (-320, -130 + sw), (320, -140 - sw)
    col = blend(NOSEC, "#C9B6E8", cold)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, -80), (side * 74, -40), (side * 76, -10)], 22, col)
        for side in (-1, 1): ellipse(c, side * 86, -8, 36, 15); fill_stroke(c, "#5A6B7C", OWb)
    limb(c, [(-200, -250), (-270, -220), la], 22, col, hand=True, hand_r=22)
    limb(c, [(200, -250), (270, -220), ra], 22, col, hand=True, hand_r=22)
    gloss(c, nose_path, col, hl_pos=(0.32, 0.2))
    if cold > 0.05:  # frosty tip
        c.save(); nose_path(c); c.clip(); ellipse(c, 0, -120, 190, 70); c.set_source_rgba(0.55, 0.8, 1, 0.45 * cold); c.fill(); c.restore()
    for side in (-1, 1):
        ellipse(c, side * 78, -102, 44, 20); c.set_source_rgba(*hexc(NOSTRIL)); c.fill_preserve(); stroke(c, 5)
    # running nose: a drip that stretches and falls from the right nostril
    if drip > 0.02:
        ph = (t * 0.9) % 1.0
        ln_ = 18 + 70 * ease(ph / 0.7) * drip
        c.move_to(52 + 40, -96); c.curve_to(88, -96 + ln_ * 0.5, 82, -96 + ln_, 78, -96 + ln_); c.set_source_rgba(*hexc(MUCUS)); c.set_line_width(22 * drip); c.stroke()
        droplet(c, 78, -96 + ln_ + 10, 16 * (0.6 + 0.4 * drip), a=min(1, drip * 2))
        if ph > 0.7: droplet(c, 78, -60 + (ph - 0.7) * 600, 14, a=min(1, drip * 2) * (1 - (ph - 0.7) / 0.3))
        if drip > 0.5:
            ph2 = (t * 0.9 + 0.45) % 1.0; l2 = 12 + 50 * ease(ph2 / 0.7) * drip
            c.move_to(-78, -96); c.line_to(-80, -96 + l2); c.set_source_rgba(*hexc(MUCUS)); c.set_line_width(18 * drip); c.stroke()
            droplet(c, -80, -96 + l2 + 8, 13, a=min(1, drip * 2))
    if scarf:
        c.move_to(-215, -235); c.curve_to(-80, -195, 80, -195, 215, -235); c.line_to(225, -175); c.curve_to(80, -135, -80, -135, -225, -175); c.close_path()
        fill_stroke(c, "#E74C3C", 7)
        for k in range(5): c.move_to(-150 + k * 75, -210); c.line_to(-150 + k * 75, -150); stroke(c, 4, (0.6, 0.15, 0.12))
    c.restore()
    hf_face(c, x, y - 380 * s, 0.85 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def puff_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", warm=0.0, squash=0.0, rot=0.0, wet=0.0):
    """Cold Air: a fluffy little cloud-puff girl with a pink bow. Origin at her bottom centre."""
    col = blend(ICE, WARMC, warm)
    shiv = (1 - warm) * 3 * math.sin(t * 60)
    c.save(); c.translate(x + shiv, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-185, -320 + sw), (185, -320 - sw)
    elif arms == "point": la, ra = (-200, -90 + sw), (-250, -180)
    elif arms == "hug": la, ra = (-60, -150 + sw), (60, -150 - sw)
    else: la, ra = (-200, -80 + sw), (200, -90 - sw)
    limb(c, [(-120, -140), (-160, -120), la], 15, col, hand=True, hand_r=16)
    limb(c, [(120, -140), (160, -120), ra], 15, col, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 42, 0), (side * 44, 20)], 15, col)
    gloss(c, lambda cc: fluff(cc, 0, -150, 118, t), col, hl_pos=(0.3, 0.3))
    # bow
    c.save(); c.translate(70, -270); c.rotate(0.35); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.restore()
    c.save(); c.translate(x + shiv, y); c.rotate(rot)
    hf_face(c, 0, -150 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()
    # frost sparkles while cold, steam wisps once warm, water beads once wet
    if warm < 0.6:
        for k in range(4):
            a = t * 1.5 + k * 1.57; sparkle(c, x + 175 * s * math.cos(a), y - 150 * s + 150 * s * math.sin(a), 16 * s * (1 - warm))
    if warm > 0.3:
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1; wx = x + (-60 + 60 * k) * s; wy = y - 300 * s - ph * 140 * s
            c.move_to(wx, wy); c.curve_to(wx + 22 * s, wy - 30 * s, wx - 22 * s, wy - 60 * s, wx, wy - 90 * s)
            c.set_source_rgba(1, 1, 1, 0.75 * (1 - ph) * min(1, warm)); c.set_line_width(9 * s + 2); c.stroke()
    if wet > 0.05:
        for k, (dx, dy) in enumerate(((-80, -200), (60, -110), (-30, -60), (95, -210))):
            droplet(c, x + dx * s, y + dy * s, 11 * s + 2, col="#8FD3FF", a=min(1, wet * 1.5), lw=3)

# ---------------- timings ----------------
def drop_t(): return 0.45
def warm_t(): return wtime("M2", "warm", 0.15)
def wet_t(): return wtime("M2", "wet", 0.25)
def flood_t(): return wtime("M2", "flood", 0.65)
def out_t(): return wtime("F3", "goes", 0.3)
def cools_t(): return wtime("F3", "cools", 0.6)
def fog_t(): return wtime("M3", "fog", 0.3)
def drip_t(): return wtime("M3", "drip", 0.6)

GY = 1300
PORT = (930, 1180)   # nostril exit / entrance to the cold outside

def portal(c, t, fog=0.0):
    x, y = PORT
    c.save(); ellipse(c, x, y, 150, 210); c.clip()
    g = cairo.LinearGradient(0, y - 210, 0, y + 210); g.add_color_stop_rgb(0, *hexc("#9CC8F0")[:3]); g.add_color_stop_rgb(1, *hexc("#E8F4FF")[:3])
    c.set_source(g); c.paint()
    for k in range(14):
        fx = x - 140 + (k * 53) % 280; fy = y - 210 + ((k * 97 + t * 120) % 420)
        sparkle(c, fx, fy, 9)
    if fog > 0.01:
        ellipse(c, x, y, 150, 210); c.set_source_rgba(1, 1, 1, 0.55 * fog); c.fill()
    c.restore()
    ellipse(c, x, y, 150, 210); stroke(c, 14, hexc("#7A2833")[:3]); ellipse(c, x, y, 150, 210); stroke(c, 6)

# ---------------- scene 1: inside the nose ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    wt_, wet_, fl_, ot_, ct_ = warm_t(), wet_t(), flood_t(), out_t(), cools_t()
    z = 1.0 + 0.04 * min(1, t / 16)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    z += 0.04 * ease((t - fl_) / 0.9)
    c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    tissue_bg(c, t, top="#6A2236", bot="#B14C5E")
    # curled turbinate shelves on the back wall with mucus glands
    fa = ease((t - fl_ + 0.2) / 0.5)
    for k, (yy, xx) in enumerate(((470, 300), (700, 460), (930, 300))):
        c.move_to(-40, yy - 60); c.curve_to(xx, yy - 120, xx + 260, yy - 30, xx + 230, yy + 40)
        c.curve_to(xx + 200, yy + 110, xx + 60, yy + 70, xx + 110, yy + 20); c.curve_to(xx, yy + 60, 200, yy + 80, -40, yy + 60); c.close_path()
        fill_stroke(c, "#E58A93", OWb)
        for j in range(4):
            gx = xx - 180 + j * 110; gy = yy + 62 - 6 * j
            ellipse(c, gx, gy, 20, 14); fill_stroke(c, "#F7C0C6", 5)
            if fa > 0.01:  # glands pump out mucus drops
                ph = (t * 1.6 + j * 0.27 + k * 0.4) % 1
                droplet(c, gx, gy + 24 + ph * 160, 13, a=fa * (1 - ph * 0.6))
    # mucus pool rising on the floor
    lvl = 40 + 150 * ease((t - fl_) / 1.2)
    c.move_to(-40, H + 40)
    for i in range(0, W + 81, 40):
        c.line_to(i - 40, GY + 260 - lvl + 10 * math.sin(t * 3 + i * 0.02))
    c.line_to(W + 40, H + 40); c.close_path(); fill_stroke(c, MUCUS, OWb)
    # cold outside seen through the nostril; fogs up when warm breath leaves
    portal(c, t, fog=ease((t - ct_) / 0.6))
    if t > ct_ - 0.1:  # condensation beads on the nostril rim, dripping
        a = ease((t - ct_ + 0.1) / 0.4)
        for k in range(6):
            ang = math.pi * (0.15 + 0.14 * k); bx = PORT[0] + 150 * math.cos(ang) * 0.98; by = PORT[1] + 210 * math.sin(ang) * 0.98
            ph = (t * 0.8 + k * 0.21) % 1
            droplet(c, bx, by + ph * 50 * a, 12 + 4 * a, col="#8FD3FF", a=a, lw=3)
    # Nose guy
    nx = 340
    sqv = 0.0
    if t > fl_ - 0.1: sqv = ease((t - fl_ + 0.1) / 0.3) * (0.6 + 0.4 * math.sin(t * 18)) * (1 - ease((t - fl_ - 1.4) / 0.6))
    drip = 0.2 * ease((t - F2["start"]) / 0.6) + 0.8 * ease((t - fl_) / 1.0)
    em = "happy" if t < M1["start"] + 0.5 else "shock" if t < F2["start"] else "worried" if t < M2["start"] else "sass" if t < fl_ else "panic" if t < F3["start"] else "happy"
    arms = "wave" if M1["start"] < t < M1["start"] + 1.2 else "point" if M2["start"] < t < wet_ + 0.6 else "up" if fl_ - 0.1 < t < fl_ + 1.2 else "idle"
    look = (0.8, 0.0) if t < ot_ else (1, 0.4)
    sx_, sy_ = shake(t, 4 * sqv)
    nose_char(c, nx + sx_, GY + 6 + sy_, 0.95, t, em, look, arms, drip=drip, cold=0.25 * ease((t - M1["start"]) / 0.5) * (1 - ease((t - wt_) / 1.0)), squeeze=sqv)
    # Cold Air puff: flies in through the nostril, warms and gets wet, then rides the breath back out
    hx, hy = 760, GY - 40
    if t < 0.6: hx, hy = lerp(PORT[0], hx, ease(t / 0.6)), lerp(PORT[1] - 60, hy, back(t / 0.6))
    if t > ot_:
        u = ease((t - ot_) / 1.1); hx, hy = lerp(760, PORT[0] - 10, u), lerp(GY - 40, PORT[1] + 60, u) - 90 * math.sin(math.pi * u)
    warm = ease((t - wt_) / 1.0)
    wet = ease((t - wet_) / 0.6)
    bob = 5 * math.sin(t * 3) + abs(math.sin(t * 8)) * 12 * R.talking("acid", t)
    sqz = pulse(t, 0.6, 0.08, 0.25)
    pm = "shock" if t < 1.6 else "sass" if t < F2["start"] else "worried" if t < M2["start"] else "shock" if t < wt_ + 0.4 else "happy" if t < F3["start"] else "shock" if t > ct_ else "happy"
    pa = "up" if t < 1.5 or wt_ < t < wt_ + 1.0 else "point" if F2["start"] < t < F2["start"] + F2["dur"] else "idle"
    puff_char(c, hx, hy - bob, 0.72, t, pm, look=(-1, -0.2), arms=pa, warm=warm, squash=sqz, wet=wet,
              rot=0.25 * math.sin(math.pi * ease((t - ot_) / 1.1)) if t > ot_ else 0.0)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "COLD, DRY WINTER AIR", 540, 290, 44, (143, 211, 255))
        elif t < F2["start"]: tag(im, "THE NOSE", 540, 290, 46, (255, 225, 77))
        elif t < M2["start"]: tag(im, "WHY ALL THE DRIPPING?", 540, 290, 44, (255, 255, 255))
        elif t < fl_ - 0.2: tag(im, "NOSE JOB: WARM + WET THE AIR", 540, 290, 40, (255, 225, 77))
        elif t < F3["start"]: tag(im, "EXTRA MUCUS = RUNNY NOSE", 540, 290, 44, (231, 76, 60), (255, 255, 255))
        else: tag(im, "WARM BREATH OUT = WATER DROPS", 540, 290, 40, (143, 211, 255))
        if wt_ - 0.4 < t < F3["start"] + 0.3:
            d = ImageDraw.Draw(im); a = back(min(1, (t - wt_ + 0.4) / 0.3))
            temp = int(round(lerp(20, 90, ease((t - wt_) / 1.2))))
            x0, y0 = 50, 380
            d.rounded_rectangle((x0, y0, x0 + int(400 * a), y0 + int(210 * a)), radius=30, fill=(255, 255, 255), outline=(0, 0, 0), width=7)
            if a > 0.6:
                d.text((x0 + 30, y0 + 22), "AIR TEMP", font=mont(40), fill=(20, 20, 20))
                f = _AF.setdefault(("cnt", 110), ImageFont.truetype(ANT, 110))
                col = (60, 140, 230) if temp < 60 else (231, 110, 50)
                d.text((x0 + 40, y0 + 64), f"{temp}°F", font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
        if t > 2.6:
            if t < ot_: tag(im, "COLD AIR", 760 if t > 0.6 else PORT[0], 1360, 34, (143, 211, 255))
            if t > fl_ - 0.2: tag(im, "MUCUS GLANDS", 720, 600, 34, (182, 235, 201))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def nose_closeup(c, x, y, r, t, fog, drip):
    c.save(); ellipse(c, x, y, r, r); c.clip()
    g = cairo.LinearGradient(0, y - r, 0, y + r); g.add_color_stop_rgb(0, *hexc("#AFC9E8")[:3]); g.add_color_stop_rgb(1, *hexc("#E2EEFA")[:3]); c.set_source(g); c.paint()
    # side view of a big nose coming in from the left
    c.move_to(x - r, y - r * 0.9); c.curve_to(x - r * 0.5, y - r * 0.6, x + r * 0.1, y - r * 0.1, x + r * 0.25, y + r * 0.2)
    c.curve_to(x + r * 0.35, y + r * 0.45, x + r * 0.1, y + r * 0.55, x - r * 0.2, y + r * 0.42)
    c.curve_to(x - r * 0.4, y + r * 0.5, x - r * 0.6, y + r * 0.55, x - r, y + r * 0.6); c.close_path()
    fill_stroke(c, SKIN, 6)
    ellipse(c, x - r * 0.05, y + r * 0.36, r * 0.13, r * 0.06); c.set_source_rgba(*hexc(NOSTRIL)); c.fill()
    ellipse(c, x + r * 0.1, y + r * 0.1, r * 0.13, r * 0.1); c.set_source_rgba(0.95, 0.4, 0.4, 0.45); c.fill()   # cold red tip
    # warm breath puffs drifting out, turning into tiny drops
    for k in range(4):
        ph = (t * 0.8 + k * 0.25) % 1
        bx = x + r * (0.05 + 0.7 * ph); by = y + r * (0.45 + 0.15 * ph)
        ellipse(c, bx, by, r * (0.08 + 0.12 * ph), r * (0.06 + 0.08 * ph)); c.set_source_rgba(1, 1, 1, 0.75 * (1 - ph)); c.fill()
        if fog > 0.05 and ph > 0.4:
            for j in range(3): droplet(c, bx + (j - 1) * r * 0.08, by + r * 0.05 * j, r * 0.03 + 1, col="#8FD3FF", a=fog * (1 - ph), lw=2)
    if drip > 0.02:
        ph = (t * 1.1) % 1; ln_ = r * (0.05 + 0.3 * ease(ph / 0.7)) * drip
        c.move_to(x - r * 0.05, y + r * 0.4); c.line_to(x - r * 0.05, y + r * 0.4 + ln_); c.set_source_rgba(*hexc(MUCUS)); c.set_line_width(r * 0.09); c.stroke()
        droplet(c, x - r * 0.05, y + r * 0.42 + ln_ + r * 0.04, r * 0.07, a=drip)
        if ph > 0.7: droplet(c, x - r * 0.05, y + r * 0.55 + (ph - 0.7) * r * 3, r * 0.06, a=drip * (1 - (ph - 0.7) / 0.3))
    c.restore()
    ellipse(c, x, y, r, r); stroke(c, 12)
    c.move_to(x - r * 0.7, y + r * 0.7); c.line_to(x - r * 1.25, y + r * 1.25); stroke(c, 30, (0.25, 0.2, 0.15))

def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, *hexc("#7FA6D6")[:3]); g.add_color_stop_rgb(1, *hexc("#CFE2F5")[:3]); c.set_source(g); c.paint()
    # snowy ground + bare tree
    c.move_to(0, 1380); c.curve_to(300, 1340, 700, 1420, W, 1370); c.line_to(W, H); c.line_to(0, H); c.close_path(); fill_stroke(c, "#F7FBFF", 6)
    c.move_to(80, 1380); c.line_to(95, 1020); stroke(c, 26, (0.36, 0.25, 0.2)); c.move_to(92, 1120); c.line_to(170, 1040); stroke(c, 14, (0.36, 0.25, 0.2))
    for k in range(30):  # falling snow
        sx = (k * 137 + 40 * math.sin(t + k)) % W; sy = (k * 211 + t * 160) % 1500
        ellipse(c, sx, sy, 7, 7); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    fg_, dr_ = fog_t(), drip_t()
    pxx, fy, s = 300, 1390, 0.72
    R.standing_person(c, pxx, fy, s, t, "human", "worried", "#3E7BC4", pants="#3D4A5C", hair="#3B2416")
    hx_, hy_, hs_ = pxx, fy - 790 * s, s
    c.move_to(hx_ - 128 * hs_, hy_ - 40 * hs_); c.curve_to(hx_ - 140 * hs_, hy_ - 190 * hs_, hx_ + 140 * hs_, hy_ - 190 * hs_, hx_ + 128 * hs_, hy_ - 40 * hs_); c.close_path(); fill_stroke(c, "#E74C3C", 6)
    rrect(c, hx_ - 135 * hs_, hy_ - 60 * hs_, 270 * hs_, 40 * hs_, 14 * hs_); fill_stroke(c, "#F7F7F7", 5)
    ellipse(c, hx_, hy_ - 165 * hs_, 26 * hs_, 26 * hs_); fill_stroke(c, "#F7F7F7", 5)
    # red runny nose on the person
    nxp, nyp = pxx, fy - 790 * s + 44 * s
    ellipse(c, nxp, nyp, 14, 11); c.set_source_rgba(0.95, 0.35, 0.35, 0.6); c.fill()
    dr = 0.4 + 0.6 * ease((t - dr_) / 0.3)
    ph = (t * 1.0) % 1; ln_ = 6 + 22 * ease(ph / 0.7) * dr
    c.move_to(nxp + 3, nyp + 8); c.line_to(nxp + 3, nyp + 8 + ln_); c.set_source_rgba(*hexc(MUCUS)); c.set_line_width(8); c.stroke()
    droplet(c, nxp + 3, nyp + 12 + ln_, 7, a=1, lw=2)
    # cold breath clouds
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        ellipse(c, nxp + 40 + 120 * ph, nyp + 20 - 30 * ph, 18 + 30 * ph, 12 + 20 * ph); c.set_source_rgba(1, 1, 1, 0.7 * (1 - ph)); c.fill()
    mag = back(min(1, (t - st) / 0.4))
    if mag > 0.02: nose_closeup(c, 790, 860, 160 * mag, t, ease((t - fg_ + 0.1) / 0.4), ease((t - dr_ + 0.1) / 0.3))
    def labs(im):
        if t < fg_ - 0.2: tag(im, "OUT IN THE COLD", 540, 330, 46, (143, 211, 255))
        elif t < dr_ - 0.1: tag(im, "LIKE FOG ON A WINDOW", 540, 330, 46, (255, 255, 255))
        elif t < F4["start"]: tag(im, "DRIP, DRIP!", 540, 330, 46, (255, 225, 77))
        else: tag(im, "NORMAL, NOT A COLD", 540, 330, 46, (182, 235, 201))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#8E3A55")); c.paint()
        if who == "acid": puff_char(c, ax, 560 + rr * 1.0, rr / 170, t, "happy" if t > F4["start"] else "worried", warm=1.0)
        else: nose_char(c, ax, 560 + rr * 1.15, rr / 330, t, "worried", legs=False, drip=1.0)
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
    nose_char(c, 370, 1525 - bob, 0.72, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True, scarf=t > wtime("M4", "scarf", 0.2))
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    puff_char(c, 850, 1515 - hop, 0.85, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle", warm=1.0)
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "wrap", 0.02), wtime("M4", "humid", 0.5), wtime("M4", "tissue", 0.85)]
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
    add(ext("hop"), drop_t() + 0.1, 0.4, 0.45)           # Cold Air lands inside the nose
    add(ext("squeeze"), flood_t() - 0.1, 0.9, 0.4)       # glands squeeze out mucus
    add(ext("slosh"), flood_t() + 0.2, 1.2, 0.4)         # mucus pool rises
    add(ext("slide"), out_t(), 1.1, 0.4)                 # Cold Air rides the breath out
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#BFE6FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1A3A6E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    for k in range(18): sparkle(c, (k * 173) % TW, (k * 97) % TH, 10)
    t = 99.3
    nose_char(c, 270, 700, 0.62, t, "panic", look=(0.4, -0.3), arms="up", legs=True, drip=1.0, cold=0.4)
    puff_char(c, 610, 690, 0.62, t, "shock", look=(-1, -0.4), arms="up")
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

