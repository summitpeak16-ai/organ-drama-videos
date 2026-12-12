"""Organ Drama, self-drawn edition: 'Why do your screens make your eyes tired?' (no external art)."""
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
SCLERA = "#FFFFFF"
IRIS = "#3E8EDB"
LIDC = "#F6C39E"
DRIP = "#7FD0FF"   # Tear

def blend(h1, h2, u):
    a, b = hexc(h1), hexc(h2); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * (a[i] + (b[i] - a[i]) * u)) for i in range(3))

def body_blink(t, times, dur=0.28):
    for bt in times:
        if bt <= t < bt + dur: return math.sin(math.pi * (t - bt) / dur)
    return 0.0

def eye_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=True, dry=0.0, lid=0.0, squeeze=0.0):
    """Eye: a round eyeball guy with a blue iris on his forehead. Origin at his feet."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (22 if talk else 7)
    if arms == "wave": la, ra = (-300, -160 + sw), (300, -470 - abs(sw))
    elif arms == "point": la, ra = (-300, -140 + sw), (330, -330)
    elif arms == "rub": la, ra = (-120, -410 + sw), (300, -150 - sw)
    elif arms == "up": la, ra = (-290, -480 + sw), (290, -480 - sw)
    else: la, ra = (-295, -130 + sw), (295, -140 - sw)
    LIMB = "#F2F2F2"
    if legs:
        for side in (-1, 1): limb(c, [(side * 70, -80), (side * 74, -40), (side * 76, -10)], 22, LIMB)
        for side in (-1, 1): ellipse(c, side * 86, -8, 36, 15); fill_stroke(c, "#5A6B7C", OWb)
    limb(c, [(-200, -300), (-255, -250), la], 22, LIMB, hand=True, hand_r=22)
    limb(c, [(200, -300), (255, -250), ra], 22, LIMB, hand=True, hand_r=22)
    R_ = 235 * (1 - 0.05 * squeeze)
    cy = -290
    def body(cc): ellipse(cc, 0, cy, R_ * (1 + 0.04 * squeeze), R_)
    gloss(c, body, blend(SCLERA, "#F1DCD0", dry), hl=dry < 0.6, hl_pos=(0.28, 0.22))
    # red veins when dry
    if dry > 0.05:
        c.save(); body(c); c.clip(); c.set_source_rgba(0.85, 0.12, 0.18, min(1, dry * 1.2)); c.set_line_width(5)
        for k in range(8):
            a = k * 2 * math.pi / 8 + 0.3; r0 = R_ * 1.02
            x0, y0 = r0 * math.cos(a), cy + r0 * math.sin(a)
            x1, y1 = 0.62 * R_ * math.cos(a + 0.18), cy + 0.62 * R_ * math.sin(a + 0.18)
            c.move_to(x0, y0); c.curve_to(lerp(x0, x1, 0.4) + 14, lerp(y0, y1, 0.4), lerp(x0, x1, 0.7) - 12, lerp(y0, y1, 0.7), x1, y1); c.stroke()
            c.move_to(lerp(x0, x1, 0.5), lerp(y0, y1, 0.5)); c.line_to(lerp(x0, x1, 0.5) + 30 * math.cos(a + 1.2), lerp(y0, y1, 0.5) + 30 * math.sin(a + 1.2)); c.stroke()
        c.restore()
    # iris on the forehead
    ix, iy = look[0] * 10, cy - 135 + look[1] * 6
    ellipse(c, ix, iy, 66, 62); c.set_source_rgba(*hexc(IRIS)); c.fill_preserve(); stroke(c, 6)
    c.set_source_rgba(*hexc("#1F5FA0")); c.set_line_width(3)
    for k in range(12):
        a = k * math.pi / 6; c.move_to(ix + 34 * math.cos(a), iy + 32 * math.sin(a)); c.line_to(ix + 58 * math.cos(a), iy + 54 * math.sin(a)); c.stroke()
    ellipse(c, ix, iy, 30, 30); c.set_source_rgba(*hexc("#111111")); c.fill()
    ellipse(c, ix - 16, iy - 18, 13, 13); c.set_source_rgb(1, 1, 1); c.fill()
    # tear film shine (fades as he dries)
    if dry < 0.95:
        c.save(); body(c); c.clip()
        c.arc(0, cy, R_ * 0.9, math.pi * 1.1, math.pi * 1.45); c.set_source_rgba(0.55, 0.85, 1, 0.55 * (1 - dry)); c.set_line_width(16); c.stroke()
        c.restore()
    # big eyelid blink over the whole body
    if lid > 0.01:
        c.save(); body(c); c.clip()
        yb = cy - R_ + 2 * R_ * lid
        c.move_to(-R_ - 10, cy - R_ - 10); c.line_to(R_ + 10, cy - R_ - 10); c.line_to(R_ + 10, yb - 30); c.curve_to(R_ * 0.4, yb + 30, -R_ * 0.4, yb + 30, -R_ - 10, yb - 30); c.close_path()
        c.set_source_rgba(*hexc(LIDC)); c.fill_preserve(); stroke(c, 7); c.restore()
    body(c); stroke(c, OWb)
    # lashes on top
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.2
        x0, y0 = R_ * math.cos(a), cy + R_ * math.sin(a)
        c.move_to(x0, y0); c.curve_to(x0 + 10 * math.cos(a), y0 + 30 * math.sin(a), x0 + 36 * math.cos(a) + (k - 3) * 6, y0 + 44 * math.sin(a), x0 + 48 * math.cos(a) + (k - 3) * 10, y0 + 52 * math.sin(a))
        stroke(c, 7)
    c.restore()
    if lid < 0.55:
        hf_face(c, x, y - 255 * s, 0.85 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def drip_path(cc):
    cc.move_to(0, -345); cc.curve_to(55, -260, 122, -215, 122, -125)
    cc.arc(0, -125, 122, 0, math.pi)
    cc.curve_to(-122, -215, -55, -260, 0, -345); cc.close_path()

def drip_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Tear: a little tear-drop girl with a pink bow. Origin at her bottom centre."""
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

