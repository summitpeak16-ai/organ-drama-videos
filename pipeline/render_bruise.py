"""Organ Drama, self-drawn edition: 'Why do bruises change color?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "br")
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



def along(P, u):
    """Point at fraction u of a poly-line."""
    d = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L_ = max(0, min(1, u)) * sum(d)
    for k, s_ in enumerate(d):
        if L_ <= s_ or k == len(d) - 1: v = min(1, L_ / s_); return lerp(P[k][0], P[k + 1][0], v), lerp(P[k][1], P[k + 1][1], v)
        L_ -= s_

def wdrop(c, x, y, r, a=1.0, col="#7FD0F7"):
    if r < 1: return
    c.move_to(x, y - 2 * r); c.curve_to(x + r * 0.4, y - r, x + r, y - r * 0.5, x + r, y); c.arc(x, y, r, 0, math.pi)
    c.curve_to(x - r, y - r * 0.5, x - r * 0.4, y - r, x, y - 2 * r); c.close_path(); c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(max(2.5, r * 0.28)); c.stroke()

def mixc(a, b, u):
    ra, ga, ba, _ = hexc(a); rb, gb, bb, _ = hexc(b); u = max(0, min(1, u))
    return "#%02X%02X%02X" % tuple(int(255 * lerp(x, y, u)) for x, y in ((ra, rb), (ga, gb), (ba, bb)))

# ---------------- characters ----------------
SKINC = "#F6B994"
SKIN_D = "#D98C6A"
RBC = "#E0303F"
STAGES = [("RED", "#E0303F"), ("PURPLE", "#7A3FA8"), ("GREEN", "#6FAE3A"), ("YELLOW", "#EDC53F"), ("BROWN", "#A0703F")]

def skin_body(cc):  # a soft, slightly wavy square slab of skin
    cc.move_to(-205, -250); cc.curve_to(-120, -285, -40, -240, 0, -262); cc.curve_to(50, -285, 140, -245, 205, -265)
    cc.curve_to(240, -120, 235, 120, 215, 300); cc.curve_to(120, 335, -120, 335, -215, 300); cc.curve_to(-238, 120, -240, -120, -205, -250); cc.close_path()

def skin_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, shiver=0.0, owie=0.0):
    """The Skin: a peachy slab guy with tiny hairs and pores. Origin at his centre."""
    dx, dy = shake(t, 10 * shiver); x += dx * s; y += dy * s
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-370, 110 + sw), (370, -140 - abs(sw))
    elif arms == "up": la, ra = (-350, -170 + sw), (350, -170 - sw)
    elif arms == "point": la, ra = (-350, 150 + sw), (385, -60)
    elif arms == "shrug": la, ra = (-365, -20 + sw), (365, -20 - sw)
    else: la, ra = (-350, 210 + sw), (350, 200 - sw)
    limb(c, [(-215, 60), (-300, 120), la], 26, SKINC, hand=True, hand_r=26)
    limb(c, [(215, 60), (300, 120), ra], 26, SKINC, hand=True, hand_r=26)
    if legs:
        for side in (-1, 1): limb(c, [(side * 85, 300), (side * 92, 370), (side * 92, 420)], 26, SKINC)
        for side in (-1, 1): ellipse(c, side * 100, 428, 40, 18); fill_stroke(c, SKINC, OWb)
    for k in range(7):  # little hairs on top
        hx = -150 + 50 * k; hy = -262 + 10 * math.sin(k * 1.7)
        c.move_to(hx, hy); c.curve_to(hx + 4, hy - 30, hx + 16 + 4 * math.sin(t * 3 + k), hy - 44, hx + 22, hy - 60); stroke(c, 6, (0.35, 0.22, 0.15))
    gloss(c, skin_body, SKINC, hl_pos=(0.24, 0.12))
    c.save(); skin_body(c); c.clip()
    for k in range(14):  # pores / freckles
        a = k * 2.399; rr = 100 + 120 * ((k * 7) % 10) / 10
        px, py = rr * math.cos(a) * 0.85, 30 + rr * math.sin(a) * 1.15
        if abs(px) < 130 and -100 < py < 130: continue
        ellipse(c, px, py, 7, 6); c.set_source_rgba(*hexc(SKIN_D, 0.55)); c.fill()
    if owie > 0.02:  # a little bruise on his cheek
        ellipse(c, 150, 150, 46 * owie, 38 * owie); c.set_source_rgba(*hexc("#7A3FA8", 0.55)); c.fill()
    c.restore()
    c.set_source_rgba(*hexc(SKIN_D)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-150, 210); c.curve_to(-100, 230, -60, 230, -20, 214); c.stroke()
    c.move_to(40, 236); c.curve_to(80, 250, 120, 248, 160, 230); c.stroke()
    c.restore()
    hf_face(c, x, y + 5 * s, 1.12 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def cell_body(cc):
    ellipse(cc, 0, -150, 150, 140)

def cell_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0, col=RBC):
    """Bloop the blood cell: a glossy red disc girl with a dimple and a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (26 if talk else 9)
    if arms == "up": la, ra = (-215, -330 + sw), (215, -330 - sw)
    elif arms == "point": la, ra = (-235, -215 + sw), (220, -110)
    else: la, ra = (-215, -80 + sw), (215, -90 - sw)
    limb(c, [(-130, -170), (-175, -130), la], 15, col, hand=True, hand_r=16)
    limb(c, [(130, -170), (175, -130), ra], 15, col, hand=True, hand_r=16)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 4), (side * 48, 24)], 15, col)
    gloss(c, cell_body, col, hl_pos=(0.22, 0.18))
    # the dimple (biconcave centre) as a soft darker ring
    ellipse(c, 0, -150, 112, 102); c.set_source_rgba(*hexc(dark(col, 0.8), 0.45)); c.set_line_width(14); c.stroke()
    c.translate(95, -265); c.rotate(0.3); c.scale(0.5, 0.5)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FFB3DA")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); hf_face(c, 0, -165 * s * (1 - 0.2 * squash), 0.78 * s, t, "acid", mood, look, lashes=True, seed=1); c.restore()
    for k in range(2):
        a = t * 1.3 + k * 3.1; sparkle(c, x + 185 * s * math.cos(a), y - 160 * s + 185 * s * math.sin(a), (14 + 5 * math.sin(t * 5 + k)) * s)

