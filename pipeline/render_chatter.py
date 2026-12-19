"""Organ Drama, self-drawn edition: 'Why do your teeth chatter?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "ch")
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

def snowfall(c, t, n=26, a=0.85, y0=0, y1=H):
    for k in range(n):
        v = (t * (0.08 + 0.03 * (k % 3)) + k * 0.618) % 1
        flake(c, (k * 211 + 40 * math.sin(t + k)) % W, y0 + (y1 - y0) * v, 10 + (k % 4) * 4, t * 0.8 + k, a)

def chat(t, t0, amt=1.0):
    """Teeth chatter opening 0..1 (fast)."""
    if t < t0: return 0.15
    return 0.15 + 0.85 * amt * abs(math.sin((t - t0) * 26))

# ---------------- characters ----------------
JAWC = "#F6E7C8"
GUM = "#F28C9A"
ICE = "#BFE8FF"

def jaw_body(cc):
    cc.move_to(-200, -250); cc.curve_to(-110, -290, 110, -290, 200, -250)
    cc.curve_to(245, -120, 240, 120, 205, 270); cc.curve_to(150, 335, -150, 335, -205, 270); cc.curve_to(-240, 120, -245, -120, -200, -250); cc.close_path()

def teeth_row(c, x, y, w, open_, s=1.0):
    """Upper + lower row of teeth with gums, the gap set by open_ (0..1)."""
    gap = 6 + 40 * open_; n = 6; tw = w / n
    rrect(c, x - w / 2 - 14, y - gap / 2 - 62, w + 28, 46, 20); fill_stroke(c, GUM, 6)
    rrect(c, x - w / 2 - 14, y + gap / 2 + 16, w + 28, 46, 20); fill_stroke(c, GUM, 6)
    c.rectangle(x - w / 2, y - gap / 2 - 10, w, gap + 20); c.set_source_rgba(*hexc("#5C1020")); c.fill()
    for k in range(n):
        tx = x - w / 2 + k * tw
        rrect(c, tx + 2, y - gap / 2 - 46, tw - 4, 46, 10); fill_stroke(c, "#FFFFFF", 5)
        rrect(c, tx + 2, y + gap / 2, tw - 4, 44, 10); fill_stroke(c, "#FFFFFF", 5)

def jaw_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, shiver=0.0, chatter=0.15, frost=0.0):
    """The Jaw: an ivory bone guy with a big set of teeth on his belly. Origin at his centre."""
    dx, dy = shake(t, 12 * shiver); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-370, 110 + sw), (370, -140 - abs(sw))
    elif arms == "up": la, ra = (-350, -170 + sw), (350, -170 - sw)
    elif arms == "point": la, ra = (-350, 150 + sw), (385, -60)
    elif arms == "hug": la, ra = (-120, 120 + 0.3 * sw), (120, 110 - 0.3 * sw)
    else: la, ra = (-350, 210 + sw), (350, 200 - sw)
    if legs:
        for side in (-1, 1): limb(c, [(side * 85, 300), (side * 92, 370), (side * 92, 420)], 26, JAWC)
        for side in (-1, 1): ellipse(c, side * 100, 428, 40, 18); fill_stroke(c, JAWC, OWb)
    gloss(c, jaw_body, JAWC, hl_pos=(0.24, 0.12))
    if frost > 0.02:
        c.save(); jaw_body(c); c.clip()
        g = cairo.LinearGradient(0, -300, 0, 0); g.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.75 * frost); g.add_color_stop_rgba(1, 0.75, 0.9, 1, 0); c.set_source(g); c.paint(); c.restore()
        for k in range(5): flake(c, -150 + 75 * k, -255 + 8 * math.sin(k), 18, k)
    teeth_row(c, 0, 175, 300, chatter)
    if arms == "hug": limb(c, [(-215, 40), (-200, 150), la], 26, JAWC, hand=True, hand_r=26); limb(c, [(215, 40), (200, 150), ra], 26, JAWC, hand=True, hand_r=26)
    else: limb(c, [(-215, 40), (-300, 100), la], 26, JAWC, hand=True, hand_r=26); limb(c, [(215, 40), (300, 100), ra], 26, JAWC, hand=True, hand_r=26)
    c.restore()
    hf_face(c, x, y - 85 * s, 1.05 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def snow_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0, melt=0.0):
    """Flurry the snowflake: an icy-blue snowflake girl with a round face and a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-215, -340 + sw), (215, -340 - sw)
    elif arms == "point": la, ra = (-235, -215 + sw), (225, -120)
    else: la, ra = (-215, -80 + sw), (215, -90 - sw)
    col = mixc(ICE, "#8FD3FF", melt)
    c.save(); c.translate(0, -165); c.rotate(0.15 * math.sin(t * 1.5))
    for k in range(6):  # six snowflake arms behind the round face
        c.save(); c.rotate(k * math.pi / 3 + math.pi / 6)
        c.move_to(-20, -60); c.line_to(-20, -175); c.curve_to(-20, -205, 20, -205, 20, -175); c.line_to(20, -60); c.close_path(); fill_stroke(c, col, 7)
        for side in (-1, 1):
            c.move_to(0, -130); c.line_to(side * 46, -168); stroke(c, 22); c.move_to(0, -130); c.line_to(side * 46, -168); c.set_source_rgba(*hexc(col)); c.set_line_width(10); c.stroke()
        c.restore()
    c.restore()
    limb(c, [(-110, -130), (-160, -110), la], 14, col, hand=True, hand_r=15)
    limb(c, [(110, -130), (160, -110), ra], 14, col, hand=True, hand_r=15)
    for side in (-1, 1): limb(c, [(side * 34, -40), (side * 38, 0), (side * 42, 22)], 14, col)
    gloss(c, lambda cc: ellipse(cc, 0, -165, 118, 112), col, hl_pos=(0.22, 0.18))
    c.translate(85, -268); c.rotate(0.3); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -175 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1, sweat=melt > 0.3); c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 230 * s * math.cos(a), y - 170 * s + 230 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