def phone(c, x, y, w, h, t, rot=0.0, glow=1.0, front=True):
    c.save(); c.translate(x, y); c.rotate(rot)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, max(w, h) * 1.3)
        g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.45 * glow); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
        c.set_source(g); ellipse(c, 0, 0, max(w, h) * 1.3, max(w, h) * 1.3); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, w * 0.14); fill_stroke(c, "#22252B", 7)
    if front:
        c.save(); rrect(c, -w / 2 + w * 0.07, -h / 2 + h * 0.06, w * 0.86, h * 0.88, w * 0.08); c.clip()
        g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, 0.55, 0.85, 1); g.add_color_stop_rgb(1, 0.25, 0.5, 0.95)
        c.set_source(g); c.paint()
        off = (t * h * 0.35) % (h * 0.32)   # endless scrolling feed
        for k in range(-1, 5):
            yy = -h / 2 + h * 0.08 + k * h * 0.32 - off
            rrect(c, -w * 0.36, yy, w * 0.72, h * 0.18, 12); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
            rrect(c, -w * 0.36, yy + h * 0.21, w * 0.5, h * 0.035, 6); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
        c.restore()
    c.restore()

# ---------------- timings ----------------
def drop_t(): return 0.45
def stare_t(): return wtime("M2", "stare", 0.15)
def less_t(): return wtime("M2", "less", 0.6)
def dry_t(): return wtime("M2", "dry", 0.85)
def focus_t(): return wtime("F3", "focus", 0.2)
def squeeze_t(): return wtime("F3", "squeez", 0.4)
def burn_t(): return wtime("M3", "burn", 0.65)
def blurry_t(): return wtime("M3", "blurr", 0.85)

def dry_at(t):
    return 0.15 * ease((t - wtime("M1", "dry", 0.6)) / 0.8) + 0.85 * ease((t - dry_t()) / 1.2)

GY = 1300

