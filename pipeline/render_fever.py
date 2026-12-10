"""Organ Drama, self-drawn edition: 'Why do you get chills with a fever?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "b_fever")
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


# ---------------- characters ----------------
BRAIN = "#F7A3BD"
BRAIN_D = "#C9708A"
WBC = "#F4F0FF"
GERM = "#7BD650"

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
    col = BRAIN if hot < 0.5 else "#FF8A9E"
    gloss(c, brain_body, col, hl_pos=(0.28, 0.16))
    # folds (above the face) and the middle split
    c.set_source_rgba(*hexc(BRAIN_D)); c.set_line_width(7)
    c.move_to(0, -190); c.curve_to(-14, -150, 14, -120, 0, -95); c.stroke()
    for k, (fx, fy) in enumerate(((-170, -110), (-110, -160), (110, -160), (170, -110), (-215, 20), (215, 20))):
        c.move_to(fx - 28, fy); c.curve_to(fx - 10, fy - 26, fx + 10, fy + 26, fx + 28, fy); c.stroke()
    c.restore()
    hf_face(c, x, y + 20 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried") or hot > 0.5)

def wbc_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0, shiver=0.0, punch=0.0):
    """Willa: a fluffy white-blood-cell girl with a pink bow. Origin at her bottom centre."""
    dx, dy = shake(t, 9 * shiver)
    c.save(); c.translate(x + dx * s, y + dy * s); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-170, -290 + sw), (170, -290 - sw)
    elif arms == "hug": la, ra = (-60, -120), (60, -125)
    else: la, ra = (-195, -90 + sw), (195, -100 - sw)
    if punch > 0: ra = (lerp(195, 300, punch), lerp(-100, -170, punch))
    limb(c, [(-115, -140), (-160, -130), la], 16, WBC, hand=True, hand_r=17)
    limb(c, [(115, -140), (160, -130), ra], 16, WBC, hand=True, hand_r=17 + 6 * punch)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, WBC)
    gloss(c, lambda cc: fluff(cc, 0, -150, 118, t, 12), WBC, hl_pos=(0.28, 0.18))
    for (gx, gy) in ((-95, -215), (88, -235), (-100, -80), (95, -90), (0, -262)):
        ellipse(c, gx, gy, 8, 8); c.set_source_rgba(*hexc("#B79BE8")); c.fill()
    c.restore()
    c.save(); c.translate(x + dx * s, y + dy * s); c.rotate(rot); c.translate(62 * s, -278 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x + dx * s, y + dy * s); c.rotate(rot)
    hf_face(c, 0, -150 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

def germ(c, x, y, r, t, a=1.0, seed=0):
    if a <= 0.02: return
    c.save(); c.translate(x, y); c.rotate(0.3 * math.sin(t * 2 + seed)); sc = max(0.01, a); c.scale(sc, sc)
    n = 9
    for k in range(n):
        ang = k * 2 * math.pi / n + seed
        c.move_to(r * 0.9 * math.cos(ang), r * 0.9 * math.sin(ang)); c.line_to(r * 1.35 * math.cos(ang), r * 1.35 * math.sin(ang)); stroke(c, 5)
        ellipse(c, r * 1.38 * math.cos(ang), r * 1.38 * math.sin(ang), 8, 8); fill_stroke(c, "#C6F26B", 4)
    gloss(c, lambda cc: fluff(cc, 0, 0, r * 0.88, t + seed, 8), GERM, lw=6)
    for side in (-1, 1):
        ellipse(c, side * r * 0.3, -r * 0.08, r * 0.17, r * 0.2); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 4)
        ellipse(c, side * r * 0.3, -r * 0.03, r * 0.08, r * 0.1); c.set_source_rgb(0, 0, 0); c.fill()
        c.move_to(side * r * 0.5, -r * 0.42); c.line_to(side * r * 0.12, -r * 0.28); stroke(c, 5)
    c.move_to(-r * 0.25, r * 0.38); c.curve_to(-r * 0.1, r * 0.28, r * 0.1, r * 0.28, r * 0.25, r * 0.38); stroke(c, 5)
    c.restore()

def snowflake(c, x, y, r, rot, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(6):
        c.save(); c.rotate(k * math.pi / 3); c.move_to(0, 0); c.line_to(0, -r)
        c.move_to(0, -r * 0.55); c.line_to(-r * 0.25, -r * 0.8); c.move_to(0, -r * 0.55); c.line_to(r * 0.25, -r * 0.8); c.restore()
    c.set_source_rgba(0.85, 0.95, 1, a); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()

def thermo(c, x, y0, y1, level, setp, t, glow=0.0):
    """Thermometer: red fluid = body temperature, yellow arrow = the brain's set point."""
    w = 74; rrect(c, x - w / 2, y0, w, y1 - y0, w / 2); fill_stroke(c, "#FFFFFF", OWb)
    ellipse(c, x, y1 + 30, 62, 62); fill_stroke(c, "#E8404F", OWb)
    ly = lerp(y1, y0 + 30, level)
    rrect(c, x - 18, ly + 2 * math.sin(t * 3), 36, y1 + 40 - ly, 16); c.set_source_rgba(*hexc("#E8404F")); c.fill()
    for k in range(8):
        yy = lerp(y1 - 10, y0 + 40, k / 7); c.move_to(x + w / 2 - 22, yy); c.line_to(x + w / 2 - 6, yy); stroke(c, 4)
    sy = lerp(y1, y0 + 30, setp)
    if glow > 0.02 and sy < ly - 10:
        c.rectangle(x - 18, sy, 36, ly - sy); c.set_source_rgba(0.45, 0.8, 1, glow * (0.6 + 0.4 * math.sin(t * 10))); c.fill()
    c.move_to(x - w / 2 - 70, sy - 30); c.line_to(x - w / 2 - 12, sy); c.line_to(x - w / 2 - 70, sy + 30); c.close_path()
    fill_stroke(c, "#FFE14D", 6)
    return ly, sy