def muscle(c, x, y, w, h, sq, heat=0.0):
    """A muscle bundle that squeezes (sq 0..1) — shorter and fatter when it contracts."""
    ww = w * (1 - 0.22 * sq); hh = h * (1 + 0.3 * sq)
    if heat > 0.02:
        g = cairo.RadialGradient(x, y, 10, x, y, w * 0.9); g.add_color_stop_rgba(0, 1, 0.55, 0.1, 0.6 * heat); g.add_color_stop_rgba(1, 1, 0.55, 0.1, 0)
        c.set_source(g); c.arc(x, y, w * 0.9, 0, 2 * math.pi); c.fill()
    def mp(cc): cc.move_to(x - ww / 2, y); cc.curve_to(x - ww / 3, y - hh / 2, x + ww / 3, y - hh / 2, x + ww / 2, y); cc.curve_to(x + ww / 3, y + hh / 2, x - ww / 3, y + hh / 2, x - ww / 2, y); cc.close_path()
    gloss(c, mp, mixc("#D9485B", "#FF6A3D", heat), lw=7, hl=True)
    for k in (-1, 0, 1):
        c.move_to(x - ww * 0.38, y + k * hh * 0.18); c.curve_to(x - ww * 0.1, y + k * hh * 0.26, x + ww * 0.1, y + k * hh * 0.26, x + ww * 0.38, y + k * hh * 0.18)
        c.set_source_rgba(0.55, 0.1, 0.15, 0.5); c.set_line_width(4); c.stroke()
    for side in (-1, 1):
        rrect(c, x + side * (ww / 2 + 22) - 22, y - 10, 44, 20, 10); fill_stroke(c, "#F6E7C8", 5)