# ---------------- scene 1: inside the eye socket ----------------
def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    st_, ls_, dt_, ft_, qt_ = stare_t(), less_t(), dry_t(), focus_t(), squeeze_t()
    z = 1.0 + 0.04 * min(1, t / 16)
    if t < 0.8: z += 0.06 * (1 - ease(t / 0.8))
    z += 0.05 * ease((t - ft_) / 0.9)
    c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
    tissue_bg(c, t, top="#5A1F33", bot="#A9445A")
    # phone glowing in from outside + blue light beam onto the eye
    px, py = 800, 560
    c.move_to(px - 60, py + 60); c.line_to(px + 60, py + 120); c.line_to(560, 1180); c.line_to(140, 1050); c.close_path()
    c.set_source_rgba(0.55, 0.8, 1, 0.13 + 0.03 * math.sin(t * 5)); c.fill()
    phone(c, px, py, 210, 380, t, rot=0.12)
    # lower eyelid shelf
    c.move_to(-40, GY + 40); c.curve_to(300, GY - 30, 780, GY - 30, W + 40, GY + 40); c.line_to(W + 40, H + 40); c.line_to(-40, H + 40); c.close_path()
    g = cairo.LinearGradient(0, GY, 0, GY + 300); g.add_color_stop_rgb(0, *hexc("#F7B9A6")[:3]); g.add_color_stop_rgb(1, *hexc("#E07F7F")[:3])
    c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    for k in range(22):  # lower lashes along the rim
        lx = 20 + k * 50; ly = GY + 40 - 70 * math.sin(math.pi * (lx + 40) / (W + 80)) * 0.95 + 4
        c.move_to(lx, ly); c.curve_to(lx - 4, ly + 30, lx - 14, ly + 50, lx - 24, ly + 62); stroke(c, 6)
    # eye guy
    ex = 360
    blinks = [1.6, 4.0, 6.6, 8.6, 14.9]   # normal blinking, then almost none while staring
    blinks = [b for b in blinks if not (st_ < b < 14.5)]
    lid = body_blink(t, blinks)
    dry = dry_at(t)
    sqv = 0.0
    if t > qt_ - 0.1: sqv = ease((t - qt_ + 0.1) / 0.4) * (0.75 + 0.25 * math.sin(t * 22))
    em = "happy" if t < M1["start"] + 0.6 else "worried" if t < M2["start"] else "sass" if t < dt_ else "worried"
    if t > qt_: em = "panic"
    arms = "wave" if M1["start"] < t < M1["start"] + 1.2 else "point" if M2["start"] < t < ls_ + 0.4 else "rub" if dt_ < t < F3["start"] else "idle"
    look = (0.9, -0.5) if st_ < t < F3["start"] else (0.7, 0.1)
    sx_, sy_ = shake(t, 5 * sqv)
    eye_char(c, ex + sx_, GY + 6 + sy_, 0.95, t, em, look, arms, dry=dry, lid=lid, squeeze=sqv)
    # focus muscle ring squeezing around the eye
    ma = ease((t - ft_ + 0.2) / 0.5)
    if ma > 0.01:
        cy = GY + 6 - 290 * 0.95; rr = 260 * (1 - 0.07 * sqv)
        c.save(); c.translate(ex + sx_, cy + sy_)
        ellipse(c, 0, 0, rr * 1.04, rr); c.set_source_rgba(0, 0, 0, ma); c.set_line_width(46); c.stroke()
        ellipse(c, 0, 0, rr * 1.04, rr); c.set_source_rgba(0.88, 0.3, 0.33, ma); c.set_line_width(32); c.stroke()
        c.set_source_rgba(0.6, 0.12, 0.16, ma); c.set_line_width(4)
        for k in range(36):
            a = k * 2 * math.pi / 36 + t * 0.3
            c.move_to((rr * 1.04 - 12) * math.cos(a), (rr - 12) * math.sin(a)); c.line_to((rr * 1.04 + 12) * math.cos(a + 0.05), (rr + 12) * math.sin(a + 0.05)); c.stroke()
        c.restore()
    # Tear drops in, then slides over to wet the drying eye
    hx = 830
    if t > dt_ - 0.2: hx = lerp(830, 755, ease((t - dt_ + 0.2) / 0.9))
    hy = GY - 34 + (0 if hx > 800 else -0)
    if t < 0.6: hy = lerp(420, hy, back(t / 0.6))
    bob = 5 * math.sin(t * 3) + abs(math.sin(t * 8)) * 12 * R.talking("acid", t)
    sqz = pulse(t, 0.6, 0.08, 0.25)
    dm = "shock" if t < F1["start"] + 0.8 else "happy" if t < dt_ else "worried" if t < qt_ else "shock"
    drip_char(c, hx, hy - bob, 0.7, t, dm, look=(-1, -0.2), arms="up" if t < 1.5 else "point" if F2["start"] < t < F2["start"] + F2["dur"] or F3["start"] < t < F3["start"] + F3["dur"] else "idle",
              squash=sqz, rot=-0.18 * math.sin(math.pi * ease((t - dt_ + 0.2) / 0.9)) if t > dt_ - 0.2 else 0.0)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 640 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: tag(im, "2 HOURS ON THE PHONE", 540, 290, 44, (255, 255, 255))
        elif t < F2["start"]: tag(im, "THE EYE", 540, 290, 46, (255, 225, 77))
        elif t < M2["start"]: tag(im, "WORN OUT BY THE SCREEN?", 540, 290, 44, (120, 200, 255))
        elif t < F3["start"]: tag(im, "STARING = FEWER BLINKS", 540, 290, 44, (231, 76, 60), (255, 255, 255))
        else: tag(im, "FOCUS MUSCLE: ALWAYS SQUEEZING", 540, 290, 40, (255, 225, 77))
        if M2["start"] - 0.1 < t < F3["start"] + 0.3:
            d = ImageDraw.Draw(im); a = back(min(1, (t - M2["start"] + 0.1) / 0.3))
            n = int(round(lerp(15, 5, ease((t - ls_ + 0.3) / 0.8))))
            x0, y0 = 50, 400
            d.rounded_rectangle((x0, y0, x0 + int(400 * a), y0 + int(210 * a)), radius=30, fill=(255, 255, 255), outline=(0, 0, 0), width=7)
            if a > 0.6:
                d.text((x0 + 30, y0 + 22), "BLINKS / MIN", font=mont(40), fill=(20, 20, 20))
                f = _AF.setdefault(("cnt", 110), ImageFont.truetype(ANT, 110))
                col = (231, 76, 60) if n < 10 else (26, 160, 120)
                d.text((x0 + 40, y0 + 64), str(n), font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
                if n < 15: d.text((x0 + 210, y0 + 100), "▼ LESS", font=mont(36), fill=(231, 76, 60))
        if t > 2.6:
            tag(im, "TEAR", 830 if t < dry_t() else 755, 1390, 34, (143, 211, 255))
            if t > focus_t(): tag(im, "FOCUS MUSCLE", 360, 760, 34, (255, 140, 150))
    ops.append(labs)

# ---------------- scene 2: the real person ----------------
def tired_closeup(c, x, y, r, t, blur):
    c.save(); ellipse(c, x, y, r, r); c.clip()
    c.set_source_rgba(*hexc(SKIN)); c.paint()
    def eye_shape(cc, dx=0, dy=0):
        cc.move_to(x - r * 0.75 + dx, y + dy); cc.curve_to(x - r * 0.3 + dx, y - r * 0.55 + dy, x + r * 0.3 + dx, y - r * 0.55 + dy, x + r * 0.75 + dx, y + dy)
        cc.curve_to(x + r * 0.3 + dx, y + r * 0.45 + dy, x - r * 0.3 + dx, y + r * 0.45 + dy, x - r * 0.75 + dx, y + dy); cc.close_path()
    for gi, (dx, al) in enumerate(((0, 1.0),) + (((r * 0.16 * blur, 0.45),) if blur > 0.02 else ())):
        c.push_group()
        eye_shape(c, dx); c.set_source_rgb(1, 0.96, 0.95); c.fill_preserve(); c.save(); c.clip()
        c.set_source_rgba(0.85, 0.15, 0.2, 0.9); c.set_line_width(4)
        for k in range(6):
            a = math.pi * (0.1 + 0.16 * k) * (1 if k % 2 else -1)
            c.move_to(x + dx + (r * 0.75 if k % 2 else -r * 0.75), y + (k - 3) * 10); c.curve_to(x + dx + (r * 0.5 if k % 2 else -r * 0.5), y + (k - 3) * 18, x + dx + (r * 0.4 if k % 2 else -r * 0.4), y + (k - 3) * 6, x + dx + (r * 0.3 if k % 2 else -r * 0.3), y + (k - 3) * 12); c.stroke()
        ellipse(c, x + dx, y + 4, r * 0.3, r * 0.3); c.set_source_rgba(*hexc("#6B4226")); c.fill()
        ellipse(c, x + dx, y + 4, r * 0.14, r * 0.14); c.set_source_rgba(0.05, 0.05, 0.05, 1); c.fill()
        ellipse(c, x + dx - r * 0.1, y - r * 0.08, r * 0.06, r * 0.06); c.set_source_rgb(1, 1, 1); c.fill()
        # droopy upper lid
        c.rectangle(x - r, y - r, 2 * r, r * 0.78 + 4 * math.sin(t * 2)); c.set_source_rgba(*hexc("#E8A988")); c.fill()
        c.restore(); eye_shape(c, dx); stroke(c, 6)
        c.pop_group_to_source(); c.paint_with_alpha(al)
    c.restore()
    ellipse(c, x, y, r, r); stroke(c, 12)
    c.move_to(x - r * 0.7, y + r * 0.7); c.line_to(x - r * 1.25, y + r * 1.25); stroke(c, 30, (0.25, 0.2, 0.15))

def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.45); z = 1.0 + 0.06 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.45)
    g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, *hexc("#1E2A4A")[:3]); g.add_color_stop_rgb(1, *hexc("#33476E")[:3]); c.set_source(g); c.paint()
    rrect(c, 640, 1020, 300, 300, 20); fill_stroke(c, "#2A3A5E", 6)   # night window
    ellipse(c, 860, 1080, 34, 34); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill()
    for k in range(6): sparkle(c, 680 + (k * 47) % 230, 1060 + (k * 71) % 220, 7)
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#4B3A5E")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    bt, bl = burn_t(), blurry_t()
    pxx, fy, s = 300, 1390, 0.72
    R.standing_person(c, pxx, fy, s, t, "human", "worried", "#9B6FD0", pants="#3D4A5C", hair="#3B2416", arm_r=-1.2 + 0.06 * math.sin(t * 2))
    # blue screen glow on the face + phone in hand
    hx, hy = pxx + 116 * s, fy - 829 * s
    g = cairo.RadialGradient(pxx, fy - 790 * s, 10, pxx, fy - 790 * s, 200); g.add_color_stop_rgba(0, 0.55, 0.8, 1, 0.35); g.add_color_stop_rgba(1, 0.55, 0.8, 1, 0)
    c.set_source(g); ellipse(c, pxx, fy - 790 * s, 200, 200); c.fill()
    phone(c, hx + 10, hy, 70, 130, t, rot=-0.15, glow=0.6, front=False)
    mag = back(min(1, (t - st) / 0.4))
    if mag > 0.02: tired_closeup(c, 790, 860, 160 * mag, t, ease((t - bl + 0.1) / 0.4))
    if t > bt - 0.1:  # burning sting marks around the eye
        a = min(1, (t - bt + 0.1) * 4)
        for k in range(6):
            ang = -math.pi * 0.9 + k * math.pi * 0.36; r0 = 190 + 10 * math.sin(t * 12 + k)
            c.move_to(790 + r0 * math.cos(ang), 860 + r0 * math.sin(ang)); c.line_to(790 + (r0 + 40) * math.cos(ang), 860 + (r0 + 40) * math.sin(ang))
            c.set_source_rgba(0.95, 0.3, 0.2, a); c.set_line_width(10); c.stroke()
    def labs(im):
        if t < bt - 0.2: tag(im, "EYES ACHE", 540, 330, 46, (255, 225, 77))
        elif t < bl - 0.1: tag(im, "EYES ACHE + BURN", 540, 330, 46, (231, 76, 60), (255, 255, 255))
        elif t < F4["start"]: tag(im, "BLURRY VISION", 540, 330, 46, (255, 255, 255))
        else: tag(im, "DIGITAL EYE STRAIN", 540, 330, 46, (120, 200, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#8E3A55")); c.paint()
        if who == "acid": drip_char(c, ax, 560 + rr * 1.05, rr / 175, t, "worried" if t > F4["start"] else "happy")
        else: eye_char(c, ax, 560 + rr * 1.3, rr / 230, t, "worried", legs=False, dry=1.0)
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
    eye_char(c, 370, 1525 - bob, 0.72, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True, dry=0.0, lid=body_blink(t, [st + 1.2, st + 4.0, st + 6.5]))
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    drip_char(c, 850, 1515 - hop, 0.85, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "every", 0.02), wtime("M4", "blink", 0.6), wtime("M4", "arm", 0.85)]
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
    add(ext("hop"), drop_t() + 0.1, 0.4, 0.45)           # Tear drops in
    add(ext("slide"), dry_t() - 0.2, 1.0, 0.4)           # Tear slides over to the drying eye
    add(ext("squeeze"), squeeze_t(), 1.2, 0.45)          # focus muscle squeezes
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)         # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#7FB8FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1A2348")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.3
    phone(c, 1130, 640, 130, 230, 2.0, rot=0.2, glow=1.0)
    eye_char(c, 280, 700, 0.55, t, "panic", look=(0.4, -0.3), arms="up", legs=True, dry=1.0)
    drip_char(c, 600, 700, 0.6, t, "shock", look=(-1, -0.4), arms="up")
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

