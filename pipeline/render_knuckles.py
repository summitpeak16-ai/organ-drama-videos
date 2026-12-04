"""Organ Drama, self-drawn edition: 'Why do your knuckles crack?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "kn_build")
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


# ---------------- characters ----------------
KN = "#F59A8E"        # joint capsule (knuckle guy) warm coral
KN_LINE = "#D06C62"
BONE = "#F7ECCF"
CART = "#BFE6F7"      # cartilage caps
FLUID = (1.0, 0.92, 0.55)
BUB = "#D4C6FF"       # gas-bubble girl
BUB_LIMB = "#A58FEF"

def bone_end(c, x, y, s, up, length=420):
    """Finger bone ending in a rounded knob at (x, y); up=+1 means the shaft goes upward."""
    c.save(); c.translate(x, y); c.scale(s, s)
    def shaft(cc):
        cc.move_to(-95, 0); cc.line_to(-85, -up * length); cc.line_to(85, -up * length); cc.line_to(95, 0); cc.close_path()
    gloss(c, shaft, BONE, hl=False)
    def knob(cc):
        cc.move_to(-165, -up * 40); cc.curve_to(-180, up * 70, 180, up * 70, 165, -up * 40)
        cc.curve_to(120, -up * 110, -120, -up * 110, -165, -up * 40); cc.close_path()
    gloss(c, knob, BONE, hl_pos=(0.25, 0.3))
    # cartilage cap on the joint surface
    c.move_to(-150, up * 10); c.curve_to(-120, up * 62, 120, up * 62, 150, up * 10)
    c.set_source_rgba(*hexc(CART)); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(-160, up * 0); c.curve_to(-125, up * 75, 125, up * 75, 160, up * 0); stroke(c, 5)
    c.restore()

def knuckle_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle"):
    """Knuckle: a coral joint-capsule guy with a bone sticking out top and bottom. Origin at capsule centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-330, -60 + sw), (330, -170 - abs(sw))
    else: la, ra = (-340, 90 + sw), (340, 70 - sw)
    limb(c, [(-210, 10), (-280, 40), la], 22, KN, hand=True, hand_r=22)
    limb(c, [(210, 10), (280, 40), ra], 22, KN, hand=True, hand_r=22)
    for side in (-1, 1): limb(c, [(side * 90, 150), (side * 100, 210), (side * 95, 260)], 22, KN)
    for side in (-1, 1): ellipse(c, side * 100, 265, 34, 16); fill_stroke(c, KN, OWb)
    c.restore()
    bone_end(c, x, y - 120 * s, 0.75 * s, 1, length=330)
    c.save(); c.translate(x, y); c.scale(s, s)
    gloss(c, lambda cc: ellipse(cc, 0, 20, 235, 165), KN, hl_pos=(0.25, 0.15))
    c.restore()
    hf_face(c, x, y + 30 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def bub_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0):
    """Pop: a shimmery gas-bubble girl with a pink bow. Origin at her bottom centre."""
    if s <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -260 + sw), (150, -260 - sw)
    else: la, ra = (-180, -90 + sw), (180, -100 - sw)
    limb(c, [(-110, -140), (-150, -130), la], 16, BUB_LIMB, hand=True, hand_r=17)
    limb(c, [(110, -140), (150, -130), ra], 16, BUB_LIMB, hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, BUB_LIMB)
    gloss(c, lambda cc: ellipse(cc, 0, -140, 128, 124), BUB, hl_pos=(0.3, 0.2))
    # rainbow soap-film shimmer
    for k, col in enumerate(((1, 0.6, 0.8, 0.55), (0.6, 0.9, 1, 0.55), (1, 0.95, 0.6, 0.5))):
        a0 = 0.15 + 0.35 * k + 0.4 * math.sin(t * 1.5 + k)
        c.arc(0, -140, 112 - k * 6, a0, a0 + 0.9); c.set_source_rgba(*col); c.set_line_width(9); c.stroke()
    c.arc(0, -140, 100, math.pi * 1.05, math.pi * 1.45); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    c.save(); c.translate(x + 55 * s, y - 255 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 140 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)

def big_text(img, txt, x, y, sz, col=(255, 225, 77), a=1.0):
    if a <= 0.02 or sz < 8: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("bt", sz), ImageFont.truetype(ANT, sz)); tw = d.textlength(txt, font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), txt, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), txt, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))

def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))

# ---------------- scene 1: inside the knuckle ----------------
POP_T = 0.35
JY = 960   # joint centre

def stretch_t():
    M2 = LN["M2"]; return M2["start"] + M2["dur"] * 0.55