def mini_rbc(c, x, y, r, rot=0.0, col=RBC):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, 0.75)
    ellipse(c, 0, 0, r, r); fill_stroke(c, col, max(3, r * 0.16)); ellipse(c, 0, 0, r * 0.5, r * 0.5); c.set_source_rgba(*hexc(dark(col, 0.75), 0.6)); c.fill(); c.restore()

def macro(c, x, y, s, t, k=0, chomp=0.0):
    """Cleanup cell (macrophage): a wobbly white blob with a big munching mouth."""
    c.save(); c.translate(x, y); c.scale(s, s)
    def bd(cc): fluff(cc, 0, 0, 70, t + k, 9)
    gloss(c, bd, "#F4F1FF", lw=7)
    for side in (-1, 1):
        ellipse(c, side * 22, -18, 11, 13); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 4)
        ellipse(c, side * 22 + 3, -15, 6, 7); c.set_source_rgb(0, 0, 0); c.fill()
    m = 6 + 20 * chomp
    c.move_to(-26, 22); c.curve_to(-14, 22 + m * 1.6, 14, 22 + m * 1.6, 26, 22); c.close_path(); c.set_source_rgba(*hexc("#6B1424")); c.fill_preserve(); stroke(c, 4)
    c.restore()

def table_edge(c, x, y):
    c.save(); c.translate(x, y)
    rrect(c, -40, -160, 700, 160, 26); fill_stroke(c, "#B5733B", OWb)
    c.move_to(-20, -60); c.line_to(640, -60); stroke(c, 6, (0.5, 0.28, 0.12))
    for k in range(4): c.move_to(40 + 150 * k, -130); c.curve_to(90 + 150 * k, -118, 120 + 150 * k, -140, 170 + 150 * k, -128); stroke(c, 4, (0.55, 0.32, 0.15))
    c.restore()

