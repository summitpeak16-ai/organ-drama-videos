"""Organ Drama, self-drawn edition: 'Why do you get dizzy when you stand up?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "b_dizzy")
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
HEART = "#F0566E"
HEART_D = "#B8283F"
CELL = "#FF5A5F"
CELL_L = "#FF9A9C"

def heart_body(cc):
    cc.move_to(0, -120); cc.curve_to(60, -270, 280, -235, 245, -40); cc.curve_to(222, 95, 80, 185, 0, 245)
    cc.curve_to(-80, 185, -222, 95, -245, -40); cc.curve_to(-280, -235, -60, -270, 0, -120); cc.close_path()

def beat(t, rate=1.2):
    return max(0.0, math.sin(2 * math.pi * rate * t)) ** 8

def heart_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, rate=1.2, weak=0.0):
    """The Heart: a glossy red-pink heart guy with two vessel stubs. Origin at his centre."""
    b = beat(t, rate) * (1 - 0.6 * weak)
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.06 * b), s * (1 - 0.03 * b))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-340, -60 + sw), (340, -190 - abs(sw))
    elif arms == "up": la, ra = (-310, -230 + sw), (310, -230 - sw)
    else: la, ra = (-350, 150 + sw), (350, 130 - sw)
    limb(c, [(-225, 40), (-300, 70), la], 26, HEART, hand=True, hand_r=26)
    limb(c, [(225, 40), (300, 70), ra], 26, HEART, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, 200), (side * 85, 280), (side * 85, 340)], 26, HEART)
        for side in (-1, 1): ellipse(c, side * 92, 348, 38, 18); fill_stroke(c, HEART, OWb)
    # vessel stubs on top (artery red, vein blue)
    for (vx, col) in ((-70, "#4F7FD8"), (60, "#E8404F")):
        rrect(c, vx - 30, -250, 60, 120, 26); fill_stroke(c, col, OWb)
        ellipse(c, vx, -250, 30, 12); fill_stroke(c, dark(col, 0.6), 5)
    gloss(c, heart_body, HEART, hl_pos=(0.3, 0.18))
    c.move_to(-30, 60); c.curve_to(-10, 120, 30, 140, 40, 200); c.set_source_rgba(*hexc(HEART_D)); c.set_line_width(7); c.stroke()
    c.restore()
    hf_face(c, x, y - 20 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def cell_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Ruby: a tiny red-blood-cell girl (a dimpled disc) with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-160, -280 + sw), (160, -280 - sw)
    elif arms == "fly": la, ra = (-210, -200 + sw * 0.4), (210, -210 - sw * 0.4)
    else: la, ra = (-190, -90 + sw), (190, -100 - sw)
    limb(c, [(-115, -140), (-155, -130), la], 16, CELL, hand=True, hand_r=17)
    limb(c, [(115, -140), (155, -130), ra], 16, CELL, hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, CELL)
    gloss(c, lambda cc: ellipse(cc, 0, -140, 130, 118), CELL, hl_pos=(0.28, 0.18))
    # the biconcave dimple ring
    ellipse(c, 0, -140, 92, 82); c.set_source_rgba(*hexc(dark(CELL, 0.86))); c.set_line_width(10); c.stroke()
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(60 * s, -262 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF9FD0")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, -140 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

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

def brain_char(c, x, y, s, t, pale=0.0, dizzy=0.0):
    col = "#F4B6C8" if pale < 0.5 else "#E9DCE3"
    c.save(); c.translate(x, y); c.rotate(0.12 * dizzy * math.sin(t * 5)); c.scale(s, s)
    gloss(c, lambda cc: fluff(cc, 0, 0, 125, 0, 9), col, hl=False)
    c.set_source_rgba(*hexc("#C9708A")); c.set_line_width(6)
    for k in range(4):
        c.move_to(-90 + k * 50, -80); c.curve_to(-60 + k * 50, -40, -110 + k * 50, -10, -70 + k * 50, 20); c.stroke()
    c.restore()
    hf_face(c, x, y + 30 * s, 0.6 * s, t, "brain", "worried" if dizzy > 0.3 else "happy", (0, 0), seed=2, sweat=dizzy > 0.3)
    if dizzy > 0.05: stars(c, x, y - 120 * s, 150 * s, t, 4, min(1, dizzy * 2))

def fluff(cc, cx, cy, r, t=0.0, n=14):
    for k in range(n + 1):
        a0 = k * 2 * math.pi / n
        x, y = cx + r * math.cos(a0), cy + r * math.sin(a0)
        if k == 0: cc.move_to(x, y)
        else:
            am = a0 - math.pi / n; rr = r * (1.16 + 0.03 * math.sin(t * 6 + k))
            cc.curve_to(cx + rr * math.cos(am - 0.12), cy + rr * math.sin(am - 0.12), cx + rr * math.cos(am + 0.12), cy + rr * math.sin(am + 0.12), x, y)
    cc.close_path()

def mini_cell(c, x, y, r, a=1.0):
    ellipse(c, x, y, r, r * 0.8); c.set_source_rgba(1, 0.35, 0.37, a); c.fill_preserve(); stroke(c, 3)
    ellipse(c, x, y, r * 0.5, r * 0.38); c.set_source_rgba(0.75, 0.15, 0.2, a); c.fill()

# ---------------- scene 1: inside the body ----------------
UP = [(540, 790), (500, 730), (580, 670), (540, 630)]            # artery up to the brain
DN = [(390, 1070), (230, 1300), (240, 1650), (440, 1800)]        # down to the legs
RET = [(640, 1800), (840, 1650), (850, 1300), (690, 1070)]       # back up to the heart

def grav_t(): return wtime("M1", "gravity", 0.4)
def slide_t0(): return LN["F2"]["start"] + 0.1
def slide_t1(): return LN["F2"]["start"] + LN["F2"]["dur"] + 0.1

def flow_to_brain(t):
    g = grav_t(); M2 = LN["M2"]
    f = 1.0 - 0.35 * ease((t - g) / 2.0) - 0.4 * ease((t - M2["start"]) / 2.0)
    return max(0.2, f)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    g = grav_t(); flow = flow_to_brain(t)
    pale = ease((t - M2["start"] - 1.5) / 1.5); dizzy = ease((t - F3["start"]) / 1.0)
    # camera: gentle push, then onto the brain for F3
    z = 1.0 + 0.04 * min(1, t / 16); fz = ease((t - F3["start"] + 0.2) / 0.9)
    z += 0.22 * fz; px, py = 540, lerp(1000, 760, fz)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#3B1430", bot="#6E2340")
    # body silhouette hint
    c.save(); ellipse(c, 540, 1180, 470, 900); c.set_source_rgba(1, 0.8, 0.85, 0.05); c.fill(); c.restore()
    # vessels
    for pts, col in ((DN, "#E8404F"), (RET, "#4F7FD8"), (UP, "#E8404F")):
        def vp(cc, p=pts): cc.move_to(*p[0]); cc.curve_to(*p[1], *p[2], *p[3])
        for lw, cl in ((120, "#000000"), (104, col), (70, light(col, 0.3))):
            vp(c); c.set_source_rgba(*hexc(cl)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # leg pool at the bottom: fills as gravity pulls blood down
    pool = 0.25 + 0.65 * ease((t - g) / 4.0)
    def pp(cc): rrect(cc, 330, 1720, 420, 200, 90)
    pp(c); fill_stroke(c, "#F7C6CF", OWb)
    c.save(); pp(c); c.clip(); c.rectangle(330, 1920 - 200 * pool + 6 * math.sin(t * 4), 420, 220); c.set_source_rgba(*hexc("#D62F45")); c.fill()
    for k in range(int(10 * pool)):
        mini_cell(c, 360 + (k * 67) % 380, 1900 - (k * 29) % int(180 * pool + 1), 16)
    c.restore(); pp(c); stroke(c, OWb)
    # blood cells flowing
    for k in range(10):  # down the leg artery (faster after gravity)
        sp = 0.18 + 0.25 * ease((t - g) / 1.5); u = (t * sp + k / 10) % 1
        mini_cell(c, *bez(DN, u), 18)
    for k in range(8):  # slow return up the vein
        sp = 0.16 - 0.08 * ease((t - g) / 2.0); u = (t * sp + k / 8) % 1
        if k / 8 < 0.4 + 0.6 * (1 - ease((t - g) / 3)): mini_cell(c, *bez(RET, u), 18)
    for k in range(8):  # up to the brain
        if k / 8 >= flow: continue
        u = (t * 0.45 + k / 8) % 1; mini_cell(c, *bez(UP, u), 15)
    # gravity arrows beside the legs
    ga = ease((t - g) / 0.5) * (1 if t < M2["start"] + 1.5 else max(0, 1 - (t - M2["start"] - 1.5)))
    if ga > 0.02:
        for k, gx in enumerate((110, 970)):
            off = 30 * math.sin(t * 6 + k)
            arrow(c, gx, 1250 + off, gx, 1500 + off, col="#FFE14D", w=int(34 * back(min(1, ga * 1.3))))
    # brain on top
    brain_char(c, 540, 500, 0.9, t, pale, dizzy)
    # the Heart in the middle
    hm = "happy"
    if t > g + 0.4: hm = "worried"
    if t > M2["start"] + 1.2: hm = "panic"
    look = (-0.6, 0.6) if t < M1["start"] else (0, 1) if t < M2["start"] else (0, -1)
    heart_char(c, 540, 960, 0.48, t, hm, look, arms="up" if hm == "panic" else "idle", rate=1.3, weak=ease((t - M2["start"]) / 1.5))
    # Ruby: drops in, rides beside the heart, then slides down to the legs
    s0, s1 = slide_t0(), slide_t1()
    if t < s0:
        hx, hy = 250, 860
        if t < 0.6: hy = lerp(560, hy, back(t / 0.6))
        bob = 8 * math.sin(t * 3) + abs(math.sin(t * 8)) * 14 * R.talking("acid", t)
        cell_char(c, hx, hy - bob, 0.55, t, "happy" if t < g else "shock", look=(1, 0.2), arms="up" if t < 1.5 else "idle")
    elif t < s1:
        u = ease((t - s0) / (s1 - s0)); fx, fy = bez(DN, 0.15 + 0.8 * u)
        cell_char(c, fx + 60, fy + 40, 0.5, t, "happy", look=(0, 1), arms="up", rot=-0.5 + 0.15 * math.sin(t * 9))
    else:
        hp = min(1, (t - s1) / 0.4)
        cell_char(c, 470, 1760 - 30 * math.sin(hp * math.pi) - 4 * math.sin(t * 3), 0.5, t, "happy" if t < M2["start"] else "shock",
                  look=(0.2, -1), arms="idle", squash=0.25 * math.sin(hp * math.pi))
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "JUST STOOD UP!", 540, 290, 46, bg=(255, 225, 77))
        elif t < g + 0.2: R.label(im, "HEART", 540, 290, 46, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "GRAVITY PULLS BLOOD DOWN", 540, 290, 40, bg=(255, 225, 77))
        elif t < F3["start"]: R.label(im, "LESS BLOOD TO THE BRAIN", 540, 290, 40, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "DIZZY!", 540, 290, 56, bg=(231, 76, 60), fg=(255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def sensor_t(): return wtime("M3", "pressure", 0.25)
def faster_t(): return wtime("M3", "beat", 0.55)
def squeeze_t(): return wtime("M3", "squeeze", 0.75)
def whoosh_t(): return LN["F4"]["start"] + 0.1

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFE7C9")[:3]); g.add_color_stop_rgb(1, *hexc("#F7CFA0")[:3]); c.set_source(g); c.paint()
    rrect(c, 640, 760, 300, 260, 16); fill_stroke(c, "#BFE6FF", 6)   # window
    c.move_to(790, 760); c.line_to(790, 1020); c.move_to(640, 890); c.line_to(940, 890); stroke(c, 6)
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#B9875A")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    # couch on the left
    rrect(c, -60, 1080, 330, 160, 40); fill_stroke(c, "#6C8EDB", OWb)
    rrect(c, -60, 1200, 380, 150, 40); fill_stroke(c, "#5A7BC8", OWb)
    rrect(c, 230, 1160, 90, 190, 40); fill_stroke(c, "#6C8EDB", OWb)
    sn, fa, sq, wh = sensor_t(), faster_t(), squeeze_t(), whoosh_t()
    dz = 1 - ease((t - fa) / 1.2) if t > st + 0.0 else 0
    dz = max(0.0, min(1.0, dz)) if t > fa else 1.0
    happy = t > wh + 0.6
    sway = 0.07 * dz * math.sin(t * 2.6)
    px, fy, s = 580, 1390, 0.8
    c.save(); c.translate(px, fy); c.rotate(sway); c.translate(-px, -fy)
    mood = "worried" if not happy else "happy"
    R.standing_person(c, px, fy, s, t, "human", mood, "#2BB673", pants="#34495E", hair="#3B2416")
    hx, hy = px, fy - 790 * s
    # leg blood vessels: squeeze tight when told to
    sqz = pulse(t, sq, 0.15, 1.2)
    for side in (-1, 1):
        lx = px + side * 40 * s
        c.move_to(lx, fy - 300 * s); c.curve_to(lx + 12 * side, fy - 220 * s, lx - 10 * side, fy - 140 * s, lx, fy - 60 * s)
        c.set_source_rgba(*hexc("#E8404F")); c.set_line_width(16 - 9 * sqz); c.stroke()
    # heart on the chest, beating faster after the signal
    rate = 1.2 if t < fa else 2.4
    b = beat(t, rate)
    c.save(); c.translate(px + 40 * s, fy - 540 * s); c.scale(0.12 * (1 + 0.25 * b), 0.12 * (1 + 0.25 * b))
    heart_body(c); fill_stroke(c, HEART, 40); c.restore()
    # neck pressure sensor ping
    if t > sn - 0.1:
        pg = (t - sn) % 0.9 / 0.9 if t < fa + 0.6 else 1
        if pg < 1:
            ellipse(c, hx + 20, fy - 650 * s, 20 + 60 * pg, 20 + 60 * pg); c.set_source_rgba(1, 0.88, 0.3, 1 - pg); c.set_line_width(8); c.stroke()
        ellipse(c, hx + 20, fy - 650 * s, 16, 16); fill_stroke(c, "#FFE14D", 5)
    if dz > 0.05: stars(c, hx, hy - 150 * s, 150 * s, t, 4, dz)
    c.restore()
    # Ruby zooms from the feet back up to the head
    if t >= wh:
        q = ease(min(1, (t - wh) / 0.9)); fx_, fy_ = lerp(px + 170, px + 200, q), lerp(1330, 880, q)
        if t < wh + 0.9:
            for k in range(4):
                xx = fx_ - 70 + k * 45
                c.move_to(xx, fy_ + 60); c.line_to(xx, fy_ + 220 + k * 25); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        cell_char(c, fx_, fy_ + 8 * math.sin(t * 6), 0.45, t, "happy", look=(-1, -0.3), arms="up" if q < 1 else "idle")
    def labs(im):
        if t < sn - 0.1: R.label(im, "HEAD RUSH!", 540, 330, 52, bg=(231, 76, 60), fg=(255, 255, 255))
        elif t < fa - 0.1: R.label(im, "PRESSURE SENSORS", 540, 330, 44, bg=(255, 225, 77))
        elif t < wh: R.label(im, "BEAT FASTER + SQUEEZE", 540, 330, 42, bg=(255, 225, 77))
        else: R.label(im, "BLOOD BACK UP!", 540, 330, 50, bg=(46, 204, 113), fg=(255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#3B1430")); c.paint()
        if who == "acid": cell_char(c, ax, 560 + rr * 1.15, rr / 150, t, "happy" if t > wh else "shock")
        else: heart_char(c, ax, 560 + rr * 0.25, rr / 290, t, "worried" if t < fa else "happy", rate=1.2 if t < fa else 2.4)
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
    heart_char(c, 370, 1230 - bob, 0.68, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    cell_char(c, 850, 1515 - hop, 0.8, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "stand", 0.1), wtime("M4", "drink", 0.45), wtime("M4", "squeeze", 0.7)]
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
    add(ext("hop"), 0.45, 0.4, 0.45)                              # Ruby drops in beside the heart
    add(ext("slosh"), grav_t(), 2.0, 0.35)                        # blood sloshes down into the legs
    add(ext("slide"), slide_t0(), slide_t1() - slide_t0(), 0.45)  # Ruby slides down the leg artery
    add(ext("hop"), slide_t1(), 0.5, 0.5)                         # lands in the leg pool
    add(ext("squeeze"), squeeze_t(), 1.0, 0.4)                    # leg vessels squeeze
    add(ext("slide"), whoosh_t(), 1.0, 0.5)                       # Ruby zooms back up
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                  # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#7FD3FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1F3A7A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.3
    heart_char(c, 300, 450, 0.72, t, "panic", look=(0.3, -0.3), arms="up")
    stars(c, 300, 230, 190, 1.0, 5, 1.0)
    cell_char(c, 590, 690, 0.6, t, "shock", look=(-1, -0.4), arms="fly", rot=0.35)
    for (x, y, r) in ((90, 110, 24), (620, 100, 20), (60, 640, 22)): sparkle(c, x, y, r)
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
