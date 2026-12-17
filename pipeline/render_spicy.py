"""Organ Drama, self-drawn edition: 'Why does spicy food burn?' (no external art)."""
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



# ---------------- characters ----------------
TONG = "#F4778F"
TONG_D = "#C94A66"
PEP = "#EE3B2F"

def tongue_body(cc):  # tongue silhouette: tall rounded slab, wider at the base
    cc.move_to(-215, 330); cc.curve_to(-250, 120, -225, -20, -215, -90); cc.curve_to(-200, -300, -60, -300, 0, -262)
    cc.curve_to(60, -300, 200, -300, 215, -90); cc.curve_to(225, -20, 250, 120, 215, 330); cc.curve_to(120, 365, -120, 365, -215, 330); cc.close_path()

def tongue_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, shiver=0.0, coat=0.0):
    """The Tongue: origin at his centre. coat 0..1 = how dry / germ-coated he looks."""
    dx, dy = shake(t, 10 * shiver); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-370, 110 + sw), (370, -140 - abs(sw))
    elif arms == "up": la, ra = (-350, -170 + sw), (350, -170 - sw)
    elif arms == "point": la, ra = (-350, 150 + sw), (385, -60)
    elif arms == "shrug": la, ra = (-365, -20 + sw), (365, -20 - sw)
    else: la, ra = (-350, 210 + sw), (350, 200 - sw)
    limb(c, [(-215, 60), (-300, 120), la], 26, TONG, hand=True, hand_r=26)
    limb(c, [(215, 60), (300, 120), ra], 26, TONG, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 85, 320), (side * 92, 380), (side * 92, 430)], 26, TONG)
        for side in (-1, 1): ellipse(c, side * 100, 438, 40, 18); fill_stroke(c, TONG, OWb)
    gloss(c, tongue_body, TONG, hl_pos=(0.24, 0.12))
    c.save(); tongue_body(c); c.clip()
    if coat > 0.02:  # dry whitish-green coating
        for (ex, ey, rx, ry) in ((-110, -215, 120, 60), (110, -220, 125, 62), (0, 235, 190, 62), (-185, 140, 60, 110), (190, 130, 60, 110)):
            c.save(); c.translate(ex, ey); c.scale(rx * 1.35, ry * 1.35); g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
            g.add_color_stop_rgba(0, 0.95, 0.97, 0.72, 0.85 * coat); g.add_color_stop_rgba(0.55, 0.95, 0.97, 0.72, 0.6 * coat); g.add_color_stop_rgba(1, 0.95, 0.97, 0.72, 0)
            c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    for k in range(16):  # taste buds
        a = k * 2.399; rr = 95 + 135 * ((k * 7) % 10) / 10
        px, py = rr * math.cos(a) * 0.85, 30 + rr * math.sin(a) * 1.25
        if abs(px) < 120 and -95 < py < 125: continue
        ellipse(c, px, py, 9, 8); c.set_source_rgba(*hexc(TONG_D, 0.55)); c.fill()
    c.restore()
    c.set_source_rgba(*hexc(TONG_D)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, -258); c.curve_to(-8, -220, 8, -190, 0, -150); c.stroke()
    c.move_to(0, 175); c.curve_to(8, 215, -8, 260, 0, 300); c.stroke()
    c.restore()
    hf_face(c, x, y + 5 * s, 1.12 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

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
    """Point at fraction u of a poly-line."""
    d = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L_ = max(0, min(1, u)) * sum(d)
    for k, s_ in enumerate(d):
        if L_ <= s_ or k == len(d) - 1: v = min(1, L_ / s_); return lerp(P[k][0], P[k + 1][0], v), lerp(P[k][1], P[k + 1][1], v)
        L_ -= s_

def pepper_body(cc):
    cc.move_to(-128, -235); cc.curve_to(-135, -330, -40, -335, 0, -312); cc.curve_to(40, -335, 135, -330, 128, -235)
    cc.curve_to(124, -130, 95, -60, 92, -30); cc.curve_to(92, -8, 125, -6, 138, -22); cc.curve_to(140, 22, 60, 30, 20, 4)
    cc.curve_to(-60, -40, -124, -120, -128, -235); cc.close_path()

def pepper_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Pepper: a glossy red chili girl with a green cap and a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-195, -320 + sw), (195, -320 - sw)
    elif arms == "point": la, ra = (-235, -215 + sw), (190, -90)
    else: la, ra = (-200, -90 + sw), (200, -100 - sw)
    limb(c, [(-110, -160), (-155, -130), la], 15, PEP, hand=True, hand_r=16)
    limb(c, [(105, -160), (155, -130), ra], 15, PEP, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 34 + 5, -40), (side * 38 + 5, 4), (side * 42 + 5, 26)], 15, PEP)
    gloss(c, pepper_body, PEP, hl_pos=(0.2, 0.2))
    def stem(cc): cc.move_to(-14, -330); cc.curve_to(-18, -375, -40, -390, -52, -398); cc.line_to(-28, -418); cc.curve_to(0, -402, 14, -375, 16, -330); cc.close_path()
    stem(c); fill_stroke(c, "#4FA83A", OWb)
    def cap(cc):
        cc.move_to(-98, -300); cc.curve_to(-70, -352, 70, -352, 98, -300); cc.curve_to(80, -272, 62, -282, 48, -296); cc.curve_to(30, -262, 12, -270, 0, -292)
        cc.curve_to(-14, -266, -34, -266, -48, -296); cc.curve_to(-62, -280, -82, -274, -98, -300); cc.close_path()
    gloss(c, cap, "#63C24A", lw=7, hl=False)
    c.translate(72, -318); c.rotate(0.3); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -205 * s * (1 - 0.2 * squash), 0.8 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 170 * s * math.cos(a), y - 180 * s + 170 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