def bolt(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(6, -30); c.line_to(-14, 4); c.line_to(0, 4); c.line_to(-8, 30); c.line_to(16, -6); c.line_to(2, -6); c.close_path()
    c.set_source_rgba(1, 0.88, 0.3, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke(); c.restore()

def tag(im, text, x, y, sz, bg, fg=(20, 20, 20)):
    R.label(im, text, x, y, sz, bg=bg, fg=fg)

# ---------------- timings ----------------
def drop_t(): return 0.45
def msg_t(): return wtime("M1", "message", 0.6)
def punch_ts():
    F2 = LN["F2"]; return [wtime("F2", "fighting", 0.6), wtime("F2", "germs", 0.85)]
def up_t(): return wtime("M2", "up", 0.6)
def tight_t(): return wtime("M3", "tighten", 0.45)
def shiv_t(): return wtime("M3", "shiver", 0.3)
def blanket_t(): return wtime("F4", "drops", 0.5)

SETP0, SETP1 = 0.42, 0.78

# ---------------- scene 1: inside the head ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    mt, ut = msg_t(), up_t(); pts = punch_ts()
    z = 1.0 + 0.04 * min(1, t / 16)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    fz = ease((t - F3["start"] + 0.2) / 0.9); z += 0.08 * fz
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    tissue_bg(c, t, top="#2B1E4A", bot="#5A2E6E")
    # snowflakes drift (the feeling of cold) during F1 and F3
    cold = max(1 - ease((t - F1["start"] - F1["dur"]) / 0.6), ease((t - F3["start"]) / 0.5))
    if cold > 0.02:
        for k in range(12):
            sx = (k * 97 + 40) % W; sy = ((t * (60 + 9 * k) + k * 211) % 1500) + 250
            snowflake(c, sx, sy, 18 + (k % 3) * 6, t * 0.8 + k, 0.75 * cold)
    # thermometer on the right
    setp = lerp(SETP0, SETP1, ease((t - ut) / 1.1))
    level = SETP0 + 0.02 * math.sin(t * 2)
    gap = ease((t - F3["start"]) / 0.4)
    ly, sy = thermo(c, 905, 560, 1180, level, setp, t, glow=gap)
    # the Brain
    hm = "happy"
    if t > mt - 0.1: hm = "worried" if t < ut else "happy"
    if t > F3["start"]: hm = "worried"
    look = (-0.6, 0.5) if t < M1["start"] else (0.4, 0.4) if t < ut else (1, 0.2)
    brain_char(c, 420, 720, 0.78, t, hm, look, arms="point" if ut - 0.3 < t < F3["start"] else "wave" if M1["start"] < t < M1["start"] + 1.2 else "idle", shiver=0.6 * gap)
    # signal bolts rising from the cell to the brain
    if mt - 0.2 < t < F3["start"]:
        for k in range(4):
            u = ((t - mt) * 0.8 + k / 4) % 1
            bolt(c, lerp(250, 400, u), lerp(1220, 900, u), 1.3, min(1, (t - mt + 0.2) * 3) * (1 - u * 0.4))
    # germs on the right-bottom, knocked out by punches
    for k, (gx, gy, gr) in enumerate(((700, 1290, 52), (820, 1360, 42), (610, 1380, 38))):
        hit = pts[min(k, 1)] + 0.1 * k
        a = 1.0 if t < hit else max(0.0, 1 - (t - hit) / 0.35)
        bounce = 10 * math.sin(t * 4 + k)
        if t >= hit: gx += 180 * (t - hit); gy -= 120 * (t - hit)
        germ(c, gx, gy + bounce, gr, t, a, seed=k)
        if hit <= t < hit + 0.35: burst(c, gx - 60, gy, 50 * back(min(1, (t - hit) / 0.2)), n=8)
    # Willa the white blood cell drops in, punches germs, then shivers
    hx, hy = 250, 1390
    if t < 0.6: hy = lerp(1000, hy, back(t / 0.6))
    bob = 6 * math.sin(t * 3) + abs(math.sin(t * 8)) * 12 * R.talking("acid", t)
    pn = max((pulse(t, p, 0.1, 0.35) for p in pts), default=0)
    wm = "shock" if t < F1["start"] + F1["dur"] else "happy" if t < F3["start"] else "worried"
    shv = cold * (1 if t < F1["start"] + F1["dur"] else 0.6)
    wbc_char(c, hx + 40 * pn, hy - bob, 0.62, t, wm, look=(1, -0.4), arms="hug" if shv > 0.5 else ("up" if F2["start"] < t < pts[0] - 0.2 else "idle"), shiver=shv, punch=pn)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "HOT FEVER... BUT FREEZING?!", 540, 290, 42, (120, 200, 255))
        elif t < F2["start"]: tag(im, "THE BRAIN'S THERMOSTAT", 540, 290, 44, (255, 225, 77))
        elif t < M2["start"]: tag(im, "WHITE BLOOD CELL VS GERMS", 540, 290, 42, (255, 255, 255))
        elif t < F3["start"]: tag(im, "SET POINT TURNED UP!", 540, 290, 46, (231, 76, 60), (255, 255, 255))
        else: tag(im, "BODY FEELS TOO COLD", 540, 290, 48, (120, 200, 255))
        if t > 2.6:
            d = ImageDraw.Draw(im); f = mont(30)
            for txt, yy, col in (("SET POINT", sy - 20, (255, 225, 77)), ("BODY TEMP", ly + 30, (255, 140, 150))):
                tw = d.textlength(txt, font=f); xx = 905 - 37 - 80 - tw
                d.text((xx, yy), txt, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    bt = blanket_t(); sv = shiv_t(); tt_ = tight_t()
    warm = ease((t - bt) / 0.8)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *[lerp(a, b, warm) for a, b in zip(hexc("#CFE3FF")[:3], hexc("#FFE7C9")[:3])])
    g.add_color_stop_rgb(1, *[lerp(a, b, warm) for a, b in zip(hexc("#9DBDEB")[:3], hexc("#F7CFA0")[:3])]); c.set_source(g); c.paint()
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#B9875A")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    shv = (ease((t - sv) / 0.3) if t < bt else max(0, 1 - (t - bt) / 0.3)) if t > st else 0
    shv = max(shv, 0.35 * (1 - ease((t - st) / 0.3)) if t < sv else 0)
    px, fy, s = 500, 1390, 0.8
    dx, dy = shake(t, 9 * shv)
    c.save(); c.translate(dx, dy)
    mood = "worried" if t < bt + 0.5 else "happy"
    R.standing_person(c, px, fy, s, t, "human", mood, "#2BB673", pants="#34495E", hair="#3B2416")
    # tightening skin vessels on the arm/leg
    sq = pulse(t, tt_, 0.15, 1.6)
    for side in (-1, 1):
        lx = px + side * 40 * s
        c.move_to(lx, fy - 300 * s); c.curve_to(lx + 12 * side, fy - 220 * s, lx - 10 * side, fy - 140 * s, lx, fy - 60 * s)
        c.set_source_rgba(*hexc("#E8404F")); c.set_line_width(16 - 9 * sq); c.stroke()
    # blanket wrapped around the shoulders, falls off when the fever breaks
    fall = ease((t - bt) / 0.7)
    by = fy - 640 * s + fall * 520
    if fall < 1:
        c.save(); c.translate(px, by); c.rotate(0.2 * fall)
        rrect(c, -170, 0, 340, 430 - 200 * fall, 50); fill_stroke(c, "#7A6CD8", OWb)
        c.save(); rrect(c, -170, 0, 340, 430 - 200 * fall, 50); c.clip()
        for k in range(-4, 5):
            c.move_to(k * 60, 0); c.line_to(k * 60, 450); c.move_to(-180, k * 60 + 200); c.line_to(180, k * 60 + 200)
        c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(12); c.stroke(); c.restore(); c.restore()
    else:
        rrect(c, px - 200, fy - 60, 400, 70, 30); fill_stroke(c, "#7A6CD8", OWb)
    hx, hy = px, fy - 790 * s
    if t > bt:  # sweat drops
        for k in range(3):
            ph = ((t - bt) * 1.2 + k / 3) % 1
            c.save(); c.translate(hx + (-110 + k * 110) * s, hy - 60 * s + ph * 160)
            c.move_to(0, -18); c.curve_to(14, 2, 12, 14, 0, 14); c.curve_to(-12, 14, -14, 2, 0, -18); c.close_path()
            c.set_source_rgba(0.56, 0.83, 1, 1 - ph); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1 - ph); c.set_line_width(4); c.stroke(); c.restore()
    c.restore()
    # thermometer: body temp climbs to the set point while shivering, then both drop
    setp = SETP1 if t < bt else lerp(SETP1, SETP0, ease((t - bt) / 0.8))
    lvl = lerp(SETP0 + 0.05, SETP1, ease((t - sv) / 3.5)) if t < bt + 0.4 else lerp(SETP1, SETP0, ease((t - bt - 0.4) / 1.2))
    ly, sy = thermo(c, 930, 820, 1220, lvl, setp, t, glow=0.0)
    def labs(im):
        if t < sv - 0.1: tag(im, "CHILLS!", 540, 330, 60, (120, 200, 255))
        elif t < bt - 0.1: tag(im, "SHIVER = MAKE HEAT", 540, 330, 46, (255, 225, 77))
        else: tag(im, "FEVER BREAKS = SWEAT", 540, 330, 46, (46, 204, 113), (255, 255, 255))
        if sv < t < bt:
            hic_text(im, 240, 1000 + 8 * math.sin(t * 20), 96, min(1, (t - sv) * 3), "BRRR!", (120, 200, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#3B2A5A")); c.paint()
        if who == "acid": wbc_char(c, ax, 560 + rr * 1.2, rr / 155, t, "happy")
        else: brain_char(c, ax, 560 + rr * 0.15, rr / 330, t, "happy" if t > bt else "worried")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: body fix + follow ----------------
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
    brain_char(c, 370, 1180 - bob, 0.62, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    wbc_char(c, 850, 1515 - hop, 0.8, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "rest", 0.1), wtime("M4", "drink", 0.4), wtime("M4", "doctor", 0.7)]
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

# ---------------- audio ----------------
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
    add(ext("hop"), drop_t(), 0.4, 0.45)                 # Willa drops in
    for p in punch_ts(): add(ext("hop"), p, 0.35, 0.5)   # punches knock germs away
    add(ext("climb"), up_t(), 1.1, 0.4)                  # set-point arrow climbs
    add(ext("squeeze"), tight_t(), 1.0, 0.4)             # skin vessels tighten
    add(ext("slide"), blanket_t(), 0.8, 0.45)            # blanket slides off
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#9FDBFF")[:3]); g.add_color_stop_rgb(1, *hexc("#2A2F8A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.3
    for k in range(7): snowflake(c, 60 + k * 95, 80 + (k % 2) * 60, 22, k, 0.9)
    brain_char(c, 300, 420, 0.62, t, "panic", look=(0.3, -0.3), arms="up", hot=1.0)
    thermo(c, 640, 150, 520, 0.55, 0.85, t, glow=1.0)
    wbc_char(c, 560, 715, 0.55, t, "shock", look=(-1, -0.4), arms="hug")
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