# ---------------- timings ----------------
def hit_t(): return 0.55
def crack_t(): return wtime("M1", "tiny", 0.4)
def broke_t(): return wtime("M1", "broke", 0.85)
def leak_t(): return wtime("F2", "leaked", 0.05)
def purple_t(): return wtime("F2", "purple", 0.85)
def clean_t(): return wtime("M2", "cleanup", 0.15)
def green_t(): return wtime("F3", "green", 0.6)
def yellow_t(): return wtime("F3", "yellow", 0.85)
def brown_t(): return wtime("M3", "brow", 0.08)
def fade_t(): return wtime("M3", "fades", 0.4)

def stage_col(t):
    ts = [0, purple_t(), green_t(), yellow_t(), brown_t()]; col = STAGES[0][1]; idx = 0
    for k in range(1, 5):
        if t >= ts[k]: col = mixc(STAGES[k - 1][1], STAGES[k][1], (t - ts[k]) / 0.35); idx = k
    return col, idx

SURF = 600
VY = 1180
CX, CY = 720, 900
SX, SY, SS = 250, 940, 0.58

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3", "M3"))
    ht, ck, bk, lk, cl, fd = hit_t(), crack_t(), broke_t(), leak_t(), clean_t(), fade_t()
    shx, shy = shake(t, 16 * max(0, 1 - (t - ht) / 0.4)) if t > ht else (0, 0)
    z = 1.0 + (0.06 * (1 - ease(t / 0.8)) if t < 0.8 else 0) + 0.05 * ease((t - lk) / 2.5)
    c.translate(W / 2 + shx, H * 0.5 + shy); c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    # outside air
    g = cairo.LinearGradient(0, 0, 0, SURF); g.add_color_stop_rgb(0, *hexc("#8ED0F5")[:3]); g.add_color_stop_rgb(1, *hexc("#CFEFFF")[:3]); c.set_source(g); c.paint()
    # table edge comes down, smacks, lifts away
    if t < ht: ty = lerp(-80, SURF, ease(t / ht) ** 1.5)
    else: ty = lerp(SURF, -120, ease((t - ht - 0.35) / 0.7))
    # dermis
    def skinp(cc):
        cc.move_to(-80, SURF + 8)
        for k in range(13): cc.curve_to(-80 + 100 * k + 30, SURF - 10, -80 + 100 * k + 70, SURF + 22, -80 + 100 * (k + 1), SURF + 8)
        cc.line_to(W + 100, H + 100); cc.line_to(-80, H + 100); cc.close_path()
    g = cairo.LinearGradient(0, SURF, 0, H); g.add_color_stop_rgb(0, *hexc("#F6B994")[:3]); g.add_color_stop_rgb(0.08, *hexc("#F6B994")[:3])
    g.add_color_stop_rgb(0.09, *hexc("#F2A39B")[:3]); g.add_color_stop_rgb(1, *hexc("#D9707E")[:3])
    skinp(c); c.set_source(g); c.fill_preserve(); stroke(c, OWb)
    c.move_to(-80, SURF + 115); c.curve_to(300, SURF + 95, 700, SURF + 135, W + 80, SURF + 112); stroke(c, 5, (0.72, 0.42, 0.36))
    for k in range(8):  # hair follicles
        hx = 70 + 135 * k
        c.move_to(hx, SURF + 160); c.curve_to(hx - 6, SURF + 80, hx + 8, SURF + 20, hx + 18, SURF - 70); stroke(c, 7, (0.35, 0.22, 0.15))
        ellipse(c, hx, SURF + 175, 16, 22); fill_stroke(c, "#E58C86", 5)
    for k in range(9):  # fat globules deep down
        ellipse(c, 60 + 125 * k, 1580 + 40 * (k % 2), 70, 55); fill_stroke(c, "#F9DC8C", 6)
    if t < ht + 1.4: table_edge(c, 520, ty)
    if ht < t < ht + 0.45:
        b_ = 1 - (t - ht) / 0.45; burst(c, 760, SURF - 20, 110 * b_ + 30, "#FFE14D")
    # the bruise pool: trapped blood spreading under the skin
    col, idx = stage_col(t)
    spread = ease((t - ck) / 2.2); fade = 1 - ease((t - fd) / 1.6)
    if spread > 0.01 and fade > 0.01:
        c.save(); c.translate(CX, CY); c.scale(1.25 * spread * (0.55 + 0.45 * fade), 0.82 * spread * (0.55 + 0.45 * fade))
        fluff(c, 0, 0, 230, t * 0.4, 10); c.set_source_rgba(*hexc(col, 0.78 * fade)); c.fill()
        c.restore()
        # leaked blood cells floating in the pool (eaten bit by bit)
        left = 14 - int(min(14, max(0, (t - cl - 0.6) / 0.25)))
        for k in range(left):
            a = k * 2.399 + t * 0.3; rr = (40 + 170 * ((k * 5) % 7) / 7) * spread
            mini_rbc(c, CX + rr * math.cos(a) * 1.2, CY + rr * math.sin(a) * 0.7, 20, rot=t + k, col=col)
    # blood vessel
    c.move_to(-60, VY); c.line_to(W + 60, VY); stroke(c, 110); c.move_to(-60, VY); c.line_to(W + 60, VY); c.set_source_rgba(*hexc("#C8364A")); c.set_line_width(92); c.stroke()
    c.move_to(-60, VY - 30); c.line_to(W + 60, VY - 30); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(12); c.stroke()
    for k in range(10):
        x = (k * 130 + t * 160) % (W + 120) - 60; mini_rbc(c, x, VY + 8 * math.sin(k), 26, rot=t * 2 + k)
    if t > ck:  # the crack in the vessel wall + blood squirting up
        e = ease((t - ck) / 0.3)
        c.move_to(CX - 40 * e, VY - 50); c.line_to(CX - 12, VY - 25); c.line_to(CX + 8, VY - 55); c.line_to(CX + 30 * e, VY - 28); stroke(c, 8)
        if t < fd:
            for k in range(5):
                v = ((t - ck) * 1.1 + k / 5) % 1; wdrop(c, CX - 40 + 20 * k, VY - 60 - 200 * v, 14, min(1, (1 - v) * 3), col="#E0303F")
    # cleanup cells come in and munch
    if t > cl:
        for k, (x0, y0, x1, y1) in enumerate(((1180, 760, 860, 790), (1180, 1010, 900, 990), (-120, 820, 560, 820))):
            u = ease((t - cl - 0.25 * k) / 0.9); x = lerp(x0, x1, u) + 20 * math.sin(t * 2 + k); y = lerp(y0, y1, u) + 12 * math.cos(t * 2.5 + k)
            ch = abs(math.sin(t * 7 + k)) if u > 0.95 else 0.3
            macro(c, x, y, 0.9 * (1 - 0.3 * (1 - fade)), t, k, ch)
    # the Skin
    if t < M1["start"]: em, ar = "panic", "up"
    elif t < F2["start"]: em, ar = "worried", "point"
    elif t < M2["start"]: em, ar = "shock", "idle"
    elif t < F3["start"]: em, ar = "happy", "point"
    elif t < M3["start"]: em, ar = "worried", "shrug"
    else: em, ar = "happy", "wave"
    skin_char(c, SX, SY + 6 * math.sin(t * 2.4), SS, t, em, (0.7, 0.1), ar, shiver=0.4 if t < ht + 0.6 else 0, owie=ease((t - ht) / 0.4) * fade)
    # Bloop the blood cell: rides in the vessel, then pops out of the crack and stands in her bruise
    if t < lk:
        u = ease(t / max(0.1, ck)); bx = lerp(120, CX, u); by = VY + 70
        cell_char(c, bx, by, 0.3, t, "shock" if t > ht else "happy", (0.6, -0.4), "up" if t > ht else "idle", rot=0.1 * math.sin(t * 6))
    else:
        u = ease((t - lk) / 0.45); bx = lerp(CX, 800, u); by = lerp(VY + 40, 1090, u) - 160 * math.sin(math.pi * u)
        pm = "happy" if t < purple_t() else "sass" if t < M2["start"] else "shock" if t < F3["start"] else "angry" if t < green_t() else "panic" if t < M3["start"] else "happy"
        pa = "up" if t < lk + 0.6 or t > fd else "point" if F2["start"] < t < M2["start"] or F3["start"] < t < M3["start"] else "idle"
        bob = abs(math.sin(t * 8)) * 8 * R.talking("acid", t)
        cell_char(c, bx, by - bob, lerp(0.3, 0.62, u), t, pm, (-0.8, -0.1), pa, squash=pulse(t, lk + 0.45, 0.08, 0.25), col=col)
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
        if t < F2["start"] - 0.1: tag(im, "INSIDE YOUR LEG", 540, 290, 50, (255, 225, 77))
        elif t < purple_t(): tag(im, "TRAPPED BLOOD = BRUISE", 540, 290, 48, (231, 76, 60), (255, 255, 255))
        elif t < M2["start"] - 0.1: tag(im, "RED, THEN PURPLE", 540, 290, 50, (190, 140, 230))
        elif t < F3["start"]: tag(im, "CLEANUP CELLS AT WORK", 540, 290, 48, (255, 255, 255))
        elif t < fd: tag(im, "BLOOD BREAKS DOWN = NEW COLORS", 540, 290, 40, (255, 225, 77))
        else: tag(im, "GONE IN ABOUT 2 WEEKS", 540, 290, 48, (127, 220, 150))
        if t > F2["start"]:  # colour strip: red -> purple -> green -> yellow -> brown
            d = ImageDraw.Draw(im); _, idx = stage_col(t); f = mont(22)
            for k, (nm, hx) in enumerate(STAGES):
                x = 540 + (k - 2) * 190; on = k <= idx; rr = 34 if k == idx else 26
                rgb = tuple(int(v * 255) for v in hexc(hx)[:3]) if on else (200, 200, 200)
                d.ellipse((x - rr, 400 - rr, x + rr, 400 + rr), fill=rgb, outline=(0, 0, 0), width=6)
                tw = d.textlength(nm, font=f); d.text((x - tw / 2, 442), nm, font=f, fill=(20, 20, 20) if on else (120, 120, 120))
                if k < 4: d.line((x + 40, 400, x + 150, 400), fill=(0, 0, 0), width=5)
        if t > M1["start"] + 0.3: tag(im, "BLOOD VESSEL", 300, 1262, 32, (255, 255, 255))
        if t > cl + 1.0 and t < fd + 0.8: tag(im, "CLEANUP CELLS", 870, 680, 30, (255, 255, 255))
    ops.append(labs)