def fire(c, x, y, s, t, k=0, a=1.0):
    """Cartoon flame, origin at its base."""
    if a <= 0.02: return
    c.save(); c.translate(x, y); c.scale(s * a, s * a * (1 + 0.1 * math.sin(t * 13 + k * 2)))
    w = 16 * math.sin(t * 10 + k * 1.7)
    for q, col in ((1, "#FF5A1F"), (0.68, "#FF9F1C"), (0.38, "#FFE14D")):
        c.save(); c.scale(q, q)
        c.move_to(0, 0); c.curve_to(-95, 0, -85, -90, -48, -130); c.curve_to(-44, -100, -30, -95, -24, -105); c.curve_to(-30, -170, -8 + w, -200, 8 + w, -235)
        c.curve_to(14, -180, 48, -150, 46, -110); c.curve_to(56, -112, 60, -130, 60, -142); c.curve_to(96, -80, 90, 0, 0, 0); c.close_path()
        c.set_source_rgba(*hexc(col)); c.fill_preserve()
        if q == 1: stroke(c, OWb / max(0.6, s))
        c.new_path(); c.restore()
    c.restore()

def capsa(c, x, y, r, t, rot=0.0):
    """Capsaicin: an orange ball with a key-like plug pointing down."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(r / 40, r / 40)
    rrect(c, -9, 20, 18, 56, 5); fill_stroke(c, "#FFE14D", 5); rrect(c, 6, 50, 20, 14, 3); fill_stroke(c, "#FFE14D", 4)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 38, 38), "#FF8A1F", lw=6, hl=True)
    for side in (-1, 1): ellipse(c, side * 12, -2, 5, 7); c.set_source_rgb(0, 0, 0); c.fill()
    c.arc(0, 8, 9, 0.2, math.pi - 0.2); stroke(c, 4); c.restore()

def sensor(c, x, y, t, on, k=0):
    """Heat sensor: a round socket with a thermometer; blue = off, red = on."""
    pu = 1 + 0.06 * on * math.sin(t * 16 + k); c.save(); c.translate(x, y); c.scale(pu, pu)
    if on > 0.1:
        g = cairo.RadialGradient(0, 0, 40, 0, 0, 130); g.add_color_stop_rgba(0, 1, 0.3, 0.1, 0.8 * on); g.add_color_stop_rgba(1, 1, 0.3, 0.1, 0); c.set_source(g); c.arc(0, 0, 130, 0, 2 * math.pi); c.fill()
    gloss(c, lambda cc: ellipse(cc, 0, 0, 70, 62), "#E8483A" if on > 0.5 else "#6FB6E8", hl=False)
    ellipse(c, 0, 0, 50, 44); fill_stroke(c, "#FFF3E0", 6)
    rrect(c, -8, -32, 16, 46, 8); fill_stroke(c, "#FFFFFF", 4); lv = 10 + 28 * on
    c.rectangle(-4, 14 - lv, 8, lv); c.set_source_rgba(*hexc("#E8483A")); c.fill(); ellipse(c, 0, 20, 13, 13); fill_stroke(c, "#E8483A", 4); c.restore()

def siren(c, x, y, s, t, on):
    c.save(); c.translate(x, y); c.scale(s, s)
    if on:
        for side in (0, math.pi):
            a = t * 7 + side; c.move_to(0, -20); c.line_to(190 * math.cos(a - 0.3), -20 + 190 * math.sin(a - 0.3)); c.line_to(190 * math.cos(a + 0.3), -20 + 190 * math.sin(a + 0.3)); c.close_path()
            c.set_source_rgba(1, 0.25, 0.15, 0.45); c.fill()
    c.move_to(-34, 0); c.curve_to(-36, -70, 36, -70, 34, 0); c.close_path(); fill_stroke(c, "#FF3B30" if on and math.sin(t * 18) > -0.2 else "#A83A36", 7)
    rrect(c, -46, -4, 92, 24, 8); fill_stroke(c, "#5A5F73", 7); c.restore()

def wdrop(c, x, y, r, a=1.0):
    if r < 1: return
    c.move_to(x, y - 2 * r); c.curve_to(x + r * 0.4, y - r, x + r, y - r * 0.5, x + r, y); c.arc(x, y, r, 0, math.pi)
    c.curve_to(x - r, y - r * 0.5, x - r * 0.4, y - r, x, y - 2 * r); c.close_path(); c.set_source_rgba(*hexc("#7FD0F7", a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(max(2.5, r * 0.28)); c.stroke()

# ---------------- timings ----------------
def drop_t(): return 0.4
def poof_t(): return wtime("F1", "just", 0.28)
def secret_t(): return wtime("F2", "secret", 0.3)
def plug_t(): return wtime("M2", "plugs", 0.04) + 0.35
def soup_t(): return wtime("M2", "same", 0.5)
def tell_t(): return wtime("F3", "nerves", 0.1)
def alarm_t(): return wtime("F3", "fire", 0.8) - 0.5
def cool_t(): return wtime("M3", "turns", 0.45)

TX, TY, TS = 330, 915, 0.9
SENS = [(130, 1322), (330, 1306), (530, 1306)]
BRX, BRY = 830, 650
NERVE = [(100, 1330), (330, 1318), (620, 1318), (668, 1280), (676, 1000), (676, 860), (720, 790), (825, 740)]
PX, PY = 880, 1300

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    po, se, pl, so, te, al, co = poof_t(), secret_t(), plug_t(), soup_t(), tell_t(), alarm_t(), cool_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.04 * ease((t - te) / 2)
    c.translate(W / 2, H * 0.48); c.scale(z, z); c.translate(-W / 2, -H * 0.48)
    tissue_bg(c, t, top="#7E2438", bot="#A8394C")
    hot = max(1 - ease((t - po) / 0.3), 0.85 * ease((t - al) / 0.4) * (1 - ease((t - co - 0.3) / 0.9)))
    if hot > 0.02:
        g = cairo.LinearGradient(0, 500, 0, 1500); g.add_color_stop_rgba(0, 1, 0.4, 0.05, 0); g.add_color_stop_rgba(1, 1, 0.45, 0.05, 0.75 * hot); c.set_source(g); c.paint()
    for k in range(6): fire(c, 60 + 195 * k, 1290, 1.75 + 0.35 * ((k * 3) % 2), t, k, hot)
    # nerve cable to the brain
    c.move_to(*NERVE[0])
    for p in NERVE[1:]: c.line_to(*p)
    c.set_line_join(cairo.LINE_JOIN_ROUND); p_ = c.copy_path(); stroke(c, 40); c.append_path(p_); c.set_source_rgba(*hexc("#FFD98A")); c.set_line_width(24); c.stroke()
    # brain
    on = t > al
    bm = "happy" if t < al else "panic" if t < co else "angry"
    brain_char(c, BRX, BRY + 5 * math.sin(t * 2.6), 0.44, t, bm, (-0.6, 0.6), "up" if on else "idle", shiver=0.5 if on and t < co else 0, hot=1 if on and t < co else 0)
    siren(c, BRX, BRY - 88 + 5 * math.sin(t * 2.6), 0.75, t, on and t < co + 0.6)
    # the Tongue
    if t < M1["start"]: em, ar = "panic", "up"
    elif t < F2["start"]: em, ar = "worried", "wave"
    elif t < M2["start"]: em, ar = "shock", "idle"
    elif t < F3["start"]: em, ar = "worried", "point"
    elif t < M3["start"]: em, ar = "panic", "up"
    else: em, ar = ("worried", "shrug") if t < co else ("happy", "point")
    tongue_char(c, TX, TY + 6 * math.sin(t * 2.4), TS, t, em, (0.7, 0.2 if t < so else -0.2), ar, shiver=0.35 if t < po or al < t < co else 0)
    if M1["start"] < t < F2["start"]:
        for k in range(3): fire(c, TX - 110 + 110 * k, TY - 215 + 25 * abs(k - 1), 0.5, t, k, ease((t - M1["start"] - 0.1) / 0.25))
    # tissue floor
    c.move_to(-80, H + 100); c.line_to(-80, 1270); c.curve_to(280, 1205, 800, 1205, W + 80, 1270); c.line_to(W + 80, H + 100); c.close_path(); fill_stroke(c, "#EE7F95", OWb)
    c.move_to(-80, 1300); c.curve_to(280, 1235, 800, 1235, W + 80, 1300); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(12); c.stroke()
    for k in range(26):
        ellipse(c, (k * 173) % 1080, 1400 + (k * 97) % 480, 22, 15); c.set_source_rgba(*hexc(TONG_D, 0.35)); c.fill()
    c.move_to(*NERVE[0]); [c.line_to(*p) for p in NERVE[1:4]]; p_ = c.copy_path(); stroke(c, 40); c.append_path(p_); c.set_source_rgba(*hexc("#FFD98A")); c.set_line_width(24); c.stroke()
    ons = [ease((t - pl - 0.5 * k - 0.4) / 0.2) for k in range(3)]
    for k, (x, y) in enumerate(SENS): sensor(c, x, y, t, ons[k], k)
    # pain signals racing up the nerve
    if t > te:
        for k in range(6):
            q = (t - te) * 0.8 - k * 0.2
            if q < 0 or (t > co + 0.8): continue
            x, y = along(NERVE, q % 1); ellipse(c, x, y, 30, 30); c.set_source_rgba(1, 0.35, 0.1, 0.55); c.fill(); bolt(c, x, y, 1.25)
    # Pepper
    hy = PY if t > drop_t() else lerp(760, PY, (t / drop_t()) ** 2)
    pm = "shock" if t < po else "sass" if t < M2["start"] else "happy" if t < F3["start"] else "shock" if t < M3["start"] else "sass"
    pa = "up" if t < po else "point" if F2["start"] < t < F3["start"] or t > al else "idle"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    pepper_char(c, PX, hy - bob, 0.88, t, pm, (-0.8, -0.1), pa, squash=pulse(t, drop_t(), 0.08, 0.25))
    # capsaicin: pops out at "secret weapon", then plugs into the sensors
    for k, (x, y) in enumerate(SENS):
        g_ = back(min(1, (t - se - 0.12 * k) / 0.3)) if t > se + 0.12 * k else 0
        if g_ <= 0.02: continue
        hx, hy_ = 660 + 0.6 * 95 * k * 1.9, 880 - 30 * (k == 1) + 8 * math.sin(t * 5 + k)
        u = ease((t - pl - 0.5 * k) / 0.42); tx, ty = x, y - 80
        px = lerp(hx, tx, u); py = lerp(hy_, ty, u) - 150 * math.sin(math.pi * u)
        capsa(c, px, py, 46 * g_, t, rot=2 * math.pi * u)
    # hot soup memory
    sa = ease((t - so) / 0.3) * (1 - ease((t - F3["start"] + 0.1) / 0.25))
    if sa > 0.02:
        c.save(); c.translate(560, 560); c.scale(back(sa), back(sa))
        for (ax, ay, r) in ((-60, 130, 14), (-85, 95, 20)): ellipse(c, ax, ay, r, r); fill_stroke(c, "#FFFFFF", 6)
        ellipse(c, 0, 0, 125, 100); fill_stroke(c, "#FFFFFF", OWb)
        for k in range(3):
            c.move_to(-36 + 36 * k, -30); c.curve_to(-52 + 36 * k, -48, -20 + 36 * k, -58, -36 + 36 * k + 5 * math.sin(t * 6), -78); stroke(c, 6, (0.6, 0.6, 0.65))
        c.move_to(-78, -14); c.curve_to(-70, 72, 70, 72, 78, -14); c.close_path(); fill_stroke(c, "#4FA3D9", 7); ellipse(c, 0, -14, 78, 18); fill_stroke(c, "#FF9F45", 6); c.restore()
    # cooling water rains in
    if t > co + 0.1:
        for k in range(22):
            q = (t - co) * 1.0 + (k * 0.618) % 1; fa = q - (k * 0.618) % 1
            v = q % 1; y = 380 + 900 * v
            if fa * 900 < (y - 380) - 60 : continue
            wdrop(c, (k * 211) % 1060 + 10, y, 15 + (k % 3) * 4, min(1, (1 - v) * 6))
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 145
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < F2["start"] - 0.1: tag(im, "INSIDE YOUR MOUTH", 540, 290, 50, (255, 225, 77))
        elif t < M2["start"] - 0.1: tag(im, "CAPSAICIN = THE TRICKSTER", 540, 290, 46, (255, 160, 60))
        elif t < so: tag(im, "PLUGS INTO HEAT SENSORS", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        elif t < F3["start"]: tag(im, "SAME SENSORS AS HOT SOUP", 540, 290, 46, (127, 208, 247))
        elif t < M3["start"]: tag(im, "FALSE ALARM TO THE BRAIN!", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        elif t < co: tag(im, "THE BRAIN IS FOOLED", 540, 290, 50, (255, 225, 77))
        else: tag(im, "COOLING SYSTEM: ON", 540, 290, 52, (127, 208, 247))
        if t > 2.7: tag(im, "BRAIN", BRX + 150, 790, 30, (255, 255, 255))
        if t > M2["start"] - 0.1: tag(im, "HEAT SENSORS", 330, 1396, 32, (255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person eating something spicy ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st); sw_, nr, ey = wtime("F4", "sweats", 0.25) - 0.15, wtime("F4", "nose", 0.45), wtime("F4", "eyes", 0.75)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgb(0, *hexc("#FFB65C")[:3]); g.add_color_stop_rgb(1, *hexc("#FFE0A3")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(540, 980)
    for k in range(14):
        a = k * math.pi / 7 + t * 0.15; c.move_to(0, 0); c.arc(0, 0, 1500, a, a + 0.2); c.close_path(); c.set_source_rgba(1, 1, 1, 0.16); c.fill()
    c.restore()
    for k in (0, 2):  # hanging lamps
        x = 250 + 290 * k; c.move_to(x, -40); c.line_to(x, 330); stroke(c, 7); c.move_to(x - 62, 400); c.curve_to(x - 50, 320, x + 50, 320, x + 62, 400); c.close_path(); fill_stroke(c, "#D6453A", 7)
    sh = 5 * math.sin(t * 40) * ease(u * 2); hx, hy, s = 540 + sh, 950, 1.45
    # body
    c.move_to(190, 1500); c.curve_to(200, 1240, 330, 1170, 460, 1160); c.line_to(620, 1160); c.curve_to(750, 1170, 880, 1240, 890, 1500); c.close_path(); fill_stroke(c, "#3FA796", OWb)
    rrect(c, 485, 1095, 110, 100, 30); fill_stroke(c, dark(R.SKIN, 0.92), OWb)
    # steam from the ears
    for side in (-1, 1):
        for k in range(3):
            ph = (t * 1.3 + k / 3) % 1; r = 24 + 40 * ph; ellipse(c, hx + side * (190 + 130 * ph), hy - 30 * ph, r, r * 0.8); c.set_source_rgba(1, 1, 1, 0.9 * (1 - ph)); c.fill()
    c.save(); c.translate(hx, hy); c.rotate(0.02 * math.sin(t * 9)); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, "#F08A6C", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), "#FF9C80", lw=6, hl=False)
    c.move_to(-126, -8); c.curve_to(-150, -120, -90, -175, 0, -172); c.curve_to(90, -175, 150, -120, 126, -8)
    c.curve_to(112, -70, 60, -100, 10, -84); c.curve_to(-40, -106, -105, -76, -126, -8); c.close_path(); fill_stroke(c, "#2B1D16", 6)
    tear = ease((t - ey) / 0.2)
    for side in (-1, 1):
        ellipse(c, side * 48, -8, 27, 30); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 48, 0, 13, 14); c.set_source_rgba(*hexc("#3A2116")); c.fill(); ellipse(c, side * 48 - 5, -6, 5, 5); c.set_source_rgb(1, 1, 1); c.fill()
        if tear > 0: ellipse(c, side * 48, 18, 22 * tear, 7); c.set_source_rgba(*hexc("#7FD0F7")); c.fill()
        c.move_to(side * 30, -58); c.line_to(side * 70, -44); stroke(c, 6)
        ellipse(c, side * 78, 38, 26, 16); c.set_source_rgba(1, 0.2, 0.15, 0.5); c.fill()
    ellipse(c, 0, 30, 17, 12); fill_stroke(c, "#F0705A", 5)
    op = 22 + 5 * math.sin(t * 12)
    ellipse(c, 0, 80, 36, op); c.set_source_rgba(*hexc("#5C1020")); c.fill_preserve(); stroke(c, 6)
    def tg(cc): cc.move_to(-22, 84); cc.curve_to(-26, 130, 26, 130, 22, 84); cc.close_path()
    tg(c); fill_stroke(c, TONG, 5)
    c.restore()
    # sweat, runny nose, tears arrive with the words
    if t > sw_:
        for k in range(8):
            v = ((t - sw_) * 0.9 + k * 0.37) % 1
            if (t - sw_) * 0.9 < v - 0.35: continue
            sx = -1 if k % 2 else 1; x0 = hx + sx * (60 + 33 * (k // 2)); wdrop(c, x0 + sx * 18 * v, hy - 125 + 11 * k + 170 * v, 13 + k % 3 * 2, min(1, (1 - v) * 4))
    if t > nr:
        e = ease((t - nr) / 0.4)
        for side in (-1, 1):
            ln_ = 46 * e + 8 * math.sin(t * 8); x = hx + side * 12
            c.move_to(x - 7, hy + 52); c.line_to(x - 8, hy + 52 + ln_); c.arc_negative(x, hy + 52 + ln_, 9, math.pi, 0); c.line_to(x + 7, hy + 52); c.close_path(); fill_stroke(c, "#A9E3F7", 4)
    if t > ey:
        for k in range(6):
            side = -1 if k % 2 else 1; v = ((t - ey) * 1.4 + k / 6) % 1; wdrop(c, hx + side * (84 + 20 * v), hy + 30 + 190 * v, 15, min(1, (1 - v) * 4))
    # bowl of fiery noodles
    c.rectangle(-60, 1410, W + 120, 700); fill_stroke(c, "#A8643A", OWb)
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1; ellipse(c, 400 + 140 * k + 14 * math.sin(t * 3 + k), 1230 - 100 * ph, 26 + 24 * ph, 20 + 18 * ph); c.set_source_rgba(1, 1, 1, 0.5 * (1 - ph)); c.fill()
    c.move_to(290, 1290); c.curve_to(320, 1480, 760, 1480, 790, 1290); c.close_path(); fill_stroke(c, "#2E6FB5", OWb)
    ellipse(c, 540, 1290, 250, 46); fill_stroke(c, "#E23B22", OWb)
    for k in range(5): c.move_to(370 + 60 * k, 1300); c.curve_to(390 + 60 * k, 1262, 420 + 60 * k, 1262, 440 + 60 * k, 1302); stroke(c, 14); c.move_to(370 + 60 * k, 1300); c.curve_to(390 + 60 * k, 1262, 420 + 60 * k, 1262, 440 + 60 * k, 1302); stroke(c, 8, (1, 0.85, 0.45))
    def labs(im):
        if t < nr: tag(im, "SWEATY FACE", 540, 300, 54, (127, 208, 247))
        elif t < ey: tag(im, "RUNNY NOSE", 540, 300, 54, (255, 225, 77))
        else: tag(im, "WATERY EYES", 540, 300, 54, (127, 208, 247))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": pepper_char(c, ax, 560 + rr * 0.95, rr / 215, t, "sass")
        else: tongue_char(c, ax, 560 + rr * 0.1, rr / 290, t, "worried")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

def bread(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    def br(cc): cc.move_to(-62, 75); cc.line_to(-62, -10); cc.curve_to(-105, -60, -60, -90, 0, -88); cc.curve_to(60, -90, 105, -60, 62, -10); cc.line_to(62, 75); cc.close_path()
    br(c); fill_stroke(c, "#C9823F", 8); c.save(); c.scale(0.8, 0.82); br(c); c.set_source_rgba(*hexc("#FBE3B0")); c.fill(); c.restore(); c.restore()

def mild(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    gloss(c, lambda cc: (cc.move_to(-58, -20), cc.curve_to(-70, -75, -20, -75, 0, -58), cc.curve_to(20, -75, 70, -75, 58, -20), cc.curve_to(62, 40, 40, 78, 0, 70), cc.curve_to(-40, 78, -62, 40, -58, -20), cc.close_path()), "#6CCB4E", lw=7)
    c.move_to(0, -58); c.curve_to(-2, -78, 4, -92, 14, -100); stroke(c, 18); c.move_to(0, -60); c.curve_to(-2, -78, 4, -90, 13, -97); stroke(c, 8, (0.3, 0.6, 0.2)); c.restore()

def glass(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    def gl(cc): cc.move_to(-52, -80); cc.line_to(-40, 75); cc.curve_to(-38, 84, 38, 84, 40, 75); cc.line_to(52, -80); cc.close_path()
    gl(c); c.set_source_rgba(0.75, 0.9, 0.97, 0.8); c.fill(); c.save(); gl(c); c.clip(); c.rectangle(-60, -42 + 3 * math.sin(t * 6), 120, 140); c.set_source_rgba(*hexc("#FFFFFF")); c.fill(); c.restore()
    gl(c); stroke(c, 7); c.restore()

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
    by = 1276 - bob
    ks = [wtime("M4", "milk", 0.08), wtime("M4", "bread", 0.6), wtime("M4", "start", 0.82)]
    tongue_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 600, by - 60
        if q == 0: glass(c, px, py, 0.95 * sc_, t)
        elif q == 1: bread(c, px, py, 0.85 * sc_)
        else: mild(c, px, py, 0.95 * sc_)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    pepper_char(c, 860, 1495 - hop, 0.84, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("hop"), drop_t() - 0.05, 0.4, 0.45)           # Pepper lands
    add(ext("climb"), secret_t(), 0.5, 0.25)              # capsaicin pops out
    for k in range(3):
        add(ext("slide"), plug_t() + 0.5 * k, 0.4, 0.28)  # capsaicin flies over
        add(ext("squeeze"), plug_t() + 0.5 * k + 0.36, 0.25, 0.3)  # and plugs in
    add(ext("climb"), tell_t(), 1.3, 0.3)                 # signals race up the nerve
    add(ext("slosh"), cool_t() + 0.1, 1.4, 0.35)          # cooling water rains in
    add(ext("slosh"), wtime("F4", "eyes", 0.75), 0.7, 0.2)  # tears
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFD54A")[:3]); g.add_color_stop_rgb(1, *hexc("#C62A1E")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.1); c.fill()
    c.restore(); t = 99.3
    for k in range(8): fire(c, 60 + 170 * k, 740, 1.5 + 0.5 * (k % 2), t, k)
    tongue_char(c, 330, 400, 0.85, t, "panic", look=(0.6, 0.1), arms="up", legs=False)
    for k in range(3): fire(c, 330 - 120 + 120 * k, 190 + 22 * abs(k - 1), 0.62, t, k)
    pepper_char(c, 880, 708, 0.56, t, "sass", look=(-1, -0.1), arms="point")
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

