"""Organ Drama, self-drawn edition: 'Why do we get goosebumps?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "gb_build")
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
SKINC = "#F6C09C"     # friendly peach Skin guy
SKIN_D = "#C98563"
ICE = "#DDF4FF"       # snowflake girl
ICE_D = "#7FC4EA"

def skin_body(cc):
    rrect(cc, -215, -235, 430, 470, 150)

def skin_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, goose=0.0, shiver=0.0):
    """Skin: a soft peach skin-patch guy with a little tuft of hairs. Origin at body centre."""
    x += shiver * 5 * math.sin(t * 55)
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-330, -40 + sw), (330, -170 - abs(sw))
    elif arms == "up": la, ra = (-300, -220 + sw), (300, -220 - sw)
    elif arms == "hug": la, ra = (-120, 60 + sw * 0.3), (120, 50 - sw * 0.3)
    else: la, ra = (-330, 170 + sw), (330, 150 - sw)
    limb(c, [(-200, 40), (-280, 80), la], 24, SKINC, hand=True, hand_r=24)
    limb(c, [(200, 40), (280, 80), ra], 24, SKINC, hand=True, hand_r=24)
    if legs:
        for side in (-1, 1): limb(c, [(side * 90, 220), (side * 100, 290), (side * 95, 340)], 24, SKINC)
        for side in (-1, 1): ellipse(c, side * 100, 345, 36, 17); fill_stroke(c, SKINC, OWb)
    # tuft of hairs on top: lean over when relaxed, stand straight up with goosebumps
    for k in range(5):
        hx = -110 + k * 55; a = lerp(0.85, 0.05, goose) + 0.05 * math.sin(t * 3 + k)
        c.move_to(hx, -228); c.line_to(hx + 70 * math.sin(a), -228 - 70 * math.cos(a)); stroke(c, 9, (0.29, 0.17, 0.11))
    gloss(c, skin_body, SKINC, hl_pos=(0.3, 0.14))
    # pores / goosebumps on the body
    for k, (px_, py_) in enumerate([(-150, -150), (140, -160), (-170, 120), (160, 110), (-60, 190), (80, 200), (175, -20), (-180, -10)]):
        r_ = 5 + 9 * goose
        ellipse(c, px_, py_, r_, r_); c.set_source_rgba(*hexc(SKIN_D if goose < 0.3 else light(SKINC, 0.2))); c.fill_preserve()
        if goose > 0.3: stroke(c, 3)
        else: c.new_path()
    c.restore()
    hf_face(c, x, y - 10 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def flake_char(c, x, y, s, t, mood="happy", look=(0, 0), rot=0.0, squash=0.0):
    """Flurry: a little snowflake girl with a pink bow. Origin at her centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.15 * squash), s * (1 - 0.15 * squash))
    talk = R.talking("acid", t); wig = math.sin(t * (9 if talk else 3)) * (0.12 if talk else 0.05)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6 + wig * (1 if k % 2 else -1)
        ca, sa = math.cos(a), math.sin(a)
        segs = [((0, 0), (200, 0))]
        for d0 in (95, 150):
            for sd in (-1, 1): segs.append(((d0, 0), (d0 + 45, sd * 48)))
        for lw, col in ((38, "#000000"), (22, ICE)):
            for (p0, p1) in segs:
                c.move_to(p0[0] * ca - p0[1] * sa, p0[0] * sa + p0[1] * ca); c.line_to(p1[0] * ca - p1[1] * sa, p1[0] * sa + p1[1] * ca)
                c.set_source_rgba(*hexc(col)); c.set_line_width(lw if lw == 22 or p0 == (0, 0) else lw - 6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        ellipse(c, 205 * ca, 205 * sa, 13, 13); fill_stroke(c, "#FFFFFF", 5)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 122, 118), ICE, hl_pos=(0.28, 0.2))
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(60 * s, -112 * s); c.rotate(0.3); c.scale(0.5 * s, 0.5 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, 4 * s, 0.68 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

def wtime(lid, word, frac=0.4):
    ln = LN[lid]
    for w in ln.get("words", []):
        if w[0].lower().strip(",.!?").startswith(word): return w[1]
    return ln["start"] + ln["dur"] * frac

# ---------------- scene 1: inside the skin ----------------
SURF = 820
HAIRS = [150, 390, 640]
LAND = (520, SURF - 95)

def land_t(): return LN["F1"]["start"] + LN["F1"]["dur"] - 0.5
def sig_t(): return wtime("M2", "nerves", 0.6)
def sq_t(): return max(sig_t() + 0.6, wtime("M2", "squeeze", 0.85))
def goose_at(t): return ease((t - sq_t()) / 0.6)

def surf_y(x, g):
    return SURF - sum(30 * g * math.exp(-((x - hx) / 55) ** 2) for hx in HAIRS)

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    land = land_t(); st = sig_t(); sq = sq_t(); g = goose_at(t)
    u = t / max(1, F3["start"] + F3["dur"]); z = 1.0 + 0.05 * u
    fz = ease((t - F3["start"]) / 0.8); z += 0.12 * fz
    px, py = lerp(540, 515, fz), lerp(960, 900, fz)
    jolt = pulse(t, sq, 0.08, 0.4); shy = -10 * jolt
    c.translate(W / 2, H / 2 + shy); c.scale(z, z); c.translate(-px, -py)
    # cold outside air
    gr = cairo.LinearGradient(0, 0, 0, SURF); gr.add_color_stop_rgb(0, *hexc("#7CC6F2")[:3]); gr.add_color_stop_rgb(1, *hexc("#D6F0FF")[:3])
    c.set_source(gr); c.rectangle(-200, -200, W + 400, SURF + 260); c.fill()
    for k in range(26):  # drifting snow specks
        sx_ = (k * 173 + 40 * math.sin(t * 0.8 + k)) % (W + 200) - 100; sy_ = (k * 97 + t * (60 + k % 5 * 15)) % (SURF + 100) - 100
        ellipse(c, sx_, sy_, 6 + k % 3 * 3, 6 + k % 3 * 3); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
    for k in range(3):  # wind streaks
        yy = 200 + k * 170; xx = (t * 260 + k * 400) % (W + 600) - 300
        c.move_to(xx, yy); c.curve_to(xx + 80, yy - 30, xx + 160, yy + 30, xx + 260, yy); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(8); c.stroke()
    # skin layers (cross-section)
    def top_edge(cc, close_to):
        cc.move_to(-200, surf_y(-200, g))
        for xx in range(-200, W + 220, 20): cc.line_to(xx, surf_y(xx, g))
        cc.line_to(W + 200, close_to); cc.line_to(-200, close_to); cc.close_path()
    gr = cairo.LinearGradient(0, SURF, 0, H); gr.add_color_stop_rgb(0, *hexc("#EE9C93")[:3]); gr.add_color_stop_rgb(1, *hexc("#B9545A")[:3])
    top_edge(c, H + 200); c.set_source(gr); c.fill()
    c.save(); c.translate(0, 0)
    def epi(cc):
        cc.move_to(-200, surf_y(-200, g))
        for xx in range(-200, W + 220, 20): cc.line_to(xx, surf_y(xx, g))
        for xx in range(W + 200, -220, -20): cc.line_to(xx, SURF + 120 + 10 * math.sin(xx / 70))
        cc.close_path()
    epi(c); c.set_source_rgba(*hexc("#F6C09C")); c.fill_preserve(); stroke(c, 7)
    c.restore()
    # blood vessels wiggling in the dermis
    for k, yy in enumerate((1560, 1760)):
        c.move_to(-50, yy)
        for xx in range(-50, W + 100, 60): c.line_to(xx, yy + 25 * math.sin(xx / 90 + k + t * 0.6))
        c.set_source_rgba(*hexc("#8E2B3B")); c.set_line_width(30); c.stroke()
        c.move_to(-50, yy)
        for xx in range(-50, W + 100, 60): c.line_to(xx, yy + 25 * math.sin(xx / 90 + k + t * 0.6))
        c.set_source_rgba(*hexc("#D64E5E")); c.set_line_width(18); c.stroke()
    # nerve: main line from the Skin guy, branches up to each hair muscle
    lean = lerp(0.6, 0.04, g)
    musc = []
    for hx in HAIRS:
        pore = (hx, surf_y(hx, g)); dx, dy = math.sin(lean), -math.cos(lean)
        P = (pore[0] - 250 * dx, pore[1] - 250 * dy); A = (hx + 115, SURF + 128)
        musc.append((pore, P, A, (dx, dy)))
    NY = SURF + 500
    def nerve_main(cc): cc.move_to(810, 1240); cc.curve_to(700, NY + 40, 400, NY - 30, 60, NY)
    for lw, col in ((22, "#000000"), (12, "#FFD54A")):
        nerve_main(c); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
        for (pore, P, A, d) in musc:
            mx, my = (P[0] + A[0]) / 2, (P[1] + A[1]) / 2
            c.move_to(mx + 20, NY - 5); c.curve_to(mx + 30, NY - 120, mx, my + 80, mx, my + 10); c.set_source_rgba(*hexc(col)); c.set_line_width(lw * 0.8); c.stroke()
    if st <= t < sq + 0.1:  # signal zips along the nerve
        p = ease((t - st) / max(0.3, sq - st))
        for (pore, P, A, d) in musc:
            mx, my = (P[0] + A[0]) / 2, (P[1] + A[1]) / 2
            sx_, sy_ = lerp(810, mx + 20, min(1, p * 1.25)), lerp(1240, NY, min(1, p * 1.25)) if p < 0.8 else lerp(NY, my + 20, (p - 0.8) / 0.2)
            ellipse(c, sx_, sy_, 22, 22); c.set_source_rgba(1, 1, 0.6, 1); c.fill_preserve(); stroke(c, 4)
    # hair follicles, hairs and the tiny muscles
    for i, (pore, P, A, (dx, dy)) in enumerate(musc):
        wob = 0.04 * math.sin(t * 2 + i) * (1 - g)
        ddx, ddy = math.sin(lean + wob), -math.cos(lean + wob)
        root = (pore[0] - 300 * ddx, pore[1] - 300 * ddy)
        c.move_to(*pore); c.line_to(*root); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(62); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(*pore); c.line_to(*root); c.set_source_rgba(*hexc("#FBE0C8")); c.set_line_width(48); c.stroke()
        ellipse(c, root[0], root[1], 40, 40); fill_stroke(c, "#FBE0C8", 7)
        ellipse(c, root[0], root[1], 22, 22); fill_stroke(c, "#4A2C22", 4)
        tip = (pore[0] + 260 * ddx, pore[1] + 260 * ddy)
        c.move_to(*root); c.line_to(*tip); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(20); c.stroke()
        c.move_to(*root); c.line_to(*tip); c.set_source_rgba(*hexc("#5B3424")); c.set_line_width(11); c.stroke()
        # arrector pili muscle: a red spindle that thickens as it squeezes
        mw = 26 + 18 * g
        ang = math.atan2(A[1] - P[1], A[0] - P[0]); L_ = math.hypot(A[0] - P[0], A[1] - P[1])
        c.save(); c.translate(*P); c.rotate(ang)
        c.move_to(0, 0); c.curve_to(L_ * 0.3, -mw, L_ * 0.7, -mw, L_, 0); c.curve_to(L_ * 0.7, mw, L_ * 0.3, mw, 0, 0); c.close_path()
        fill_stroke(c, "#E0453C" if g > 0.2 else "#C25A55", 6)
        for k in range(1, 4):
            c.move_to(L_ * k / 4, -mw * 0.55); c.line_to(L_ * k / 4 + 6, mw * 0.55); c.set_source_rgba(0.5, 0.1, 0.1, 0.5); c.set_line_width(3); c.stroke()
        c.restore()
    # the Skin guy, down in the dermis on the right
    sm = "happy"
    if t > M1["start"] + 1.0: sm = "worried"
    if st - 0.2 < t < sq + 1.0: sm = "panic"
    elif t >= sq + 1.0: sm = "happy"
    look = (-0.8, -0.6) if t < st else (-1, -0.2)
    skin_char(c, 810, 1240, 0.5, t, sm, look, arms="up" if sm == "panic" else "idle", goose=g, shiver=1 if M1["start"] + 1 < t < sq else 0)
    # Flurry the snowflake drifts down and lands on the skin
    if t < land:
        p = ease(min(1, t / land)); fx = lerp(300, LAND[0], p) + 60 * math.sin(t * 2.2) * (1 - p); fy = lerp(-120, LAND[1], p)
        flake_char(c, fx, fy, 0.42, t, "happy", look=(0.3, 1), rot=0.4 * math.sin(t * 1.5))
    else:
        hp = min(1, (t - land) / 0.4)
        fm = "happy"
        if M2["start"] < t < F3["start"]: fm = "shock"
        bounce = abs(math.sin(t * 9)) * 22 * (1 if F2["start"] - 0.1 < t < F2["start"] + F2["dur"] else 0)
        jump = 70 * pulse(t, sq, 0.15, 0.45)
        bob = 4 * math.sin(t * 3) + bounce + jump
        flake_char(c, LAND[0], surf_y(LAND[0], g) - 95 - bob, 0.42, t, fm,
                   look=(-0.6, -0.8) if t > sq else (0.6, 0.6), rot=0.08 * math.sin(t * 2), squash=0.4 * math.sin(hp * math.pi) * (1 - hp))
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 560 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "COLD AIR", 540, 290, 44, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "SKIN", 540, 290, 48, bg=(255, 225, 77))
        elif t < st: R.label(im, "TINY HAIR MUSCLES", 540, 290, 44, bg=(255, 225, 77))
        elif t < sq: R.label(im, "NERVE SIGNAL", 540, 290, 44, bg=(255, 225, 77))
        else: R.label(im, "GOOSEBUMPS!", 540, 290, 52, bg=(231, 76, 60), fg=(255, 255, 255))
        if 0.02 < jolt: hic_text(im, 300, 520, int(110 * back(min(1, jolt * 1.5))), min(1, jolt * 2), "SQUEEZE!", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: the person gets goosebumps ----------------
def note(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 22, 16); fill_stroke(c, "#6C5CE7", 5)
    c.move_to(20, 0); c.line_to(20, -80); c.curve_to(40, -70, 50, -55, 45, -35); stroke(c, 7)
    c.restore()

def sc_person(c, t, ops, st, en):
    M3, F4 = LN["M3"], LN["F4"]
    u = (t - st) / (en - st)
    zf = ease((t - F4["start"]) / 0.8)
    c.save(); c.translate(W / 2, H * 0.42); z = 1.0 + 0.06 * ease(u) + 0.12 * zf; c.scale(z, z); c.translate(-W / 2 + 60 * zf, -H * 0.42 - 120 * zf)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#A8D8F5")[:3]); g.add_color_stop_rgb(1, *hexc("#E3F3FF")[:3]); c.set_source(g); c.paint()
    c.rectangle(-100, 1380, W + 200, 700); c.set_source_rgba(*hexc("#FFFFFF")); c.fill(); c.move_to(-100, 1380); c.line_to(W + 100, 1380); stroke(c, 6)
    for k in range(40):
        sx_ = (k * 131 + 30 * math.sin(t + k)) % W; sy_ = (k * 89 + t * (90 + k % 4 * 25)) % 1400
        ellipse(c, sx_, sy_, 6 + k % 3 * 3, 6 + k % 3 * 3); c.set_source_rgba(1, 1, 1, 0.9); c.fill_preserve(); stroke(c, 1.5, (0.6, 0.75, 0.9))
    gb = ease((t - st - 0.3) / 0.8)
    shv = 6 * math.sin(t * 50)
    c.save(); c.translate(shv, 0)
    for side in (-1, 1): limb(c, [(540 + side * 45, 1180), (540 + side * 48, 1300), (540 + side * 50, 1400)], 58, "#3D405B")
    shirt = "#2EC4B6"; sk = "#F5CBA7"
    arm_l = [(450, 900), (380, 1040), (440, 1140)]; arm_r = [(630, 900), (700, 1040), (640, 1140)]
    limb(c, arm_l, 44, sk, hand=True, hand_r=28, skin=sk)
    limb(c, arm_r, 44, sk, hand=True, hand_r=28, skin=sk)
    for arm in (arm_l, arm_r):  # goosebumps + upright hairs on the bare arms
        for k in range(9):
            uu = 0.15 + k * 0.085; ax, ay = bez([arm[0], arm[1], arm[1], arm[2]], uu)
            ox = ((k * 37) % 3 - 1) * 9
            r_ = 3 + 5 * gb
            ellipse(c, ax + ox, ay, r_, r_); c.set_source_rgba(*hexc("#E6A98A")); c.fill_preserve(); stroke(c, 2.5)
            c.move_to(ax + ox, ay - r_); c.line_to(ax + ox + 14 * (1 - gb), ay - r_ - 6 - 12 * gb); stroke(c, 3, (0.3, 0.18, 0.1))
    gloss(c, lambda cc: rrect(cc, 430, 860, 220, 340, 90), shirt, hl=False)
    for side in (-1, 1): ellipse(c, 540 + side * 92, 905, 42, 34); fill_stroke(c, shirt, 6)  # short sleeves
    hx, hy = 540, 690
    R.head(c, hx, hy, 0.95, t, "human", "worried" if t < F4["start"] else "shock", hair="#3B2416", skin=sk)
    c.restore()
    # inset: a furry cat fluffing up its fur
    t_f, t_m = wtime("M3", "fluff", 0.25), wtime("M3", "scary", 0.6)
    ia = ease((t - wtime("M3", "furry", 0.02) + 0.1) / 0.3) * (1 - ease((t - t_m) / 0.3))
    if ia > 0.02:
        puff = ease((t - t_f) / 0.6); ix, iy, ir = 860, 1040, 150 * back(min(1, ia * 1.2))
        ellipse(c, ix, iy, ir + 10, ir + 10); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ix, iy, ir, ir); c.clip(); c.set_source_rgba(*hexc("#FFE9B8")); c.paint()
        cs = ir / 150; cy_ = iy + 30 * cs; cr = (70 + 22 * puff) * cs
        for side in (-1, 1):
            c.move_to(ix + side * 30 * cs, cy_ - cr * 0.8); c.line_to(ix + side * 70 * cs, cy_ - cr * 1.35); c.line_to(ix + side * 75 * cs, cy_ - cr * 0.55); c.close_path(); fill_stroke(c, "#A0A4B8", 5)
        gloss(c, lambda cc: fluff(cc, ix, cy_, cr, t * (1 + 3 * puff), 16), "#B6BACB", lw=6, hl=False)
        hf_face(c, ix, cy_ - 5 * cs, 0.5 * cs, t, "none", "shock" if puff > 0.5 else "happy", (0, 0), seed=7)
        c.restore(); ellipse(c, ix, iy, ir, ir); stroke(c, 5)
    t_mu = wtime("M3", "music", 0.75)
    if t > t_mu - 0.1 and t < F4["start"]:
        for k in range(4):
            q = (t - t_mu + k * 0.3) % 1.4
            note(c, 760 + k * 60 + 30 * math.sin(q * 5), 900 - q * 220, 0.9)
    def labs(im):
        if ia > 0.3: R.label(im, "FUR FLUFFS UP = WARM", 540, 330, 46, bg=(255, 225, 77))
        elif t_m - 0.2 < t < F4["start"]: R.label(im, "CHILLS FROM FEELINGS", 540, 330, 44, bg=(255, 225, 77))
        else: R.label(im, "GOOSEBUMPS!", 540, 330, 56, bg=(231, 76, 60), fg=(255, 255, 255))
        if t < wtime("M3", "furry", 0.02) + 0.2 or t > F4["start"] + 0.4:
            hic_text(im, 270, 830, 90, 1, "BRRR!", (255, 255, 255))
    ops.append(labs)
    c.restore()
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7CC6F2")); c.paint()
        if who == "acid": flake_char(c, ax, 560 + rr * 0.15, rr / 230, t, "happy")
        else: skin_char(c, ax, 560 + rr * 0.35, rr / 270, t, "worried", goose=1)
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
    # a cosy scarf on the Skin guy
    skin_char(c, 370, 1240 - bob, 0.7, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True, goose=0)
    rrect(c, 370 - 150, 1240 - bob + 125, 300, 50, 25); fill_stroke(c, "#E74C3C", 6)
    rrect(c, 370 + 70, 1240 - bob + 150, 50, 120, 18); fill_stroke(c, "#E74C3C", 6)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    flake_char(c, 850, 1400 - hop, 0.62, t, "happy", look=(-1, -0.3), rot=0.1 * math.sin(t * 3))
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "wear", 0.1), wtime("M4", "keep", 0.4), wtime("M4", "relax", 0.65)]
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
    F2, M2, F5 = LN["F2"], LN["M2"], LN["F5"]
    land = land_t()
    add(ext("slide"), 0.1, land - 0.15, 0.3)                    # snowflake drifts down
    add(ext("hop"), land, 0.5, 0.45)                            # lands on the skin
    add(ext("hop"), F2["start"], min(0.6, F2["dur"]), 0.3)      # bounces on the skin
    add(ext("climb"), sig_t(), max(0.3, sq_t() - sig_t()), 0.3) # signal zips along the nerve
    add(ext("squeeze"), sq_t(), 0.7, 0.5)                       # muscles squeeze, hairs stand up
    add(ext("squeeze"), wtime("M3", "fluff", 0.25), 0.6, 0.35)  # cat fur fluffs up
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def thumbnail(out, text1, text2):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, TW, TH); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    g = cairo.RadialGradient(TW * 0.3, TH * 0.55, 40, TW * 0.3, TH * 0.55, 900)
    g.add_color_stop_rgb(0, *hexc("#7FD3FF")[:3]); g.add_color_stop_rgb(1, *hexc("#1B4F8A")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    for k in range(30):
        ellipse(c, (k * 211) % TW, (k * 137) % TH, 5 + k % 3 * 3, 5 + k % 3 * 3); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    t = 99.0
    skin_char(c, 300, 450, 0.8, t, "panic", look=(0.3, -0.3), arms="up", goose=1)
    flake_char(c, 590, 230, 0.5, t, "shock", look=(-1, 0.4), rot=0.3)
    for (x, y, r) in ((120, 110, 26), (700, 640, 20), (60, 640, 22)): sparkle(c, x, y, r)
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    hic_text(img, 150, 640, 60, 1, "BRRR!", (255, 255, 255))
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
