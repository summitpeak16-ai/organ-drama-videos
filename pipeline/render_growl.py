"""Organ Drama, self-drawn edition: Why does your stomach growl?"""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "gb")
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

# ---------------- characters ----------------
DIA = "#E8526A"     # diaphragm muscle red-pink
DIA_LINE = "#B8304A"
FIZZ = "#9FE3FF"    # soda-bubble girl

def dia_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", jerk=0.0):
    """Diaphragm: a chunky dome-shaped muscle guy. Origin at the centre of his body."""
    c.save(); c.translate(x, y + 30 * jerk * s); c.scale(s, s * (1 - 0.12 * jerk))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-330, -60 + sw), (330, -150 - abs(sw))
    elif arms == "chest": la, ra = (-150, 40), (150, 40)
    else: la, ra = (-340, 90 + sw), (340, 70 - sw)
    limb(c, [(-250, 40), (-300, 60), la], 22, DIA, hand=True, hand_r=22)
    limb(c, [(250, 40), (300, 60), ra], 22, DIA, hand=True, hand_r=22)
    for side in (-1, 1): limb(c, [(side * 90, 100), (side * 100, 170), (side * 95, 230)], 22, DIA)
    for side in (-1, 1): ellipse(c, side * 100, 235, 34, 16); fill_stroke(c, DIA, OWb)
    def body(cc):
        cc.move_to(-290, 110); cc.curve_to(-320, -230, 320, -230, 290, 110)
        cc.curve_to(200, 140, -200, 140, -290, 110); cc.close_path()
    gloss(c, body, DIA)
    c.save(); body(c); c.clip()
    c.set_source_rgba(*hexc(DIA_LINE)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(-4, 5):  # muscle fibres fanning out from the centre
        if abs(k) < 2: continue
        c.move_to(k * 22, 120); c.curve_to(k * 45, 0, k * 60, -80, k * 70, -200); c.stroke()
    c.restore()
    c.restore()
    hf_face(c, x, y - 40 * s + 30 * jerk * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def fizz_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0):
    """Fizz: a sparkly soda-bubble girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -260 + sw), (150, -260 - sw)
    else: la, ra = (-180, -90 + sw), (180, -100 - sw)
    limb(c, [(-110, -140), (-150, -130), la], 16, "#6CC9F0", hand=True, hand_r=17)
    limb(c, [(110, -140), (150, -130), ra], 16, "#6CC9F0", hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, "#6CC9F0")
    gloss(c, lambda cc: ellipse(cc, 0, -140, 128, 124), FIZZ, hl_pos=(0.3, 0.2))
    # bubble shine arc + inner fizz
    c.arc(0, -140, 100, math.pi * 1.05, math.pi * 1.45); c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for k, (bx, by, br) in enumerate([(70, -60, 12), (-80, -70, 9), (90, -150, 8), (55, -230, 7)]):
        ellipse(c, bx, by - 6 * math.sin(t * 4 + k), br, br); c.set_source_rgba(1, 1, 1, 0.75); c.fill_preserve(); stroke(c, 2.5, (0.2, 0.45, 0.6))
    c.restore()
    c.save(); c.translate(x + 55 * s, y - 255 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 140 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)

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

def hic_text(img, x, y, sz, a=1.0):
    if a <= 0.02: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("hic", sz), ImageFont.truetype(ANT, sz)); tw = d.textlength("HIC!", font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), "HIC!", font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), "HIC!", font=f, fill=(231, 60, 76), stroke_width=10, stroke_fill=(0, 0, 0))

# ================= episode 5: stomach growl =================
def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))
STOM = "#F59AB0"; STOM_D = "#D9667F"; CAV = "#7A1F33"; JUICE = "#E8E46A"
CRUMB = "#F2C14E"

def growl_text(img, x, y, sz, a=1.0, txt="GRRR!"):
    if a <= 0.02 or sz < 8: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("gr", sz), ImageFont.truetype(ANT, sz)); tw = d.textlength(txt, font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), txt, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), txt, font=f, fill=(255, 140, 40), stroke_width=10, stroke_fill=(0, 0, 0))

def blob_pts(cx, cy, s, t, phase=None, amp=0.0, n=120):
    """Kidney-shaped stomach outline; a squeeze ring pinches it at angle `phase`."""
    pts = []
    for i in range(n):
        th = -math.pi + 2 * math.pi * i / n
        r = 1 + 0.16 * math.cos(2 * (th + 0.35)) - 0.2 * max(0, math.cos(th + 1.25)) ** 6
        r *= 1 + 0.012 * math.sin(t * 2.2 + th * 3)
        if phase is not None and amp > 0:
            dth = math.atan2(math.sin(th - phase), math.cos(th - phase))
            r *= 1 - 0.16 * amp * math.exp(-(dth / 0.33) ** 2)
        pts.append((cx + 330 * s * r * math.cos(th) * 1.08, cy + 330 * s * r * math.sin(th) * 0.92))
    return pts

def poly(cc, pts):
    cc.move_to(*pts[0])
    for p in pts[1:]: cc.line_to(*p)
    cc.close_path()

def crumb_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Crumb: a golden cracker-crumb girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -270 + sw), (150, -270 - sw)
    else: la, ra = (-180, -90 + sw), (180, -100 - sw)
    limb(c, [(-110, -140), (-150, -130), la], 16, "#D9A23A", hand=True, hand_r=17)
    limb(c, [(110, -140), (150, -130), ra], 16, "#D9A23A", hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, "#D9A23A")
    def body(cc):  # chunky rounded cracker with a bitten corner
        cc.move_to(-120, -250); cc.line_to(70, -255); cc.curve_to(95, -230, 115, -235, 125, -205)
        cc.line_to(128, -60); cc.curve_to(128, -25, 105, -20, 90, -20); cc.line_to(-100, -18)
        cc.curve_to(-125, -18, -130, -40, -130, -60); cc.line_to(-135, -220); cc.curve_to(-135, -245, -128, -250, -120, -250); cc.close_path()
    gloss(c, body, CRUMB, hl_pos=(0.25, 0.18))
    for (dx, dy) in ((-85, -215), (85, -210), (-90, -55), (90, -55), (0, -230)):
        ellipse(c, dx, dy, 9, 9); c.set_source_rgba(*hexc("#B9812A")); c.fill()
    c.restore()
    c.save(); c.translate(x + 60 * s, y - 262 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 140 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)

def stom_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", phase=None, amp=0.0):
    """Stomach as a standalone character (avatars, tips, thumbnail). Origin at body centre."""
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (x - 330 * s, y - 120 * s + sw * s), (x + 340 * s, y - 230 * s - abs(sw) * s)
    elif arms == "belly": la, ra = (x - 120 * s, y + 120 * s), (x + 120 * s, y + 130 * s)
    else: la, ra = (x - 360 * s, y + 80 * s + sw * s), (x + 360 * s, y + 60 * s - sw * s)
    limb(c, [(x - 300 * s, y), (x - 360 * s, y + 20 * s), la], 22 * s / 0.7, STOM, hand=True, hand_r=22 * s / 0.7)
    limb(c, [(x + 300 * s, y), (x + 360 * s, y + 20 * s), ra], 22 * s / 0.7, STOM, hand=True, hand_r=22 * s / 0.7)
    for side in (-1, 1): limb(c, [(x + side * 90 * s, y + 250 * s), (x + side * 100 * s, y + 310 * s), (x + side * 95 * s, y + 360 * s)], 22 * s / 0.7, STOM)
    pts = blob_pts(x, y, s, t, phase, amp)
    gloss(c, lambda cc: poly(cc, pts), STOM, hl_pos=(0.32, 0.18))
    c.save(); poly(c, pts); c.clip(); c.set_source_rgba(*hexc(STOM_D)); c.set_line_width(6 * s / 0.7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):  # rugae folds
        yy = y + (60 + k * 55) * s; c.move_to(x - 220 * s, yy); c.curve_to(x - 100 * s, yy - 30 * s, x + 60 * s, yy + 30 * s, x + 200 * s, yy - 10 * s); c.stroke()
    c.restore()
    hf_face(c, x - 10 * s, y - 70 * s, 1.15 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

# ---------------- scene 1: inside the belly ----------------
SC = (540, 930, 1.0)  # big stomach centre and scale
ESO = [(420, 150), (400, 360), (430, 520), (470, 640)]       # food pipe into the top
GUT = [(880, 1040), (1010, 1100), (1040, 1260), (900, 1330)]  # exit into the small intestine
CAVC = (560, 1050)

def squeeze_waves():
    M2, F2 = LN["M2"], LN["F2"]
    st = F2["start"] + 0.2; en = LN["F3"]["start"] + LN["F3"]["dur"] + 0.3
    return [st + k * 1.6 for k in range(int((en - st) / 1.6) + 1)]

def wave_state(t):
    """Phase (angle) and strength of the current squeeze ring, travelling top-left -> bottom-right exit."""
    for w0 in squeeze_waves():
        if w0 <= t < w0 + 1.5:
            u = (t - w0) / 1.5
            return -2.3 + 3.0 * ease(u), math.sin(math.pi * u), u
    return None, 0.0, 0.0

def sweep_path():
    return [CAVC, (700, 1110), (850, 1060), (960, 1120)]

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    phase, amp, _ = wave_state(t)
    # camera: slow push, then follow towards the exit during the sweep
    u = t / max(1, F3["start"] + F3["dur"]); z = 1.0 + 0.05 * u
    fz = ease((t - M2["start"] - 1.0) / 2.0) - 0.6 * ease((t - F3["start"]) / 1.2)
    px, py = lerp(540, 610, fz), lerp(960, 1020, fz)
    shx = 6 * amp * math.sin(t * 50)
    c.translate(W / 2 + shx, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#5A1A28", bot="#9C3A4C")
    # food pipe + small intestine tubes
    for lw, col in ((110, "#000000"), (94, "#E87A92"), (44, "#C24E68")):
        for pth in (ESO, GUT):
            c.move_to(*pth[0]); c.curve_to(*pth[1], *pth[2], *pth[3]); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # gut keeps curling down
    for lw, col in ((110, "#000000"), (94, "#F0A0B0")):
        c.move_to(900, 1330); c.curve_to(760, 1400, 640, 1330, 560, 1400); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
    # stomach body with squeeze ring
    pts = blob_pts(SC[0], SC[1], SC[2], t, phase, amp)
    gloss(c, lambda cc: poly(cc, pts), STOM, hl_pos=(0.3, 0.12))
    if amp > 0.05:  # glow where the ring squeezes
        i0 = int(((phase + math.pi) % (2 * math.pi)) / (2 * math.pi) * len(pts))
        c.save(); poly(c, pts); c.clip()
        for d_ in (-6, 0, 6):
            xx, yy = pts[(i0 + d_) % len(pts)]; ellipse(c, xx, yy, 90, 90); c.set_source_rgba(1, 0.9, 0.3, 0.28 * amp); c.fill()
        c.restore()
        xx, yy = pts[i0 % len(pts)]; nx, ny = xx - SC[0], yy - SC[1]; nn = math.hypot(nx, ny) + 1e-6
        for k in (-1, 0, 1):  # squeeze motion lines outside the body
            ox, oy = xx + nx / nn * 50 + k * 40 * ny / nn, yy + ny / nn * 50 - k * 40 * nx / nn
            c.move_to(ox, oy); c.line_to(ox + nx / nn * 40 * amp, oy + ny / nn * 40 * amp); stroke(c, 7, (1, 1, 1))
    # cavity window: dark inside with juice pool, gas bubbles
    cpts = blob_pts(CAVC[0], CAVC[1], 0.5, t + 1, phase, amp * 1.4)
    c.save(); poly(c, cpts); c.set_source_rgba(*hexc(CAV)); c.fill_preserve(); stroke(c, 6); poly(c, cpts); c.clip()
    land = F1["start"] + F1["dur"]
    sweep0, sweep1 = M2["start"] + 0.4, F3["start"] + 0.6
    sw = ease((t - sweep0) / (sweep1 - sweep0))
    lvl = CAVC[1] + 40 + 70 * sw + 6 * math.sin(t * 3) + (10 * amp * math.sin(t * 9))
    c.move_to(300, lvl)
    for k in range(0, 9):
        xx = 300 + k * 70; c.line_to(xx, lvl + 10 * math.sin(t * 4 + k + 4 * amp))
    c.line_to(860, 1300); c.line_to(300, 1300); c.close_path(); c.set_source_rgba(*hexc(JUICE)); c.fill_preserve(); stroke(c, 5)
    for k in range(7):  # gas bubbles: drift up, then get pushed to the exit
        bx0 = 430 + (k * 41) % 240; by0 = CAVC[1] + 60 - ((t * 50 + k * 37) % 150)
        bx = lerp(bx0, 760 + k * 8, sw); by = lerp(by0, 1080 + (k % 3) * 18, sw)
        ellipse(c, bx, by, 12 + k % 3 * 5, 12 + k % 3 * 5); c.set_source_rgba(1, 1, 1, 0.75 * (1 - 0.6 * sw)); c.fill_preserve(); stroke(c, 3, (0.4, 0.1, 0.2))
    c.restore()
    # stomach face on the upper body
    sm = "happy"
    if t > F2["start"]: sm = "worried"
    if t > M2["start"]: sm = "happy"
    look = (-0.6, 0.6) if t < land else (0.2, 0.8) if t < F3["start"] else (0.8, 0.5)
    hf_face(c, 520, 740, 1.05, t, "stomach", sm, look, seed=3, sweat=amp > 0.2)
    # stubby arms
    talk = R.talking("stomach", t); s_ = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    limb(c, [(200, 900), (120, 830), (150, 740 + s_)], 24, STOM, hand=True, hand_r=26)
    limb(c, [(880, 860), (960, 790), (940, 700 - s_)], 24, STOM, hand=True, hand_r=26)
    # Crumb: slides down the food pipe, splashes in, gets swept to the exit
    if t < land:
        p = ease(t / land)
        if p < 0.75: fx, fy = bez(ESO, p / 0.75)
        else: fx, fy = lerp(ESO[3][0], CAVC[0], (p - 0.75) / 0.25), lerp(ESO[3][1], CAVC[1] + 40, (p - 0.75) / 0.25)
        crumb_char(c, fx, fy + 50, 0.42, t, "happy", look=(0, 1), arms="up", rot=0.3 * math.sin(t * 6))
    else:
        hp = min(1, (t - land) / 0.45); bob = 6 * math.sin(t * 3) + 30 * math.sin(hp * math.pi) * (1 - hp)
        cm = "happy"
        if t > F2["start"]: cm = "shock"
        if t > F3["start"]: cm = "sass"
        if sw <= 0: cx_, cy_ = CAVC[0] - 20, lvl + 30 - bob
        else:
            cx_, cy_ = bez(sweep_path(), sw); cy_ += 30
        crumb_char(c, cx_, cy_, 0.48, t, cm, look=(0.6, -0.6) if t < F3["start"] else (-0.8, -0.3),
                   arms="up" if F2["start"] < t < F3["start"] else "idle", squash=0.3 * math.sin(hp * math.pi), rot=0.25 * math.sin(t * 5) * (0 < sw < 1))
    # rumble rings at the exit as the empty stomach echoes
    rum = ease((t - F3["start"]) / 0.4)
    if rum > 0:
        for k in range(3):
            r_ = 40 + ((t * 120 + k * 40) % 120)
            c.arc(960, 1120, r_, -1.2, 0.6); c.set_source_rgba(1, 0.85, 0.3, max(0, 1 - r_ / 160) * rum); c.set_line_width(8); c.stroke()
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(110 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 250 + k * 124
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "FOOD PIPE", 540, 290, 40, bg=(255, 225, 77))
        elif t < F2["start"]: R.label(im, "2 HOURS AFTER EATING", 540, 290, 40, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "SQUEEZE WAVE!", 540, 290, 48, bg=(231, 76, 60), fg=(255, 255, 255))
        elif t < F3["start"]: R.label(im, "SWEEPS LEFTOVERS + GAS", 540, 290, 40, bg=(255, 225, 77))
        else:
            R.label(im, "EMPTY STOMACH = LOUDER", 540, 290, 40, bg=(255, 225, 77))
            hx, hy = (960 - px) * z + W / 2 + shx, (1000 - py) * z + H / 2
            growl_text(im, hx - 40, hy - 60, int(78 * back(min(1, rum * 1.3))), rum, "rumble...")
    ops.append(labs)

# ---------------- scene 2: the person ----------------
def person_growls(st, en):
    out = []
    for cs, ce, g in R.CHUNKS:
        if st <= cs < en:
            for k, w in enumerate(g):
                if w.upper().strip(",.!?\"").startswith(("GRR", "GURG")):
                    out.append(cs + (ce - cs) * k / len(g))
    return out or [st + 1.2, st + 2.2]

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFF1D6")[:3]); g.add_color_stop_rgb(1, *hexc("#FFD9A8")[:3]); c.set_source(g); c.paint()
    # classroom-ish wall clock + desk
    ellipse(c, 880, 760, 70, 70); fill_stroke(c, "#FFFFFF", 6)
    c.move_to(880, 760); c.line_to(880, 712); stroke(c, 6); c.move_to(880, 760); c.line_to(912, 760); stroke(c, 6)
    c.rectangle(0, 1230, W, 60); c.set_source_rgba(*hexc("#B07A4A")); c.fill_preserve(); stroke(c, 6)
    c.rectangle(0, 1290, W, 700); c.set_source_rgba(*hexc("#8C5A33")); c.fill()
    GJ = person_growls(st, en); gr = sum(pulse(t, h, 0.08, 0.7) for h in GJ); gr = min(1, gr)
    wob = 8 * gr * math.sin(t * 40)
    shirt = "#3FA7D6"
    gloss(c, lambda cc: rrect(cc, 420 + wob, 900, 240, 360, 90), shirt, hl=False)
    limb(c, [(440, 950), (380, 1090), (500 + wob, 1150)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")   # hands on belly
    limb(c, [(640, 950), (700, 1090), (590 + wob, 1150)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    R.head(c, 540, 730, 0.95, t, "human", "shock" if gr > 0.1 else "worried", hair="#4A2B17", skin="#F5CBA7", sweat=gr > 0.1)
    # belly rumble lines
    for k in range(3):
        r_ = 60 + ((t * 140 + k * 45) % 135)
        for a0 in (-0.5, math.pi - 0.5):
            c.arc(545, 1140, r_, a0, a0 + 1.0); c.set_source_rgba(0.95, 0.45, 0.1, max(0, 1 - r_ / 200) * (0.3 + 0.7 * gr)); c.set_line_width(8); c.stroke()
    def labs(im):
        R.label(im, "STOMACH GROWL!", 540, 330, 56, bg=(231, 76, 60), fg=(255, 255, 255))
        growl_text(im, 820, 1000, int(110 * back(min(1, gr * 1.5))), gr, "GRRR!")
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#5A1A28")); c.paint()
        if who == "acid": crumb_char(c, ax, 560 + rr * 1.15, rr / 170, t, "happy")
        else: stom_char(c, ax + rr * 0.05, 560 + rr * 0.05, rr / 330, t, "happy")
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
    for (sx, sw_) in ((370, 220), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    stom_char(c, 370, 1240 - bob, 0.62, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle")
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    crumb_char(c, 850, 1515 - hop, 0.82, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            for k, it in enumerate(TL["fix"]):
                st_k = M4["start"] + [0.0, 0.3, 0.6][k] * M4["dur"]
                if t < st_k: continue
                sc = back((t - st_k) / 0.3); f = mont(max(8, int(40 * sc))); y = 380 + k * 118
                d.rounded_rectangle((40, y, 1040, y + 100), radius=28, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
                d.ellipse((62, y + 18, 126, y + 82), fill=(26, 188, 156), outline=(0, 0, 0), width=6)
                d.line((78, y + 50, 92, y + 64, 112, y + 36), fill=(255, 255, 255), width=10)
                d.text((146, y + 26), it, font=f, fill=(20, 20, 20))
        if end > 0.02:
            b_ = back(end); f2 = mont(max(8, int(50 * b_))); msg = "FOLLOW FOR MORE ORGAN DRAMA"; tw = d.textlength(msg, font=f2)
            d.rounded_rectangle((540 - tw / 2 - 34, 450, 540 + tw / 2 + 34, 450 + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
            d.text((540 - tw / 2, 464), msg, font=f2, fill=(255, 255, 255))
        if t < M4["start"]: R.label(im, "HOW DO WE QUIET IT?", 540, 420, 48, bg=(255, 225, 77))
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
        if a.ndim > 1: a = a.mean(1)
        return a / (np.max(np.abs(a)) + 1e-6)
    def add(a, at, dur, g):
        a = a[: int(dur * SR)].copy(); k = min(len(a), int(0.15 * SR)); a[-k:] *= np.linspace(1, 0, k)
        s = int(at * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F1, M2, F3, F5 = LN["F1"], LN["M2"], LN["F3"], LN["F5"]
    land = F1["start"] + F1["dur"]
    add(ext("slide"), 0.05, land - 0.1, 0.4)                       # Crumb slides down the food pipe
    add(ext("slosh"), land, 0.8, 0.45)                             # splashes into the juice
    for w0 in squeeze_waves(): add(ext("squeeze"), w0, 1.2, 0.45)  # each squeeze ring
    add(ext("slosh"), M2["start"] + 0.4, 1.5, 0.3)                 # juices swept along
    sc_p = next(s for s in TL["scenes"] if s["name"] == "person")
    for h in person_growls(sc_p["start"], sc_p["end"]): add(ext("squeeze"), h, 0.7, 0.35)  # belly wobbles
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                   # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)
def render_part(i0, i1, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for fi in range(i0, i1): p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(out + ".tmp.mp4", out)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFB347")[:3]); g.add_color_stop_rgb(1, *hexc("#7A1F2B")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.0
    for k in range(3):
        c.arc(300, 400, 300 + k * 40, -0.9, 0.9); c.set_source_rgba(1, 0.9, 0.3, 0.6 - k * 0.15); c.set_line_width(12); c.stroke()
    stom_char(c, 300, 400, 0.62, t, "panic", look=(0.3, -0.3), arms="wave", phase=0.2, amp=0.8)
    crumb_char(c, 590, 715, 0.75, t, "shock", look=(-1, -0.4), arms="up")
    burst(c, 130, 150, 95, "#FFE14D")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 160))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1250 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    growl_text(img, 130, 160, 56, 1.0, "GRRR!")
    img.save(out, quality=92)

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