def sep_at(t):
    s = 110 * ease((t - 0.05) / 0.25) * (1 - 0.35 * ease((t - 1.2) / 0.8))   # pulled apart at the start
    st = stretch_t(); s += 120 * ease((t - st) / 0.5) * (1 - ease((t - st - 2.6) / 0.7))  # stretch on 'stretch me'
    return s

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    sep = sep_at(t)
    u = t / max(1, F3["start"] + F3["dur"]); z = 1.0 + 0.05 * u
    fz = ease((t - F3["start"]) / 0.8); z += 0.14 * fz
    px, py = 540, lerp(960, JY + 10, fz)
    pop = pulse(t, POP_T, 0.08, 0.6)
    shx = 8 * pop * math.sin(t * 70)
    c.translate(W / 2 + shx, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#6A2030", bot="#A8465A")
    # skin/finger outline around everything
    for lw, col in ((560, "#000000"), (545, "#E9A88F")):
        c.move_to(540, -100); c.line_to(540, 2100); c.set_source_rgba(*hexc(col)); c.set_line_width(lw + 140); c.stroke()
    c.move_to(540, -100); c.line_to(540, 2100); c.set_source_rgba(*hexc("#C9786B")); c.set_line_width(640); c.stroke()
    # joint capsule (the knuckle guy) with fluid inside
    cry = 250 + sep / 2
    def caps(cc): ellipse(cc, 540, JY, 390, cry)
    gloss(c, caps, KN, hl_pos=(0.2, 0.12))
    ellipse(c, 540, JY, 330, cry - 50); c.set_source_rgba(*FLUID, 0.92); c.fill_preserve(); stroke(c, 5, (0.75, 0.45, 0.3))
    # dissolved gas specks in the fluid: drift, then rush to the centre when the pressure drops
    gather = max(ease((t - stretch_t()) / 1.2), 1 - ease((t - POP_T) / 0.6))
    for k in range(16):
        a = k * 2.4 + t * 0.6; r0 = 120 + (k * 53) % 170
        rx, ry = 540 + r0 * math.cos(a) * 1.3, JY + r0 * math.sin(a) * (cry - 60) / 300
        r = lerp(1, 0.15, gather * (0.6 + 0.4 * ((k % 3) / 2)))
        bx, by = lerp(540, rx, r), lerp(JY, ry, r)
        ellipse(c, bx, by, 9, 9); c.set_source_rgba(1, 1, 1, 0.85); c.fill_preserve(); stroke(c, 2.5, (0.6, 0.45, 0.2))
    # bones pulled apart
    stp = ease((t - stretch_t()) / 0.5) * (1 - ease((t - stretch_t() - 2.6) / 0.7))
    bone_end(c, 540, JY - 115 - sep / 2, 1.0, 1, length=900)
    bone_end(c, 540, JY + 115 + sep / 2, 1.0, -1, length=900)
    if stp > 0.05:
        a_ = stp
        arrow(c, 540, JY - 330 - sep / 2, 540, JY - 330 - sep / 2 - 170 * a_)
        arrow(c, 540, JY + 330 + sep / 2, 540, JY + 330 + sep / 2 + 170 * a_)
    # knuckle guy's arms + face on the capsule (left lobe)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    limb(c, [(160, JY + 40), (90, JY - 40), (130, JY - 140 + sw)], 20, KN, hand=True, hand_r=22)
    limb(c, [(920, JY + 40), (990, JY - 40), (950, JY - 140 - sw)], 20, KN, hand=True, hand_r=22)
    km = "happy"
    if t > M1["start"] + M1["dur"] * 0.6: km = "worried"
    if t > M2["start"]: km = "happy"
    look = (0.9, 0) if t < M2["start"] else (0.8, -0.5)
    c.save(); ellipse(c, 270, JY + 10, 125, 120); c.set_source_rgba(*hexc(KN)); c.fill(); c.restore()
    hf_face(c, 262, JY + 5, 0.62, t, "stomach", km, look, seed=3, sweat=km == "worried")
    # Pop the bubble girl forms in the gap
    grow = back(min(1, max(0, (t - POP_T) / 0.35)))
    bs = 0.52 * grow * (1 + 0.12 * ease((t - F3["start"]) / 0.6))
    fm = "shock" if t < F1["start"] + F1["dur"] else "happy"
    if F2["start"] <= t < F2["start"] + F2["dur"]: fm = "sass"
    bob = 6 * math.sin(t * 3)
    bub_char(c, 540, JY + 80 - bob, bs, t, fm, look=(-0.9, 0) if t > M1["start"] else (0, -0.5),
             arms="up" if t > F3["start"] + F3["dur"] * 0.6 or t < 1.0 else "idle")
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(110 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 250 + k * 124
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < F2["start"]: R.label(im, "KNUCKLE JOINT", 540, 290, 44, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "GAS BUBBLE", 540, 290, 44, bg=(255, 225, 77))
        elif t < stretch_t(): R.label(im, "JOINT FLUID", 540, 290, 44, bg=(255, 225, 77))
        elif t < F3["start"]: R.label(im, "STRETCH = PRESSURE DROPS", 540, 290, 38, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "GAS BUBBLE FORMS", 540, 260, 44, bg=(255, 216, 74))
        if pop > 0.02:
            big_text(im, "POP!", 800, 640, int(120 * back(min(1, pop * 1.5))), a=pop)
    ops.append(labs)

# ---------------- scene 2: the person ----------------
def crack_times(st, en):
    out = []
    for cs, ce, g in R.CHUNKS:
        if st <= cs < en:
            for k, w in enumerate(g):
                if w.upper().strip(",.!?\"").startswith("CRACK"):
                    out.append(cs + (ce - cs) * k / len(g)); break
    return out[:1] or [st + 0.6]

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#D9F0FF")[:3]); g.add_color_stop_rgb(1, *hexc("#A9D8F5")[:3]); c.set_source(g); c.paint()
    # desk with laptop
    c.rectangle(0, 1250, W, 700); c.set_source_rgba(*hexc("#C98B5A")); c.fill(); c.move_to(0, 1250); c.line_to(W, 1250); stroke(c, 6)
    CT = crack_times(st, en); j = sum(pulse(t, h, 0.1, 0.5) for h in CT)
    push = ease((t - CT[0] + 0.5) / 0.4) if CT else 0
    shirt = "#3FA7D6"
    gloss(c, lambda cc: rrect(cc, 400, 870, 280, 400, 100), shirt, hl=False)
    R.head(c, 540, 690, 0.95, t, "human", "happy" if t > CT[0] + 0.3 else "worried", hair="#5A3A22", skin="#F5CBA7", sweat=False)
    # interlocked hands pushed forward to crack the knuckles
    hy = 1080 - 30 * push; spread = 80 - 20 * push
    limb(c, [(420, 930), (380, 1060), (540 - spread, hy)], 46, shirt, hand=False)
    limb(c, [(660, 930), (700, 1060), (540 + spread, hy)], 46, shirt, hand=False)
    c.save(); c.translate(540, hy)
    for k in range(4):
        ellipse(c, -60 + k * 40, -6 + 4 * (k % 2), 30, 40); fill_stroke(c, "#F5CBA7", 6)
    c.restore()
    cr = max([pulse(t, h, 0.06, 0.7) for h in CT] + [0])
    if cr > 0.05:
        for k in range(8):
            a = k * math.pi / 4; r1, r2 = 120, 120 + 80 * cr
            c.move_to(540 + r1 * math.cos(a), hy + r1 * math.sin(a)); c.line_to(540 + r2 * math.cos(a), hy + r2 * math.sin(a))
            c.set_source_rgba(1, 0.85, 0.2, cr); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    M3 = LN["M3"]; clock_t = M3["start"] + M3["dur"] * 0.55
    def labs(im):
        R.label(im, "KNUCKLE CRACKING", 540, 330, 52, bg=(255, 225, 77))
        big_text(im, "CRACK!", 820, 1000, int(120 * back(min(1, cr * 1.5))), col=(255, 255, 255), a=cr)
        if t > clock_t:
            sc_ = back(min(1, (t - clock_t) / 0.3)); R.label(im, "~20 MIN TO RESET", 540, 1150, max(10, int(50 * sc_)), bg=(231, 76, 60), fg=(255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#6A2030")); c.paint()
        if who == "acid": bub_char(c, ax, 560 + rr * 1.2, rr / 150, t, "happy")
        else: knuckle_char(c, ax, 560 + rr * 0.15, rr / 300, t, "happy")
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
    for (sx, sw_) in ((370, 240), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    knuckle_char(c, 370, 1240 - bob, 0.72, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle")
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    bub_char(c, 850, 1515 - hop, 0.82, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            for k, it in enumerate(TL["fix"]):
                st_k = M4["start"] + [0.0, 0.28, 0.58][k] * M4["dur"]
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
        if t < M4["start"]: R.label(im, "DOES IT CAUSE ARTHRITIS?", 540, 420, 44, bg=(255, 225, 77))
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
        a, _ = sf.read(f"hf/sfx_{name}.wav", dtype="float32"); return a / (np.max(np.abs(a)) + 1e-6)
    def add(a, at, dur, g):
        a = a[: int(dur * SR)].copy(); k = min(len(a), int(0.15 * SR)); a[-k:] *= np.linspace(1, 0, k)
        s = int(at * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F5, F3 = LN["F5"], LN["F3"]
    add(ext("squeeze"), 0.05, 0.3, 0.45)                                          # bones pulled apart
    add(ext("hop"), POP_T, 0.45, 0.6)                                             # bubble pops into existence
    add(ext("squeeze"), stretch_t(), 0.6, 0.5)                                    # stretch: bones pulled again
    add(ext("slosh"), stretch_t() + 0.3, 1.0, 0.3)                                # gas specks rush through the fluid
    sc_p = next(s for s in TL["scenes"] if s["name"] == "person")
    for h in crack_times(sc_p["start"], sc_p["end"]): add(ext("hop"), h, 0.4, 0.55)  # knuckles crack as hands push
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                                  # follow hop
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
    g.add_color_stop_rgb(0, *hexc("#FF6B6B")[:3]); g.add_color_stop_rgb(1, *hexc("#7A1F2B")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.0
    knuckle_char(c, 270, 430, 0.68, t, "panic", look=(0.3, -0.3), arms="wave")
    bub_char(c, 545, 715, 0.72, t, "shock", look=(-1, -0.4), arms="up")
    for (x, y, r) in ((120, 120, 26), (600, 110, 20), (80, 600, 22), (560, 300, 16)): sparkle(c, x, y, r)
    burst(c, 150, 200, 95, "#FFE14D")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    big_text(img, "POP!", 150, 205, 70)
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