def thermostat(c, x, y, s, t, level, alarm=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    if alarm and math.sin(t * 16) > 0:
        g = cairo.RadialGradient(0, 0, 40, 0, 0, 150); g.add_color_stop_rgba(0, 0.3, 0.7, 1, 0.7); g.add_color_stop_rgba(1, 0.3, 0.7, 1, 0); c.set_source(g); c.arc(0, 0, 150, 0, 2 * math.pi); c.fill()
    gloss(c, lambda cc: ellipse(cc, 0, 0, 80, 80), "#FFFFFF", lw=7, hl=False)
    c.arc(0, 0, 60, math.pi * 0.75, math.pi * 1.25); c.set_source_rgba(*hexc("#3FA9F5")); c.set_line_width(16); c.stroke()
    c.arc(0, 0, 60, math.pi * 1.25, math.pi * 1.75); c.set_source_rgba(*hexc("#7ED957")); c.set_line_width(16); c.stroke()
    c.arc(0, 0, 60, math.pi * 1.75, math.pi * 2.25); c.set_source_rgba(*hexc("#FF6A3D")); c.set_line_width(16); c.stroke()
    a = math.pi * (0.8 + 1.4 * level); c.move_to(0, 0); c.line_to(52 * math.cos(a), 52 * math.sin(a)); stroke(c, 8)
    ellipse(c, 0, 0, 11, 11); fill_stroke(c, "#333333", 4); c.restore()

def heat_wave(c, x, y, t, k, a):
    if a <= 0.02: return
    ph = (t * 0.9 + k * 0.33) % 1
    c.move_to(x, y - 160 * ph)
    for j in range(4): c.rel_curve_to(14, -14, -14, -26, 0, -40)
    c.set_source_rgba(1, 0.5, 0.15, a * (1 - ph)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------------- timings ----------------
def land_t(): return 0.9
def felt_t(): return wtime("M1", "felt", 0.7)
def therm_t(): return wtime("F2", "thermostat", 0.15)
def squeeze_t(): return wtime("M2", "squeeze", 0.5)
def heat_t(): return wtime("F3", "make", 0.4)
def shiver_t(): return wtime("M3", "shiver", 0.35)
def clacks():
    ws = [w[1] for w in LN["M3"].get("words", []) if w[0].lower().startswith("clack")]
    return ws if len(ws) == 3 else [LN["M3"]["start"] + LN["M3"]["dur"] * f for f in (0.72, 0.82, 0.92)]

JX, JY, JS = 280, 900, 0.62
BRX, BRY = 790, 610
NERVE = [(790, 700), (760, 820), (660, 960), (560, 1120), (540, 1200)]
MUS = [(160, 1250), (400, 1250), (660, 1250), (910, 1250)]
GX, GY = 840, 1135

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    ft, th, sq, ht, sh = felt_t(), therm_t(), squeeze_t(), heat_t(), shiver_t(); ck = clacks()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - sh) / 2)
    c.translate(W / 2, H * 0.5); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    warm = ease((t - ht) / 1.5)
    tissue_bg(c, t, top=mixc("#2C557F", "#7E2438", warm * 0.7), bot=mixc("#5E95C4", "#B44A58", warm * 0.7))
    frost = 1 - 0.7 * warm
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0.85, 0.95, 1, 0.35 * frost); g.add_color_stop_rgba(0.25, 0.85, 0.95, 1, 0); c.set_source(g); c.paint()
    snowfall(c, t, 22, 0.75 * frost)
    # nerve from the brain down to the muscles
    c.move_to(*NERVE[0]); [c.line_to(*p) for p in NERVE[1:]]
    c.set_line_join(cairo.LINE_JOIN_ROUND); p_ = c.copy_path(); stroke(c, 36); c.append_path(p_); c.set_source_rgba(*hexc("#FFD98A")); c.set_line_width(20); c.stroke()
    c.move_to(MUS[0][0], 1200); c.line_to(MUS[-1][0], 1200); p_ = c.copy_path(); stroke(c, 36); c.append_path(p_); c.set_source_rgba(*hexc("#FFD98A")); c.set_line_width(20); c.stroke()
    # brain + thermostat
    on = th < t < sq + 1.0
    bm = "happy" if t < ft else "shock" if t < th else "panic" if t < sq else "happy"
    brain_char(c, BRX, BRY + 5 * math.sin(t * 2.6), 0.4, t, bm, (-0.6, 0.6), "up" if on else "idle", shiver=0.4 if ft < t < sq else 0)
    lvl = 0.5 - 0.42 * ease((t - ft) / 0.6) + 0.35 * ease((t - ht) / 2.5)
    thermostat(c, BRX + 200, BRY - 90, 0.75, t, lvl, alarm=th < t < sq)
    # go signals racing down the nerve
    if t > sq - 0.6:
        for k in range(5):
            q = (t - sq + 0.6) * 0.9 - k * 0.22
            if q < 0 or q > 1: continue
            x, y = along(NERVE, q); ellipse(c, x, y, 28, 28); c.set_source_rgba(1, 0.9, 0.3, 0.6); c.fill(); bolt(c, x, y, 1.1)
    # muscles: squeeze + relax super fast once the order arrives; heat rises from them
    for k, (mx, my) in enumerate(MUS):
        s_ = abs(math.sin((t - sq) * 22 + k)) if t > sq else 0
        muscle(c, mx, my + (6 * math.sin(t * 40 + k) if t > sq else 0), 210, 110, s_, warm)
        for j in range(2): heat_wave(c, mx - 30 + 60 * j, my - 70, t, k * 2 + j, warm)
    # the Jaw
    if t < M1["start"]: em, ar = "shock", "hug"
    elif t < F2["start"]: em, ar = "worried", "point"
    elif t < M2["start"]: em, ar = "panic", "hug"
    elif t < F3["start"]: em, ar = "happy", "point"
    elif t < M3["start"]: em, ar = "happy", "idle"
    else: em, ar = "worried", "hug"
    ch = chat(t, sh) if t > sh else (0.15 + 0.12 * abs(math.sin(t * 20)) if t > ft else 0.15)
    for tc in ck:
        if tc - 0.05 < t < tc + 0.18: ch = 0.0 if t < tc + 0.05 else 1.0
    jaw_char(c, JX, JY + 6 * math.sin(t * 2.4), JS, t, em, (0.7, 0.1), ar, shiver=0.25 if ft < t < sh else (0.8 if t > sh else 0), chatter=ch, frost=frost)
    # Flurry floats down and lands, then shivers along / melts a little in the heat
    if t < land_t(): fx, fy = GX - 60 * math.sin(t * 4), lerp(380, GY, ease(t / land_t()))
    else: fx, fy = GX, GY
    pm = "happy" if t < M1["start"] else "sass" if t < F2["start"] else "panic" if t < M2["start"] else "happy" if t < F3["start"] else "shock" if t < M3["start"] else "sass"
    pa = "up" if t < land_t() + 0.4 or F2["start"] < t < M2["start"] else "point" if F3["start"] < t < M3["start"] else "idle"
    bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    snow_char(c, fx, fy - bob, 0.62, t, pm, (-0.8, -0.1), pa, squash=pulse(t, land_t(), 0.08, 0.25), rot=0.3 * math.sin(t * 3) * (1 - ease(t / land_t())), melt=warm)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 145
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < F2["start"] - 0.1: tag(im, "INSIDE YOUR HEAD", 540, 290, 50, (127, 208, 247))
        elif t < M2["start"] - 0.1: tag(im, "BRAIN THERMOSTAT: TOO COLD!", 540, 290, 44, (127, 208, 247))
        elif t < F3["start"] - 0.1: tag(im, "MUSCLES SQUEEZE + RELAX FAST", 540, 290, 42, (231, 76, 60), (255, 255, 255))
        elif t < M3["start"] - 0.1: tag(im, "MOVING MUSCLES = HEAT", 540, 290, 48, (255, 160, 60))
        else: tag(im, "JAW MUSCLES SHIVER TOO", 540, 290, 48, (255, 225, 77))
        if t > F3["start"] - 0.1:  # body-heater meter
            d = ImageDraw.Draw(im); f = mont(28); lv = ease((t - ht) / 3.0)
            d.text((90, 378), "BODY HEATER", font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
            d.rounded_rectangle((330, 375, 990, 420), radius=22, fill=(255, 255, 255), outline=(0, 0, 0), width=6)
            if lv > 0.02: d.rounded_rectangle((336, 381, 336 + int(648 * lv), 414), radius=17, fill=(255, 106, 61))
        if t > M1["start"] + 0.3: tag(im, "BRAIN", BRX - 10, 760, 30, (255, 255, 255))
        if t > M2["start"]: tag(im, "MUSCLES", 540, 1352, 32, (255, 255, 255))
        for tc in ck:
            if tc + 0.01 < t < tc + 0.5:
                u = (t - tc) / 0.5; hic_text(im, JX + 40 + 120 * ck.index(tc), 640 - 50 * u, max(20, int(80 * back(min(1, u * 3)))), 1 - u, "CLACK!", (255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person shivering in the snow ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgb(0, *hexc("#6FA8DC")[:3]); g.add_color_stop_rgb(1, *hexc("#D6ECFA")[:3]); c.set_source(g); c.paint()
    for k in range(3):  # snowy hills
        c.move_to(-60, 1320 - 60 * k); c.curve_to(300, 1180 - 60 * k, 700, 1300 - 60 * k, W + 60, 1200 - 60 * k); c.line_to(W + 60, H); c.line_to(-60, H); c.close_path()
        fill_stroke(c, ("#FFFFFF", "#EAF6FF", "#D9EEFB")[2 - k], 6)
    sh = 7 * math.sin(t * 48); hx, hy, s = 540 + sh, 930, 1.35
    c.move_to(230, 1500); c.curve_to(240, 1240, 360, 1170, 470, 1160); c.line_to(610, 1160); c.curve_to(720, 1170, 840, 1240, 850, 1500); c.close_path(); fill_stroke(c, "#E0533A", OWb)
    for side in (-1, 1):  # arms hugging himself
        limb(c, [(540 + side * 250, 1260), (540 + side * 230, 1360), (540 - side * 90 + sh, 1330)], 64, "#E0533A")
        ellipse(c, 540 - side * 90 + sh, 1330, 34, 34); fill_stroke(c, "#4A90D9", 6)
    c.save(); c.translate(hx, hy); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, "#F7A8A0", 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    # beanie
    c.move_to(-126, -30); c.curve_to(-140, -150, -60, -185, 0, -182); c.curve_to(60, -185, 140, -150, 126, -30); c.close_path(); fill_stroke(c, "#4A90D9", 6)
    rrect(c, -132, -58, 264, 40, 18); fill_stroke(c, "#FFFFFF", 6); ellipse(c, 0, -190, 30, 30); fill_stroke(c, "#FFFFFF", 6)
    for side in (-1, 1):
        ellipse(c, side * 48, 0, 25, 28); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 48, 6, 12, 13); c.set_source_rgba(*hexc("#3A2116")); c.fill(); ellipse(c, side * 48 - 4, 1, 4, 4); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(side * 28, -40); c.line_to(side * 70, -30); stroke(c, 6)
        ellipse(c, side * 78, 40, 24, 14); c.set_source_rgba(1, 0.3, 0.35, 0.55); c.fill()
    ellipse(c, 0, 34, 15, 11); fill_stroke(c, "#F28080", 5)
    c.restore()
    c.save(); c.translate(hx, hy + 112); c.scale(0.5, 0.5); teeth_row(c, 0, 0, 150, chat(t, st)); c.restore()
    # scarf
    c.move_to(400, 1140); c.curve_to(470, 1180, 610, 1180, 680, 1140); stroke(c, 60); c.move_to(400, 1140); c.curve_to(470, 1180, 610, 1180, 680, 1140); c.set_source_rgba(*hexc("#FFD24A")); c.set_line_width(46); c.stroke()
    for k in range(3):  # frosty breath puffs
        ph = (t * 1.1 + k / 3) % 1; ellipse(c, hx + 120 + 140 * ph, hy + 110 - 40 * ph, 22 + 34 * ph, 18 + 26 * ph); c.set_source_rgba(1, 1, 1, 0.85 * (1 - ph)); c.fill()
    snowfall(c, t, 30, 0.95)
    for side in (-1, 1):  # shiver lines
        for j in range(3): c.move_to(hx + side * (210 + 22 * j), hy - 50 + 30 * j); c.line_to(hx + side * (232 + 22 * j), hy - 30 + 30 * j); stroke(c, 6, (1, 1, 1))
    def labs(im):
        tag(im, "BODY HEATER: ON", 540, 300, 54, (255, 160, 60))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": snow_char(c, ax, 560 + rr * 1.05, rr / 235, t, "happy")
        else: jaw_char(c, ax, 560 + rr * 0.35, rr / 270, t, "happy", chatter=chat(t, st, 0.6))
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def sweater(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-40, -70); c.line_to(-95, -50); c.line_to(-125, 30); c.line_to(-90, 42); c.line_to(-70, -5); c.line_to(-70, 75); c.line_to(70, 75); c.line_to(70, -5)
    c.line_to(90, 42); c.line_to(125, 30); c.line_to(95, -50); c.line_to(40, -70); c.curve_to(25, -45, -25, -45, -40, -70); c.close_path(); fill_stroke(c, "#E0533A", 7)
    for k in range(3): c.move_to(-60, -10 + 28 * k); c.line_to(60, -10 + 28 * k); stroke(c, 6, (1, 0.85, 0.4))
    c.restore()

def mug(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        c.move_to(-30 + 30 * k, -75); c.curve_to(-46 + 30 * k, -95, -14 + 30 * k, -105, -30 + 30 * k + 6 * math.sin(t * 6 + k), -128); stroke(c, 6, (0.95, 0.95, 0.95))
    c.arc(70, 0, 30, -math.pi / 2, math.pi / 2); stroke(c, 22); c.arc(70, 0, 30, -math.pi / 2, math.pi / 2); c.set_source_rgba(*hexc("#4A90D9")); c.set_line_width(10); c.stroke()
    rrect(c, -65, -65, 130, 140, 24); fill_stroke(c, "#4A90D9", 7); ellipse(c, 0, -60, 58, 12); fill_stroke(c, "#8B5A2B", 5); c.restore()

def shoe(c, x, y, s, t):
    c.save(); c.translate(x, y + 10 * math.sin(t * 8)); c.scale(s, s); c.rotate(-0.15)
    c.move_to(-90, 30); c.line_to(-80, -40); c.curve_to(-40, -40, -10, -10, 30, -5); c.curve_to(80, 0, 100, 15, 100, 40); c.close_path(); fill_stroke(c, "#2ECC71", 7)
    rrect(c, -95, 30, 200, 24, 10); fill_stroke(c, "#FFFFFF", 6)
    for k in range(3): c.move_to(-130 - 20 * k, -20 + 22 * k); c.line_to(-110 - 20 * k, -20 + 22 * k); stroke(c, 7)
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
    by = 1270 - bob
    ks = [wtime("M4", "add", 0.05), wtime("M4", "sip", 0.4), wtime("M4", "keep", 0.65)]
    jaw_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 620, by - 60
        if q == 0: sweater(c, px, py, 0.95 * sc_, t)
        elif q == 1: mug(c, px, py, 0.9 * sc_, t)
        else: shoe(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    snow_char(c, 860, 1495 - hop, 0.66, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("slide"), 0.1, 0.8, 0.2)                      # Flurry floats down
    add(ext("hop"), land_t() - 0.05, 0.4, 0.45)           # and lands
    add(ext("climb"), squeeze_t() - 0.6, 1.0, 0.28)       # signals race down the nerve
    for k in range(4): add(ext("squeeze"), squeeze_t() + 0.28 * k, 0.22, 0.25)  # muscles squeeze fast
    for tc in clacks(): add(ext("hop"), tc, 0.18, 0.4)    # teeth clack together
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#E8F6FF")[:3]); g.add_color_stop_rgb(1, *hexc("#2C6FB5")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    for k in range(18): flake(c, (k * 173) % TW, (k * 97) % TH, 14 + (k % 3) * 6, k)
    jaw_char(c, 270, 360, 0.75, t, "panic", look=(0.6, 0.1), arms="hug", chatter=1.0, frost=1.0)
    snow_char(c, 600, 690, 0.55, t, "sass", look=(-1, -0.1), arms="point")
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

