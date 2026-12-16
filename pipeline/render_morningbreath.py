"""Organ Drama, self-drawn edition: 'Why do you get morning breath?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "mb")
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
SPIT = "#7FD0F7"

def brain_body(cc):  # tongue silhouette: tall rounded slab, wider at the base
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
    gloss(c, brain_body, TONG, hl_pos=(0.24, 0.12))
    c.save(); brain_body(c); c.clip()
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

def spit_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Spit: a shiny water-drop girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-190, -290 + sw), (190, -290 - sw)
    elif arms == "point": la, ra = (-235, -190 + sw), (195, -90)
    elif arms == "nose": la, ra = (-200, -80 + sw), (205, -230 - abs(sw))
    else: la, ra = (-200, -80 + sw), (200, -90 - sw)
    limb(c, [(-120, -130), (-160, -115), la], 15, SPIT, hand=True, hand_r=16)
    limb(c, [(120, -130), (160, -115), ra], 15, SPIT, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 48, -20), (side * 50, 4), (side * 52, 24)], 15, SPIT)
    def dp(cc):
        cc.move_to(14, -345); cc.curve_to(30, -270, 136, -215, 136, -125); cc.curve_to(136, -45, 75, -2, 0, -2)
        cc.curve_to(-75, -2, -136, -45, -136, -125); cc.curve_to(-136, -215, -20, -260, 14, -345); cc.close_path()
    gloss(c, dp, SPIT, hl_pos=(0.2, 0.42))
    c.translate(48, -262); c.rotate(0.35); c.scale(0.55, 0.55)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, -138 * s * (1 - 0.2 * squash), 0.86 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 165 * s * math.cos(a), y - 150 * s + 165 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

def germ(c, x, y, r, t, k=0, hat=0.0, chomp=False):
    col = ("#8EDB5A", "#B58CF0", "#F5B93D")[k % 3]
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(t * 7 + k)); c.scale(r / 40, r / 40)
    for j in range(9):
        a = j * 2 * math.pi / 9 + 0.2; c.move_to(34 * math.cos(a), 34 * math.sin(a)); c.line_to(50 * math.cos(a), 50 * math.sin(a))
    c.set_line_cap(cairo.LINE_CAP_ROUND); stroke(c, 8)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 38, 36), col, lw=6, hl=False)
    for side in (-1, 1):
        ellipse(c, side * 13, -8, 10, 12); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 3)
        ellipse(c, side * 13 + 2, -6, 5, 6); c.set_source_rgb(0, 0, 0); c.fill()
    op = abs(math.sin(t * 11 + k)) if chomp else 0.45
    c.save(); c.translate(0, 12); c.scale(1, 0.25 + 0.9 * op); c.arc(0, 0, 14, 0, math.pi); c.close_path(); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); c.restore(); stroke(c, 3)
    if hat > 0.02:
        c.save(); c.translate(0, -32); c.scale(hat, hat); c.move_to(-18, 4); c.line_to(0, -42); c.line_to(18, 4); c.close_path(); fill_stroke(c, ("#FF5FA2", "#FFE14D", "#4FB7F0")[k % 3], 5)
        ellipse(c, 0, -44, 7, 7); fill_stroke(c, "#FFFFFF", 3); c.restore()
    c.restore()

def stink(c, x, y, s, t, a=1.0, seed=0):
    """Green stinky cloud."""
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    pts = [(-52, 8, 34), (-18, -20, 40), (28, -14, 38), (58, 12, 30), (8, 18, 38)]
    for lw in (1, 0):
        for j, (px, py, r) in enumerate(pts):
            ellipse(c, px, py + 4 * math.sin(t * 3 + j + seed), r + 7 * lw, r + 7 * lw)
            c.set_source_rgba(*(hexc("#3E7A1E", a) if lw else hexc("#B5E36B", a))); c.fill()
    for j in (-1, 1):  # swirl lines
        c.move_to(j * 24 - 12, 4); c.curve_to(j * 24 - 4, -12, j * 24 + 4, 20, j * 24 + 12, 4); c.set_source_rgba(*hexc("#3E7A1E", a)); c.set_line_width(6); c.stroke()
    c.restore()

def cub(P, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; cc = 3 * (1 - u) * u * u; d = u ** 3
    return (a * P[0][0] + b * P[1][0] + cc * P[2][0] + d * P[3][0], a * P[0][1] + b * P[1][1] + cc * P[2][1] + d * P[3][1])

def water_gauge(c, x, y, w, h, lev, t):
    rrect(c, x - w / 2, y, w, h, w / 2); fill_stroke(c, "#3A1526", OWb)
    c.save(); rrect(c, x - w / 2 + 8, y + 8, w - 16, h - 16, w / 2 - 8); c.clip()
    lv = y + h - 8 - (h - 16) * lev
    c.rectangle(x - w, lv + 3 * math.sin(t * 6), 2 * w, h); c.set_source_rgba(*hexc("#F0433A" if lev < 0.25 else "#4FB7F0")); c.fill()
    c.rectangle(x - w / 2 + 16, y, 10, h); c.set_source_rgba(1, 1, 1, 0.3); c.fill(); c.restore()
    for k in range(1, 4): c.move_to(x + w / 2 - 24, y + h * k / 4); c.line_to(x + w / 2, y + h * k / 4); stroke(c, 5, (1, 1, 1))

def tooth(c, x, y, w, h, up):
    """One tooth; y = gum line; up=True grows upwards (lower jaw)."""
    d = -1 if up else 1
    def tp(cc):
        cc.move_to(x - w / 2, y - d * 20); cc.line_to(x - w / 2, y + d * h * 0.7); cc.curve_to(x - w / 2, y + d * h * 1.05, x - w * 0.1, y + d * h, x, y + d * h * 0.94)
        cc.curve_to(x + w * 0.1, y + d * h, x + w / 2, y + d * h * 1.05, x + w / 2, y + d * h * 0.7); cc.line_to(x + w / 2, y - d * 20); cc.close_path()
    tp(c); g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.93, 0.9, 0.8); c.set_source(g); c.fill_preserve(); stroke(c, OWb)

def drop(c, x, y, r):
    c.move_to(x, y - 2 * r); c.curve_to(x + r * 0.4, y - r, x + r, y - r * 0.5, x + r, y); c.arc(x, y, r, 0, math.pi)
    c.curve_to(x - r, y - r * 0.5, x - r * 0.4, y - r, x, y - 2 * r); c.close_path(); fill_stroke(c, SPIT, 5)

def crumb(c, x, y, r, k=0):
    c.save(); c.translate(x, y); c.rotate(k * 1.3); rrect(c, -r, -r * 0.75, 2 * r, 1.5 * r, r * 0.5); fill_stroke(c, ("#D9924A", "#6FBF4B", "#E5683E")[k % 3], 5); c.restore()

# ---------------- timings ----------------
def drop_t(): return 0.4
def less_t(): return wtime("M2", "less", 0.45)
def rinse_t(): return wtime("M2", "rinses", 0.78)
def party_t(): return wtime("F3", "threw", 0.3)
def eat_t(): return wtime("M3", "eat", 0.12)
def gas_t(): return wtime("M3", "let", 0.42)

TX, TY, TS = 385, 905, 0.98
LX = [75 + 132 * k for k in range(9)]
def ltop(x): return 1245 + 70 * ((x - 540) / 540) ** 2 - 4  # biting edge of the lower teeth
# germ homes: tongue shoulders / head, then tooth tops
GERMS = [(245, 660, 40), (520, 655, 42), (382, 632, 34), (190, 800, 33), (588, 800, 35), (75, 1262, 40), (339, 1212, 38), (603, 1208, 40), (950, 1238, 38), (470, 1205, 36), (207, 1225, 36), (1065, 1262, 36)]
CRUMBS = [(141, 1290), (273, 1268), (405, 1256), (537, 1250), (669, 1252), (1000, 1296)]

# ---------------- scene 1: inside the mouth ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    le, ri, pa, ea, ga = less_t(), rinse_t(), party_t(), eat_t(), gas_t()
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - M3["start"]) / 2)
    c.translate(W / 2, H * 0.48); c.scale(z, z); c.translate(-W / 2, -H * 0.48)
    night = ease((t - M2["start"] + 0.1) / 0.5) * (1 - ease((t - M3["start"] + 0.1) / 0.5))
    party = ease((t - pa + 0.2) / 0.3) * (1 - ease((t - M3["start"] + 0.1) / 0.4))
    tissue_bg(c, t, top="#8E2A3E", bot="#5A1428")
    # throat + uvula
    ellipse(c, 600, 800, 330, 330); c.set_source_rgba(*hexc("#4A0F22")); c.fill_preserve(); stroke(c, OWb)
    ellipse(c, 600, 850, 230, 240); c.set_source_rgba(*hexc("#26060F")); c.fill()
    sw = 12 * math.sin(t * 2.2)
    def uv(cc): cc.move_to(530, 470); cc.curve_to(560, 520, 570 + sw, 560, 574 + sw, 600); cc.curve_to(572 + sw, 660, 632 + sw, 660, 628 + sw, 600); cc.curve_to(630 + sw, 560, 642, 520, 672, 470); cc.close_path()
    gloss(c, uv, "#E0607A", hl=False)
    # upper jaw: teeth then gum
    for x in LX:
        yy = 452 - 55 * ((x - 540) / 540) ** 2; tooth(c, x, yy - 30, 124, 120, False)
    c.move_to(-80, -60); c.line_to(W + 80, -60); c.line_to(W + 80, 372); c.curve_to(800, 462, 280, 462, -80, 372); c.close_path(); fill_stroke(c, "#EE8296", OWb)
    c.move_to(-80, 330); c.curve_to(280, 420, 800, 420, W + 80, 330); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(12); c.stroke()
    # saliva tap (gland opening) dripping: fast by day, hardly at all at night
    tapx, tapy = 830, 520
    lev = 0.1 if t < M2["start"] else 0.85 - 0.75 * ease((t - le + 0.5) / 1.4)
    rate = 3.0 if M2["start"] < t < le - 0.3 else 0.5
    c.move_to(tapx - 34, tapy - 62); c.line_to(tapx - 26, tapy); c.line_to(tapx + 26, tapy); c.line_to(tapx + 34, tapy - 62); c.close_path(); fill_stroke(c, "#9DB4C4", OWb)
    rrect(c, tapx - 40, tapy - 8, 80, 22, 10); fill_stroke(c, "#C9D8E2", 7)
    for k in range(3 if rate > 1 else 1):
        u = (t * rate * 0.55 + k / 3) % 1; drop(c, tapx, tapy + 40 + 560 * u * u, 17 if rate > 1 else 12)
    def gas(behind):
        if t <= ga - 0.1: return
        for k in range(10):
            q = (t - ga + 0.1) * 0.5 - k * 0.09
            if q < 0: continue
            u = q % 1; gx, gy = GERMS[(k * 5) % 12][:2]
            if (150 < gx < 620) != behind: continue
            if behind: gx = lerp(gx, 120 if gx < 385 else 690, 0.75)
            stink(c, gx + 40 * math.sin(t * 1.5 + k), lerp(gy - 40, 560, u), 0.6 + 0.8 * u, t, 0.95 * math.sin(math.pi * u), k)
    gas(True)
    # the Tongue
    em = "worried" if t < F3["start"] else "panic" if t < M3["start"] else "worried"
    if M1["start"] < t < M1["start"] + 1.2: em = "happy"
    arms = "wave" if M1["start"] < t < M1["start"] + 1.4 else "shrug" if t < M2["start"] else "point" if t < ri else "up" if party > 0.3 else "shrug"
    sleepy = night > 0.5 and t < F3["start"]
    coat = 0.8 if t < M2["start"] - 0.1 else 0.15 + 0.75 * ease((t - ri + 0.4) / 1.4)
    tongue_char(c, TX, TY + 6 * math.sin(t * 2.4), TS, t, "happy" if sleepy and t < le else em, (0.7, 0.2), arms, shiver=0.3 * party, coat=coat)
    # lower jaw
    for x in LX: tooth(c, x, ltop(x) + 118, 124, 118, True)
    c.move_to(-80, H + 100); c.line_to(-80, 1410); c.curve_to(280, 1320, 800, 1320, W + 80, 1410); c.line_to(W + 80, H + 100); c.close_path(); fill_stroke(c, "#E87A90", OWb)
    c.move_to(-80, 1450); c.curve_to(280, 1360, 800, 1360, W + 80, 1450); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(12); c.stroke()
    # leftover food bits, eaten one by one
    for k, (x, y) in enumerate(CRUMBS):
        g_ = ease((t - ea - 0.35 * k - 0.3) / 0.35)
        if g_ < 1: crumb(c, x, y, 21 * (1 - g_), k)
    # germs: a few in the morning; last night's growth from 2 to a full party
    for k, (x, y, r) in enumerate(GERMS):
        if t < M2["start"] - 0.05: g_ = 1.0 if k in (0, 4, 5, 8) else 0
        else: g_ = 1.0 if k in (0, 5) else max(0, back(min(1, max(0, (t - ri + 0.45 - 0.13 * k) / 0.3))) if t > ri - 0.45 + 0.13 * k else 0)
        if g_ <= 0.02: continue
        jump = 34 * party * abs(math.sin(t * 7 + k * 1.1)); gx, gy = x, y - jump - 3 * math.sin(t * 4 + k)
        if t > M3["start"] and k >= 5: gx += 16 * math.sin(t * 5 + k)
        germ(c, gx, gy, r * g_, t, k, hat=party, chomp=ea < t < ga + 1)
    if night > 0.02:  # night light, the characters stay readable
        c.rectangle(-100, -100, W + 200, H + 200); c.set_source_rgba(0.07, 0.07, 0.32, 0.36 * night * (1 - 0.6 * party)); c.fill()
    if party > 0.02:
        for k in range(5):  # sweeping disco beams
            a = 1.57 + 0.55 * math.sin(t * 2.2 + k * 1.3) + (k - 2) * 0.16; col = ("#FF5FA2", "#FFE14D", "#4FB7F0", "#8EDB5A", "#B58CF0")[k]
            c.move_to(540, 470); c.line_to(540 + 1000 * math.cos(a - 0.07), 470 + 1000 * math.sin(a - 0.07)); c.line_to(540 + 1000 * math.cos(a + 0.07), 470 + 1000 * math.sin(a + 0.07)); c.close_path()
            c.set_source_rgba(*hexc(col, 0.33 * party)); c.fill()
        c.save(); c.translate(540, 500 - 110 * (1 - party)); ellipse(c, 0, 0, 62, 62); fill_stroke(c, "#D5DEE8", OWb); ellipse(c, 0, 0, 58, 58); c.clip()
        for i in range(-3, 4):
            for j in range(-3, 4):
                c.rectangle(i * 20 - 9 + (t * 30) % 20, j * 20 - 9, 17, 17); c.set_source_rgba(*hexc(("#FFFFFF", "#9CC9F0", "#F7B6D6", "#FFE89A")[int(i * 3 + j + t * 6) % 4])); c.fill()
        c.restore()
    # stinky gas: lingering at the start, pouring out when the germs eat
    if t < M2["start"]:
        a_ = 0.9 * (1 - ease((t - M2["start"] + 0.4) / 0.4))
        for k in range(4):
            u = (t * 0.28 + k / 4) % 1; stink(c, 120 + 60 * math.sin(t + k * 2) + (k % 2) * 530, 1130 - 520 * u, 0.75 + 0.5 * u, t, a_ * math.sin(math.pi * u), k)
    gas(False)
    # Spit drops in, lands on a tooth
    hx = 800; hy = ltop(800) + 6; s_ = 0.82; sq = pulse(t, drop_t(), 0.08, 0.25)
    if t < drop_t(): hy = lerp(760, hy, (t / drop_t()) ** 2)
    bob = 3 * math.sin(t * 3) + abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
    pm = "shock" if t < 2.0 else "sass" if t < F2["start"] - 0.2 else "worried" if t < F3["start"] else "shock" if t < M3["start"] else "worried"
    lk = (math.sin(t * 4.5), 0.2) if F2["start"] < t < M2["start"] else (-1, -0.2)
    spit_char(c, hx, hy - bob, s_, t, pm, look=lk, arms="up" if t < 0.7 else "point" if t < M1["start"] or F3["start"] < t < M3["start"] else "idle", squash=sq)
    if t > F2["start"] - 0.1: water_gauge(c, 992, 590, 84, 300, lev, t)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(128 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 225 + k * 145
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < F2["start"] - 0.1: tag(im, "INSIDE YOUR MOUTH, 7 AM", 540, 290, 44, (255, 225, 77))
        elif t < M2["start"] - 0.1: tag(im, "SPIT IS ALMOST GONE!", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        elif t < le - 0.2: tag(im, "LAST NIGHT...", 540, 290, 50, (60, 60, 140), (255, 255, 255))
        elif t < ri - 0.2: tag(im, "SLEEP = MUCH LESS SPIT", 540, 290, 46, (127, 208, 247))
        elif t < F3["start"]: tag(im, "NOTHING RINSES THE GERMS", 540, 290, 44, (142, 219, 90))
        elif t < M3["start"]: tag(im, "ALL-NIGHT GERM PARTY", 540, 290, 48, (255, 95, 162), (255, 255, 255))
        elif t < ga - 0.1: tag(im, "GERMS EAT LEFTOVER FOOD", 540, 290, 44, (255, 190, 110))
        else: tag(im, "STINKY SULFUR GAS!", 540, 290, 50, (181, 227, 107))
        if t > F2["start"] - 0.1: tag(im, "SPIT", 984, 552, 32, (255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person, snoring with an open mouth ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.55); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    g = cairo.LinearGradient(0, 0, 0, 1200); g.add_color_stop_rgb(0, *hexc("#2A2F6B")[:3]); g.add_color_stop_rgb(1, *hexc("#5B5FA8")[:3]); c.set_source(g); c.paint()
    # window with the moon
    rrect(c, 330, 370, 420, 330, 24); fill_stroke(c, "#141A4A", 18); rrect(c, 330, 370, 420, 330, 24); stroke(c, 12, (0.93, 0.87, 0.78))
    ellipse(c, 620, 480, 58, 58); c.set_source_rgba(*hexc("#FFF2B8")); c.fill(); ellipse(c, 645, 464, 50, 50); c.set_source_rgba(*hexc("#141A4A")); c.fill()
    for k, (x, y) in enumerate(((400, 440), (470, 530), (540, 430), (420, 620), (680, 620), (560, 600))): sparkle(c, x, y, 9 + 4 * math.sin(t * 4 + k))
    br = math.sin((t - st) * 3.2)  # breathing
    # headboard, pillow, mattress
    rrect(c, 70, 800, 940, 700, 70); fill_stroke(c, "#A8673C", OWb); rrect(c, 120, 850, 840, 600, 50); fill_stroke(c, "#C07F4E", 6)
    rrect(c, -40, 1330, W + 80, 800, 30); fill_stroke(c, "#E9EDF7", OWb)
    def pil(cc): cc.move_to(190, 1010); cc.curve_to(330, 960, 750, 960, 890, 1010); cc.curve_to(950, 1120, 950, 1300, 890, 1400); cc.curve_to(750, 1440, 330, 1440, 190, 1400); cc.curve_to(130, 1300, 130, 1120, 190, 1010); cc.close_path()
    gloss(c, pil, "#F4F7FF", hl=False)
    # sleeper
    hx, hy = 540, 1150 - 6 * br; s = 1.45
    c.save(); c.translate(hx, hy); c.rotate(0.03 * br); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, R.SKIN, 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    c.move_to(-126, -8); c.curve_to(-160, -110, -110, -165, -70, -150); c.curve_to(-50, -195, 10, -185, 20, -160); c.curve_to(60, -190, 110, -165, 105, -125); c.curve_to(150, -105, 142, -40, 126, -8)
    c.curve_to(110, -60, 60, -95, 10, -72); c.curve_to(-40, -100, -105, -70, -126, -8); c.close_path(); fill_stroke(c, "#5A3420", 6)
    for side in (-1, 1):
        c.move_to(side * 48 - 24, -8); c.curve_to(side * 48 - 10, 10, side * 48 + 10, 10, side * 48 + 24, -8); stroke(c, 6)
        ellipse(c, side * 78, 34, 20, 11); c.set_source_rgba(1, 0.45, 0.45, 0.4); c.fill()
        c.move_to(side * 48 - 20, -40); c.curve_to(side * 48 - 6, -48, side * 48 + 6, -48, side * 48 + 20, -40); stroke(c, 5)
    c.move_to(-10, 26); c.curve_to(-4, 34, 4, 34, 10, 26); stroke(c, 5)
    mw, mh = 34 + 3 * br, 36 + 8 * br
    ellipse(c, 0, 78, mw, mh); c.set_source_rgba(*hexc("#5C1020")); c.fill_preserve(); c.save(); c.clip()
    rrect(c, -24, 78 - mh - 4, 48, 16, 5); c.set_source_rgb(1, 1, 1); c.fill(); ellipse(c, 0, 78 + mh * 0.75, 24, 18); c.set_source_rgba(*hexc(TONG)); c.fill(); c.restore()
    ellipse(c, 0, 78, mw, mh); stroke(c, 6); c.restore()
    # blanket rising with each breath
    by = 1395 - 16 * br
    c.move_to(-60, H + 60); c.line_to(-60, by + 60); c.curve_to(200, by - 30, 880, by - 30, W + 60, by + 60); c.line_to(W + 60, H + 60); c.close_path(); fill_stroke(c, "#4FA3D9", OWb)
    c.move_to(-60, by + 60); c.curve_to(200, by - 30, 880, by - 30, W + 60, by + 60); c.line_to(W + 60, by + 130); c.curve_to(880, by + 45, 200, by + 45, -60, by + 130); c.close_path(); fill_stroke(c, "#E8F4FC", OWb)
    # smelly breath puffs leaving the open mouth
    for k in range(5):
        q = (t - st) * 0.6 + k / 5; v = q % 1; d_ = -1 if k % 2 else 1
        stink(c, 540 + d_ * (60 + 330 * v), 1270 - 330 * v - 60 * math.sin(v * 3), 0.35 + 0.85 * v, t, 0.95 * math.sin(math.pi * min(1, v + 0.08)), k)
    dr = wtime("F4", "drier", 0.65)
    def labs(im):
        tag(im, "MOUTH OPEN = EVEN DRIER", 540, 300, 46, (255, 225, 77))
        for k in range(3):
            v = ((t - st) * 0.5 + k / 3) % 1
            hic_text(im, 735 + 190 * v + 14 * math.sin(v * 9), 1010 - 260 * v, int(60 + 70 * v), word="Z", col=(255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#8E3A55" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": spit_char(c, ax, 560 + rr * 0.82, rr / 190, t, "sass" if t < dr else "shock")
        else: tongue_char(c, ax, 560 + rr * 0.1, rr / 290, t, "worried", coat=0.7)
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

def toothbrush(c, x, y, s, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rrect(c, -16, -60, 32, 260, 15); fill_stroke(c, "#4FB7F0", 7)
    rrect(c, -20, -160, 34, 110, 12); fill_stroke(c, "#4FB7F0", 7)
    rrect(c, 12, -154, 34, 96, 6); fill_stroke(c, "#FFFFFF", 6)
    for k in range(1, 5): c.move_to(14, -154 + k * 19); c.line_to(44, -154 + k * 19); stroke(c, 3, (0.5, 0.7, 0.85))
    c.restore()

def glass(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    def gl(cc): cc.move_to(-52, -80); cc.line_to(-40, 75); cc.curve_to(-38, 84, 38, 84, 40, 75); cc.line_to(52, -80); cc.close_path()
    gl(c); c.set_source_rgba(1, 1, 1, 0.75); c.fill(); c.save(); gl(c); c.clip(); c.rectangle(-60, -42 + 3 * math.sin(t * 6), 120, 140); c.set_source_rgba(*hexc("#5CC3F5")); c.fill(); c.restore()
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
    kb, kd = wtime("M4", "brush", 0.08), wtime("M4", "drink", 0.75)
    tongue_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < kb else "point", legs=True, coat=0.7 * (1 - ease((t - wtime("M4", "clean", 0.5)) / 0.9)))
    if end <= 0 and t > kb and t < kd: toothbrush(c, 370 + 215, by - 20, 0.62 * back((t - kb) / 0.3), 0.2 + 0.3 * math.sin(t * 14))
    if end <= 0 and t >= kd: glass(c, 370 + 215, by - 55, 0.85 * back((t - kd) / 0.3), t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    spit_char(c, 850, 1495 - hop, 0.9, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "brush", 0.08), wtime("M4", "clean", 0.5), wtime("M4", "drink", 0.75)]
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
    add(ext("hop"), drop_t() - 0.05, 0.4, 0.45)           # Spit lands on a tooth
    add(ext("slide"), less_t() - 0.4, 1.1, 0.35)          # spit gauge drains
    add(ext("climb"), rinse_t() - 0.4, 1.5, 0.35)         # germs climb out
    add(ext("hop"), party_t(), 1.5, 0.35)                 # germs dance
    add(ext("squeeze"), eat_t() + 0.2, 1.0, 0.25)         # germs munch
    add(ext("slosh"), gas_t(), 1.4, 0.35)                 # gas bubbles out
    add(ext("slide"), LN["F4"]["start"] + 0.5, 1.0, 0.2)  # breath puffs
    add(ext("squeeze"), wtime("M4", "brush", 0.08), 0.5, 0.2)  # toothbrush scrubs
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#D8F59A")[:3]); g.add_color_stop_rgb(1, *hexc("#2E7D4F")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.1); c.fill()
    c.restore(); t = 99.3
    for k, (x, y, q) in enumerate(((95, 150, 1.5), (560, 130, 1.35), (80, 560, 1.3), (620, 420, 1.1), (1130, 520, 1.5))): stink(c, x, y, q, t, 1, k)
    tongue_char(c, 330, 395, 0.85, t, "panic", look=(0.6, 0.1), arms="up", legs=False, coat=0.9)
    for k, (x, y, q) in enumerate(((190, 150, 48), (470, 150, 50), (110, 400, 44), (545, 610, 50), (1130, 655, 52))): germ(c, x, y, q, t + k, k, hat=1)
    spit_char(c, 850, 695, 0.66, t, "shock", look=(-1, -0.3), arms="idle")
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

