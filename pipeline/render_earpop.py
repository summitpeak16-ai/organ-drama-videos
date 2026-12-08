"""Organ Drama, self-drawn edition: 'Why do your ears pop?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "ep_build")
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

def fluff(cc, cx, cy, r, t=0.0, n=14):
    for k in range(n + 1):
        a0 = k * 2 * math.pi / n
        x, y = cx + r * math.cos(a0), cy + r * math.sin(a0)
        if k == 0: cc.move_to(x, y)
        else:
            am = a0 - math.pi / n; rr = r * (1.16 + 0.03 * math.sin(t * 6 + k))
            cc.curve_to(cx + rr * math.cos(am - 0.12), cy + rr * math.sin(am - 0.12), cx + rr * math.cos(am + 0.12), cy + rr * math.sin(am + 0.12), x, y)
    cc.close_path()


# ---------------- characters ----------------
DRUM = "#F7C9BC"      # pearly pink Eardrum guy
RIM = "#E8A85A"       # golden drum hoop
BUB = "#BDE9FF"       # air-bubble girl

def drum_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, bulge=0.0, shiver=0.0):
    """Eardrum: a round drum-skin guy with a golden hoop. Origin at body centre."""
    x += shiver * 5 * math.sin(t * 55)
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-330, -40 + sw), (330, -170 - abs(sw))
    elif arms == "up": la, ra = (-300, -220 + sw), (300, -220 - sw)
    else: la, ra = (-330, 170 + sw), (330, 150 - sw)
    limb(c, [(-200, 40), (-280, 80), la], 24, DRUM, hand=True, hand_r=24)
    limb(c, [(200, 40), (280, 80), ra], 24, DRUM, hand=True, hand_r=24)
    if legs:
        for side in (-1, 1): limb(c, [(side * 90, 220), (side * 100, 290), (side * 95, 340)], 24, DRUM)
        for side in (-1, 1): ellipse(c, side * 100, 345, 36, 17); fill_stroke(c, DRUM, OWb)
    bx = 1 + 0.16 * bulge
    c.save(); c.scale(bx, 1 + 0.05 * bulge)
    ellipse(c, 0, 0, 228, 248); fill_stroke(c, RIM, OWb)           # hoop
    for k in range(10):                                            # hoop studs
        a = k * 2 * math.pi / 10; ellipse(c, 214 * math.cos(a), 234 * math.sin(a), 10, 10); fill_stroke(c, "#FFF2C8", 3)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 190, 210), DRUM, hl_pos=(0.3, 0.16))
    if bulge > 0.25:                                               # stretch lines
        for k in range(6):
            a = k * math.pi / 3 + 0.5
            c.move_to(120 * math.cos(a), 135 * math.sin(a)); c.line_to(170 * math.cos(a), 190 * math.sin(a))
            c.set_source_rgba(0.6, 0.2, 0.2, 0.5 * bulge); c.set_line_width(5); c.stroke()
    c.restore(); c.restore()
    hf_face(c, x, y - 10 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def bubble_char(c, x, y, s, t, mood="happy", look=(0, 0), rot=0.0, squash=0.0):
    """Bubbles: a little air-bubble girl with a pink bow. Origin at her centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.15 * squash), s * (1 - 0.15 * squash))
    talk = R.talking("acid", t); wob = math.sin(t * (9 if talk else 3)) * (0.04 if talk else 0.02)
    c.save(); c.scale(1 + wob, 1 - wob)
    g = cairo.RadialGradient(-50, -60, 10, 0, 0, 175)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.95); g.add_color_stop_rgba(0.5, *hexc(BUB)[:3], 0.92); g.add_color_stop_rgba(1, *hexc("#6FC3F0")[:3], 0.95)
    ellipse(c, 0, 0, 160, 160); c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    c.arc(0, 0, 128, math.pi * 1.1, math.pi * 1.45); c.set_source_rgba(1, 1, 1, 0.95); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, -40, -118, 10, 10); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    c.arc(0, 0, 135, 0.2, 0.9); c.set_source_rgba(1, 0.75, 0.95, 0.6); c.set_line_width(8); c.stroke()
    c.restore(); c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(70 * s, -140 * s); c.rotate(0.3); c.scale(0.5 * s, 0.5 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, 10 * s, 0.8 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

def wtime(lid, word, frac=0.4):
    ln = LN[lid]
    for w in ln.get("words", []):
        if w[0].lower().strip(",.!?").startswith(word): return w[1]
    return ln["start"] + ln["dur"] * frac

def cloud(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for (cx, cy, r) in ((-40, 0, 40), (0, -20, 50), (45, 0, 38)): ellipse(c, cx, cy, r, r * 0.85)
    c.set_source_rgba(1, 1, 1, 1); c.fill(); c.restore()

def plane_window(c, x, y, rx, ry, t, speed=140):
    ellipse(c, x, y, rx + 22, ry + 22); fill_stroke(c, "#DCE3EA", 6)
    c.save(); ellipse(c, x, y, rx, ry); c.clip()
    g = cairo.LinearGradient(0, y - ry, 0, y + ry); g.add_color_stop_rgb(0, *hexc("#3E9BE0")[:3]); g.add_color_stop_rgb(1, *hexc("#BFE6FF")[:3]); c.set_source(g); c.paint()
    for k in range(4):  # clouds slide DOWN = the plane climbs
        cy_ = y - ry - 60 + ((t * speed + k * (2 * ry + 120) / 4) % (2 * ry + 120))
        cloud(c, x - rx * 0.4 + (k % 2) * rx * 0.8, cy_, rx / 110)
    c.restore(); ellipse(c, x, y, rx, ry); stroke(c, 6)

# ---------------- scene 1: inside the ear ----------------
MX = 470                 # eardrum (membrane) x
CY = 850                 # ear canal centre
def drop_at(t): return ease((t - wtime("M1", "pressure", 0.5)) / 1.6)
def push_t(): return wtime("M2", "pushing", 0.4)
def bulge_at(t): return 0.35 * drop_at(t) + 0.65 * ease((t - push_t() + 0.1) / 0.7)
def rise_end(): return LN["F1"]["start"] + LN["F1"]["dur"] - 0.3

def air_dots(c, x0, y0, x1, y1, n, t, jit, seed, col=(1, 1, 1, 0.95), r=11):
    for k in range(n):
        fx = ((k * 0.6180339 + seed * 0.13) % 1); fy = ((k * 0.7548776 + seed * 0.29) % 1)
        xx = x0 + 20 + fx * (x1 - x0 - 40) + jit * 14 * math.sin(t * 9 + k * 1.7)
        yy = y0 + 20 + fy * (y1 - y0 - 40) + jit * 14 * math.cos(t * 8 + k * 2.3)
        ellipse(c, xx, yy, r, r); c.set_source_rgba(*col); c.fill_preserve(); stroke(c, 3, (0.25, 0.45, 0.65))

def membrane_path(cc, b, w):
    cc.move_to(MX, CY - 260); cc.curve_to(MX - 150 * b, CY - 120, MX - 150 * b, CY + 120, MX, CY + 260)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    dr = drop_at(t); b = bulge_at(t); pt = push_t()
    u = t / max(1, F3["start"] + F3["dur"]); z = 1.0 + 0.05 * u
    fz = ease((t - F3["start"]) / 0.8); z += 0.1 * fz
    px, py = lerp(540, 520, fz), lerp(960, 900, fz)
    jolt = pulse(t, pt, 0.08, 0.4)
    c.translate(W / 2, H / 2 - 10 * jolt); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t)
    # ear canal (outside air) on the left
    rrect(c, -300, CY - 240, MX + 300, 480, 60); fill_stroke(c, "#D9F2FF", 8)
    air_dots(c, -100, CY - 230, MX - 30 - 120 * b, CY + 230, int(lerp(22, 7, dr)), t, 0.4, 1)
    # middle ear air pocket on the right
    def pocket(cc):
        cc.move_to(MX, CY - 300); cc.curve_to(700, CY - 380, 920, CY - 280, 900, CY - 60)
        cc.curve_to(890, CY + 160, 820, CY + 300, 760, CY + 300); cc.line_to(MX, CY + 300); cc.close_path()
    pocket(c); c.set_source_rgba(*hexc("#FFE6DA")); c.fill_preserve(); stroke(c, 8)
    # Eustachian tube down to the throat (pinched shut)
    tw_ = 16
    def tube_p(cc): cc.move_to(790, CY + 290); cc.curve_to(800, CY + 520, 620, CY + 640, 560, CY + 860)
    for lw, col in ((tw_ + 22, "#000000"), (tw_, "#F29A9A")):
        tube_p(c); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, 540, CY + 950, 190, 110); fill_stroke(c, "#B44A58", 7)  # throat opening
    ellipse(c, 540, CY + 960, 120, 60); c.set_source_rgba(0.35, 0.05, 0.1, 1); c.fill()
    # pressure arrows pushing on the eardrum from behind
    if b > 0.15:
        for k, yy in enumerate((CY - 140, CY, CY + 140)):
            L_ = 60 + 90 * b + 10 * math.sin(t * 10 + k)
            arrow(c, MX + 80 + L_, yy, MX + 70 - 30 * b, yy, "#E74C3C", 22)
    air_dots(c, MX + 10, CY - 280, 880, CY + 280, 22, t, 0.4 + 1.2 * b, 2)
    # the eardrum membrane
    for lw, col in ((44, "#000000"), (28, "#F7C9BC")):
        membrane_path(c, b, lw); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # Eardrum guy on the right, below the pocket
    sm = "happy"
    if t > M1["start"] + 1.0: sm = "worried"
    if pt - 0.2 < t < F3["start"]: sm = "panic"
    drum_char(c, 250, 1730, 0.42, t, sm, (-0.9, -0.6), arms="up" if sm == "panic" else "idle", bulge=b, shiver=1 if sm == "panic" else 0)
    # Bubbles rises up into the middle ear, then gets pushed against the eardrum
    re_ = rise_end()
    if t < re_:
        p = ease(min(1, t / re_)); bx_ = lerp(700, 700, p) + 70 * math.sin(t * 2.4) * (1 - p); by_ = lerp(1780, CY - 120, p)
        bubble_char(c, bx_, by_, 0.55, t, "happy", look=(0.3, -1), rot=0.15 * math.sin(t * 2))
    else:
        bounce = abs(math.sin(t * 9)) * 24 * (1 if F2["start"] - 0.1 < t < F2["start"] + F2["dur"] else 0)
        pp = ease((t - pt + 0.1) / 0.5) * (1 - ease((t - F3["start"]) / 0.5))
        bx_ = lerp(700, MX + 110 - 120 * b * 0.6, pp); by_ = CY - 120 - bounce + 4 * math.sin(t * 3)
        fm = "shock" if pt - 0.1 < t < F3["start"] + F3["dur"] else "happy"
        bubble_char(c, bx_, by_, 0.55, t, fm, look=(-1, 0) if pp > 0.3 else (-0.5, 0.4), rot=0.06 * math.sin(t * 2), squash=-0.5 * pp)
    # little window: the plane is climbing
    plane_window(c, 190, 470, 100, 130, t, 120 + 100 * dr)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 560 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
            return
        if t < M1["start"]: R.label(im, "PLANE CLIMBING", 600, 290, 44, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "EARDRUM", 600, 290, 48, bg=(255, 225, 77))
        elif t < pt: R.label(im, "LESS AIR OUTSIDE", 600, 290, 44, bg=(255, 225, 77))
        elif t < F3["start"]: R.label(im, "PRESSURE PUSH!", 600, 290, 52, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "STUFFY EAR!", 600, 290, 52, bg=(231, 76, 60), fg=(255, 255, 255))
        R.label(im, "EAR CANAL", 200, 1130, 34)
        R.label(im, "MIDDLE EAR", 760, 500, 34)
        if t > M2["start"]: R.label(im, "TUBE (SHUT)", 860, 1250, 32)
        if 0.02 < jolt: hic_text(im, 300, 560, int(100 * back(min(1, jolt * 1.5))), min(1, jolt * 2), "STRETCH!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: the person on the plane ----------------
def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    pop = F4["start"]; pz = pulse(t, pop, 0.08, 0.5)
    zf = ease((t - pop) / 0.8)
    c.save(); c.translate(W / 2, H * 0.42); z = 1.0 + 0.06 * ease(u) + 0.08 * zf; c.scale(z, z); c.translate(-W / 2, -H * 0.42 - 60 * zf)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#EEF2F7")[:3]); g.add_color_stop_rgb(1, *hexc("#C9D3DF")[:3]); c.set_source(g); c.paint()
    rrect(c, -50, 360, W + 100, 70, 30); c.set_source_rgba(*hexc("#B8C4D2")); c.fill()  # overhead bin edge
    plane_window(c, 175, 930, 110, 165, t, 170)
    c.rectangle(-100, 1420, W + 200, 600); c.set_source_rgba(*hexc("#5D6D7E")); c.fill(); c.move_to(-100, 1420); c.line_to(W + 100, 1420); stroke(c, 6)
    # seat
    rrect(c, 380, 720, 380, 720, 90); fill_stroke(c, "#2E5E9E", 7)
    rrect(c, 440, 690, 260, 110, 40); fill_stroke(c, "#EAF2FB", 6)
    sk = "#F5CBA7"; shirt = "#F39C12"
    for side in (-1, 1): limb(c, [(570 + side * 45, 1230), (570 + side * 60, 1330), (570 + side * 55, 1430)], 58, "#3D405B")
    arm_l = [(475, 960), (430, 1110), (520, 1200)]; arm_r = [(665, 960), (710, 1110), (620, 1200)]
    gloss(c, lambda cc: rrect(cc, 460, 920, 220, 330, 90), shirt, hl=False)
    limb(c, arm_l, 44, sk, hand=True, hand_r=28, skin=sk)
    limb(c, arm_r, 44, sk, hand=True, hand_r=28, skin=sk)
    # neck with a gulp travelling down when they swallow
    rrect(c, 540, 860, 60, 80, 20); fill_stroke(c, sk, 6)
    ts = wtime("M3", "swallow", 0.05) + 0.15
    if ts < t < ts + 0.7:
        q = (t - ts) / 0.7; ellipse(c, 570, 870 + 60 * q, 22, 16); fill_stroke(c, light(sk, 0.1), 4)
    hx, hy = 570, 760
    mood = "worried" if t < pop else "happy"
    R.head(c, hx, hy, 0.95, t, "human", mood, hair="#3B2416", skin=sk)
    ex, ey = hx + 118 * 0.95, hy + 10 * 0.95
    if t < pop:  # stuffy ear squiggles
        for k in range(3):
            a = -0.6 + k * 0.6; r0 = 50 + 8 * math.sin(t * 8 + k)
            c.move_to(ex + r0 * math.cos(a), ey + r0 * math.sin(a)); c.line_to(ex + (r0 + 40) * math.cos(a), ey + (r0 + 40) * math.sin(a))
            stroke(c, 7, (0.9, 0.25, 0.2))
    if pz > 0.02: burst(c, ex + 70, ey - 30, 110 * back(min(1, pz * 1.4)))
    c.restore()
    # inset: the tube opens and air rushes through
    t_tb, t_rs = wtime("M3", "tube", 0.3), wtime("M3", "rushes", 0.6)
    ia = ease((t - t_tb + 0.1) / 0.3) * (1 - ease((t - pop - 0.2) / 0.3))
    if ia > 0.02:
        ix, iy, ir = 840, 1130, 170 * back(min(1, ia * 1.2)); cs = ir / 170
        ellipse(c, ix, iy, ir + 10, ir + 10); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ix, iy, ir, ir); c.clip(); c.set_source_rgba(*hexc("#FFE6DA")); c.paint()
        op = ease((t - t_tb) / 0.4)
        def tp(cc): cc.move_to(ix - 120 * cs, iy - 140 * cs); cc.curve_to(ix - 40 * cs, iy - 20 * cs, ix + 40 * cs, iy + 20 * cs, ix + 120 * cs, iy + 150 * cs)
        for lw, col in ((lerp(26, 96, op) * cs, "#000000"), (lerp(10, 78, op) * cs, "#F29A9A")):
            tp(c); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        if t > t_rs - 0.3:
            for k in range(5):
                q = ((t - t_rs) * 1.6 + k * 0.2) % 1
                bx_, by_ = bez([(ix - 120 * cs, iy - 140 * cs), (ix - 40 * cs, iy - 20 * cs), (ix + 40 * cs, iy + 20 * cs), (ix + 120 * cs, iy + 150 * cs)], q)
                ellipse(c, bx_, by_, 9 * cs, 9 * cs); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); stroke(c, 3)
            q = min(1, (t - t_rs + 0.3) / 1.4)
            bx_, by_ = bez([(ix - 120 * cs, iy - 140 * cs), (ix - 40 * cs, iy - 20 * cs), (ix + 40 * cs, iy + 20 * cs), (ix + 120 * cs, iy + 150 * cs)], q)
            bubble_char(c, bx_, by_, 0.32 * cs, t, "happy", (0.6, 0.6), rot=q * 3)
        c.restore(); ellipse(c, ix, iy, ir, ir); stroke(c, 5)
    def labs(im):
        if t < t_tb - 0.1: R.label(im, "SWALLOW!", 540, 330, 56, bg=(255, 225, 77))
        elif t < pop: R.label(im, "TUBE OPENS: AIR EVENS OUT", 540, 330, 42, bg=(255, 225, 77))
        else: R.label(im, "POP! PRESSURE EQUAL", 540, 330, 48, bg=(26, 188, 156), fg=(255, 255, 255))
        if pz > 0.02: hic_text(im, int(ex + 70), int(ey - 60), int(100 * back(min(1, pz * 1.4))), 1, "POP!", (231, 60, 76))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7CC6F2")); c.paint()
        if who == "acid": bubble_char(c, ax, 560 + rr * 0.15, rr / 200, t, "happy")
        else: drum_char(c, ax, 560 + rr * 0.35, rr / 270, t, "happy" if t > pop else "worried", bulge=0 if t > pop else 0.6)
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
    drum_char(c, 370, 1240 - bob, 0.66, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    bubble_char(c, 850, 1390 - hop, 0.62, t, "happy", look=(-1, -0.3), rot=0.1 * math.sin(t * 3))
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "swallow", 0.1), wtime("M4", "yawn", 0.4), wtime("M4", "pinch", 0.65)]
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
    F2, F4, F5 = LN["F2"], LN["F4"], LN["F5"]
    add(ext("slide"), 0.1, rise_end() - 0.15, 0.3)                  # bubble floats up
    add(ext("hop"), F2["start"], min(0.6, F2["dur"]), 0.3)          # bubble bounces
    add(ext("squeeze"), push_t(), 0.8, 0.5)                         # eardrum stretches
    add(ext("slide"), wtime("M3", "rushes", 0.6) - 0.3, 1.3, 0.3)   # bubble slides down the open tube
    add(ext("hop"), F4["start"], 0.5, 0.55)                         # POP
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                    # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FF9EAE")[:3]); g.add_color_stop_rgb(1, *hexc("#8A1F3A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.0
    drum_char(c, 300, 450, 0.8, t, "panic", look=(0.3, -0.3), arms="up", bulge=1)
    bubble_char(c, 600, 220, 0.5, t, "shock", look=(-1, 0.4), rot=0.3)
    for (x, y, r) in ((120, 110, 26), (700, 640, 20), (60, 640, 22)): sparkle(c, x, y, r)
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    hic_text(img, 150, 640, 70, 1, "POP!", (231, 60, 76))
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