# ---------------- scene 2: the real person with a healing bruise ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.52); z = 1.0 + 0.07 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.52)
    g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgb(0, *hexc("#9AD8F0")[:3]); g.add_color_stop_rgb(1, *hexc("#E3F6FF")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(540, 1000)
    for k in range(14):
        a = k * math.pi / 7 + t * 0.15; c.move_to(0, 0); c.arc(0, 0, 1500, a, a + 0.2); c.close_path(); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    c.restore()
    # sofa
    rrect(c, 40, 1010, 560, 380, 60); fill_stroke(c, "#E0795A", OWb); rrect(c, 70, 1190, 560, 200, 40); fill_stroke(c, "#F29A76", OWb)
    # body
    hx, hy, s = 330, 900, 1.1
    c.move_to(180, 1300); c.curve_to(185, 1110, 250, 1060, 330, 1055); c.curve_to(410, 1060, 475, 1110, 480, 1300); c.close_path(); fill_stroke(c, "#5B7BD6", OWb)
    # leg stretched out onto a footstool, bruise on the shin
    rrect(c, 760, 1300, 260, 150, 30); fill_stroke(c, "#8E5BB0", OWb)
    for lw, cc in ((92 + 2 * OWb, "#000000"), (92, "#2E3A5C")):
        c.move_to(400, 1260); c.line_to(600, 1265); c.set_source_rgba(*hexc(cc)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for lw, cc in ((80 + 2 * OWb, "#000000"), (80, R.SKIN)):
        c.move_to(610, 1262); c.line_to(930, 1250); c.set_source_rgba(*hexc(cc)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, 975, 1228, 50, 34); fill_stroke(c, R.SKIN, OWb)
    # bruise cycles through its colours, shrinking as it heals
    seq = [STAGES[k][1] for k in (0, 1, 2, 3, 4)]; q = min(3.999, 4 * ease(u * 1.1)); k = int(q)
    col = mixc(seq[k], seq[k + 1], (q - k) * 2.5); rr = 58 * (1 - 0.35 * u)
    c.save(); c.translate(790, 1252); c.scale(1.2, 0.7); fluff(c, 0, 0, rr, t, 9); c.set_source_rgba(*hexc(col, 0.85)); c.fill(); c.restore()
    for k in range(3):
        a = t * 2 + k * 2.1; sparkle(c, 790 + 110 * math.cos(a), 1240 + 70 * math.sin(a), 16 + 6 * math.sin(t * 6 + k))
    # head
    c.save(); c.translate(hx, hy); c.rotate(0.03 * math.sin(t * 3)); c.scale(s, s)
    for side in (-1, 1): ellipse(c, side * 118, 10, 22, 30); fill_stroke(c, dark(R.SKIN, 0.92), 6)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 120, 132), R.SKIN, lw=6, hl=False)
    c.move_to(-126, -8); c.curve_to(-150, -120, -90, -175, 0, -172); c.curve_to(90, -175, 150, -120, 126, -8)
    c.curve_to(112, -70, 60, -100, 10, -84); c.curve_to(-40, -106, -105, -76, -126, -8); c.close_path(); fill_stroke(c, "#6B3A1E", 6)
    for side in (-1, 1):
        ellipse(c, side * 48, -8, 25, 28); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 5)
        ellipse(c, side * 48 + 10, 2, 13, 14); c.set_source_rgba(*hexc("#3A2116")); c.fill(); ellipse(c, side * 48 + 5, -4, 5, 5); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(side * 30, -56); c.curve_to(side * 45, -66, side * 60, -66, side * 72, -54); stroke(c, 6)
        ellipse(c, side * 78, 38, 24, 14); c.set_source_rgba(1, 0.45, 0.45, 0.45); c.fill()
    ellipse(c, 0, 30, 15, 11); fill_stroke(c, dark(R.SKIN, 0.85), 5)
    c.move_to(-34, 66); c.curve_to(-14, 96, 14, 96, 34, 66); c.close_path(); c.set_source_rgba(*hexc("#5C1020")); c.fill_preserve(); stroke(c, 6)
    c.restore()
    def labs(im):
        tag(im, "HEALING IN PROGRESS", 540, 300, 52, (127, 220, 150))
        tag(im, "BRUISE", 790, 1150, 34, (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#FFF1C9" if who == "acid" else "#2E6E8E")); c.paint()
        if who == "acid": cell_char(c, ax, 560 + rr * 0.95, rr / 190, t, "happy", col=STAGES[3][1])
        else: skin_char(c, ax, 560 + rr * 0.1, rr / 290, t, "happy")
        c.restore(); ellipse(c, ax, 560, rr, rr); stroke(c, 5)

# ---------------- scene 3: BODY FIX ----------------
def icepack(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    gloss(c, lambda cc: rrect(cc, -80, -60, 160, 120, 34), "#7FC8F8", lw=7)
    for k in range(3):
        a = k * math.pi / 3; c.move_to(-34 * math.cos(a), -34 * math.sin(a)); c.line_to(34 * math.cos(a), 34 * math.sin(a))
    stroke(c, 8, (1, 1, 1)); c.restore()

def pillow_up(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-90, 30); c.curve_to(-100, -20, -70, -30, 0, -26); c.curve_to(70, -30, 100, -20, 90, 30); c.curve_to(60, 52, -60, 52, -90, 30); c.close_path(); fill_stroke(c, "#FFFFFF", 7)
    by = -50 - 10 * abs(math.sin(t * 5))
    c.move_to(0, by - 90); c.line_to(44, by - 40); c.line_to(16, by - 40); c.line_to(16, by); c.line_to(-16, by); c.line_to(-16, by - 40); c.line_to(-44, by - 40); c.close_path(); fill_stroke(c, "#2ECC71", 7)
    c.restore()

def doc_cross(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 80, 80), "#FFFFFF", lw=7, hl=False)
    rrect(c, -18, -55, 36, 110, 8); fill_stroke(c, "#E74C3C", 6); rrect(c, -55, -18, 110, 36, 8); fill_stroke(c, "#E74C3C", 6)
    c.rectangle(-16, -16, 32, 32); c.set_source_rgba(*hexc("#E74C3C")); c.fill(); c.restore()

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
    ks = [wtime("M4", "cold", 0.1), wtime("M4", "keep", 0.4), wtime("M4", "doctor", 0.7)]
    skin_char(c, 370, by, 0.55, t, "happy", look=(0.6, 0.2), arms="up" if end > 0 else "idle" if t < ks[0] else "point", legs=True)
    if end <= 0 and t >= ks[0]:
        q = sum(t >= k for k in ks) - 1; sc_ = back(min(1, (t - ks[q]) / 0.3)); px, py = 610, by - 60
        if q == 0: icepack(c, px, py, 0.95 * sc_, t)
        elif q == 1: pillow_up(c, px, py + 40, 0.95 * sc_, t)
        else: doc_cross(c, px, py, 0.95 * sc_, t)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    cell_char(c, 860, 1495 - hop, 0.74, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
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
    add(ext("hop"), hit_t() - 0.05, 0.4, 0.5)             # table smacks the leg
    add(ext("slide"), 0.9, 1.2, 0.2)                      # Bloop rides along the vessel
    add(ext("squeeze"), crack_t(), 0.35, 0.3)             # vessel wall cracks
    add(ext("slosh"), crack_t() + 0.3, 1.6, 0.3)          # blood spreads under the skin
    add(ext("hop"), leak_t(), 0.5, 0.4)                   # Bloop pops out of the crack
    add(ext("climb"), clean_t() + 0.1, 1.0, 0.25)         # cleanup cells crawl in
    add(ext("squeeze"), clean_t() + 1.2, 0.3, 0.22)       # munch
    add(ext("squeeze"), clean_t() + 1.9, 0.3, 0.22)       # munch
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)          # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)


def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#FFE9A8")[:3]); g.add_color_stop_rgb(1, *hexc("#7A3FA8")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    c.restore(); t = 99.3
    for k, (_, hx) in enumerate(STAGES):
        c.save(); c.translate(90 + 130 * k, 650); fluff(c, 0, 0, 52, k, 9); fill_stroke(c, hx, 6); c.restore()
    skin_char(c, 250, 330, 0.72, t, "panic", look=(0.6, 0.1), arms="up", owie=1.0)
    cell_char(c, 560, 590, 0.6, t, "sass", look=(-1, -0.1), arms="point", col=STAGES[2][1])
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

