"""Organ Drama, self-drawn edition: 'Why do you get brain freeze?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "bf_build")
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
def brain_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", shake=0.0, alarm=0.0):
    c.save(); c.translate(x + shake * math.sin(t * 60) * 8, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "head": la, ra = (-150, -170), (150, -170)
    else: la, ra = (-300, 120 + sw), (300, 100 - sw)
    limb(c, [(-220, 90), (-270, 150), la], 22, "#F29BB2", hand=True, hand_r=22)
    limb(c, [(220, 90), (270, 150), ra], 22, "#F29BB2", hand=True, hand_r=22)
    for side in (-1, 1): limb(c, [(side * 70, 180), (side * 80, 240), (side * 75, 300)], 22, "#F29BB2")
    for side in (-1, 1): ellipse(c, side * 80, 305, 34, 16); fill_stroke(c, "#F29BB2", OWb)
    def body(cc):
        cc.move_to(-250, 70)
        for seg in [(-330, -60, -230, -240, -90, -225), (-30, -300, 170, -295, 240, -190), (350, -110, 330, 100, 230, 150), (120, 215, -130, 215, -250, 70)]:
            cc.curve_to(*seg)
        cc.close_path()
    if alarm > 0:
        ellipse(c, 0, -20, 320 + 30 * alarm, 270 + 30 * alarm); c.set_source_rgba(1, 0.25, 0.2, 0.35 * alarm); c.fill()
    gloss(c, body, "#F59AB0")
    c.set_source_rgba(*hexc("#D9728D")); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for seg in [(-200, -110, -150, -175, -90, -85, -30, -160), (40, -220, 95, -140, 150, -200, 200, -120), (130, 10, 175, -30, 220, 25, 260, -15), (-235, 0, -190, -50, -150, 10, -110, -20)]:
        c.move_to(seg[0], seg[1]); c.curve_to(*seg[2:]); c.stroke()
    c.move_to(0, -245); c.curve_to(-18, -170, 18, -120, 0, -70); c.stroke()
    c.restore()
    hf_face(c, x + shake * math.sin(t * 60) * 8, y + 20 * s, 1.05 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def scoop_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, frost=0.0):
    """Scoop: a vanilla-blue ice-cream girl with sprinkles and a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -250 + sw), (150, -250 - sw)
    else: la, ra = (-170, -90 + sw), (170, -100 - sw)
    limb(c, [(-95, -120), (-140, -120), la], 17, "#9ED6F5", hand=True, hand_r=18)
    limb(c, [(95, -120), (140, -120), ra], 17, "#9ED6F5", hand=True, hand_r=18)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 17, "#9ED6F5")
    def body(cc):
        cc.move_to(-110, -40)
        cc.curve_to(-140, -170, -60, -235, 0, -235); cc.curve_to(60, -235, 140, -170, 110, -40)
        for i, dx in enumerate((80, 45, 10, -25, -60, -95)):  # drippy bottom edge
            d = 30 if i % 2 == 0 else 8
            cc.curve_to(dx + 25, -40 + d, dx + 5, -40 + d, dx - 10, -40 + (d if i % 2 else 0))
        cc.close_path()
    gloss(c, body, "#BDEBFF")
    cols = ["#FF6FA5", "#FFD54A", "#7BD88F", "#A98BFF", "#FF9F45"]
    for k, (sx, sy, a) in enumerate([(-60, -170, 0.5), (40, -190, -0.6), (75, -120, 0.9), (-80, -100, -0.3), (10, -215, 0.2), (-20, -150, 1.2)]):
        c.save(); c.translate(sx, sy); c.rotate(a); rrect(c, -12, -4, 24, 8, 4); c.set_source_rgba(*hexc(cols[k % 5])); c.fill_preserve(); stroke(c, 2.5); c.restore()
    c.restore()
    # bow
    c.save(); c.translate(x + 50 * s, y - 215 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 120 * s * (1 - 0.2 * squash), 0.72 * s, t, "acid", mood, look, lashes=True, seed=1)
    if frost > 0:
        for k in range(5):
            a = t * 2 + k * 1.25; r = 170 * s
            sparkle(c, x + r * math.cos(a), y - 130 * s + r * 0.8 * math.sin(a), 14 * s * frost)

def sparkle(c, x, y, r):
    c.save(); c.translate(x, y)
    c.move_to(0, -r); c.curve_to(r * 0.15, -r * 0.15, r * 0.15, -r * 0.15, r, 0); c.curve_to(r * 0.15, r * 0.15, r * 0.15, r * 0.15, 0, r)
    c.curve_to(-r * 0.15, r * 0.15, -r * 0.15, r * 0.15, -r, 0); c.curve_to(-r * 0.15, -r * 0.15, -r * 0.15, -r * 0.15, 0, -r); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgba(0.45, 0.75, 1, 1); c.set_line_width(2.5); c.stroke(); c.restore()

# ---------------- scene 1: inside the head ----------------
PAL_Y = 930
def palate(cc):
    cc.move_to(60, PAL_Y - 40); cc.curve_to(350, PAL_Y - 90, 700, PAL_Y - 80, 1020, PAL_Y - 30)
    cc.line_to(1020, PAL_Y + 40); cc.curve_to(700, PAL_Y - 5, 350, PAL_Y - 10, 60, PAL_Y + 40); cc.close_path()
def tongue(cc):
    cc.move_to(-40, 1420); cc.curve_to(80, 1150, 650, 1120, 900, 1230); cc.curve_to(980, 1270, 990, 1330, 960, 1420); cc.close_path()

def vessel_pts():
    return [(250, PAL_Y - 40), (330, 820), (470, 760), (520, 700)]
def nerve_pts():
    return [(640, PAL_Y - 50), (700, 830), (650, 760), (600, 700)]

def sc_head(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    u = t / max(1, F3["start"] + F3["dur"])
    c.translate(W / 2, H * 0.5); z = 1.0 + 0.04 * u; c.scale(z, z); c.translate(-W / 2, -H * 0.5)
    tissue_bg(c, t)
    # skull + brain chamber
    c.save()
    c.move_to(-60, 760); c.curve_to(-40, 120, 1120, 120, 1140, 760); c.line_to(1140, 860); c.curve_to(700, 800, 380, 800, -60, 860); c.close_path()
    c.set_source_rgba(*hexc("#5C1A26")); c.fill()
    c.move_to(-60, 760); c.curve_to(-40, 120, 1120, 120, 1140, 760)
    for lw, col in ((64, "#000000"), (50, "#F3E3C3")):
        c.move_to(-60, 760); c.curve_to(-40, 120, 1120, 120, 1140, 760); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
    c.restore()
    # mouth cavity
    c.rectangle(0, PAL_Y, W, 600); c.set_source_rgba(*hexc("#4E1220")); c.fill()
    # vessel: squeeze then open wide
    sq = ease((t - M2["start"] - 0.3) / 1.6); op = ease((t - (M2["start"] + M2["dur"] * 0.55)) / 0.6)
    vw = 44 * (1 - 0.6 * sq) + 46 * op + (4 * math.sin(t * 9) if op > 0 else 0)
    vp = vessel_pts()
    for lw, col in ((vw + 2 * OWb, "#000000"), (vw, "#D63B3B"), (vw * 0.35, "#FF8A80")):
        c.move_to(*vp[0]); c.curve_to(*vp[1], *vp[2], *vp[3]); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    speed = 0.25 + 1.6 * op
    for k in range(6):
        p = (t * speed + k / 6) % 1; bx, by = bez(vp, p)
        ellipse(c, bx, by, vw * 0.28, vw * 0.2); c.set_source_rgba(*hexc("#8E1010", 0.8)); c.fill()
    # nerve with alarm zaps
    np_ = nerve_pts()
    for lw, col in ((18 + 2 * OWb * 0.7, "#000000"), (18, "#FFD84A")):
        c.move_to(*np_[0]); c.curve_to(*np_[1], *np_[2], *np_[3]); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
    zap = t > F3["start"]
    if zap:
        for k in range(3):
            p = (t * 1.6 + k / 3) % 1; zx, zy = bez(np_, p)
            sparkle(c, zx, zy, 22)
    # palate (roof of mouth) with frost
    gloss(c, palate, "#F28AA0", hl=False)
    for k in range(7):
        x0 = 140 + k * 120; c.move_to(x0, PAL_Y - 22); c.curve_to(x0 + 30, PAL_Y - 5, x0 + 60, PAL_Y - 5, x0 + 90, PAL_Y - 22)
        stroke(c, 4, (0.7, 0.3, 0.38))
    frost = ease((t - F1["start"] - F1["dur"] + 0.1) / 2.5)
    if frost > 0:
        cx = 520
        rad = 420 * frost
        c.save(); palate(c); c.clip()
        g = cairo.RadialGradient(cx, PAL_Y, 10, cx, PAL_Y, rad + 1)
        g.add_color_stop_rgba(0, 0.85, 0.95, 1, 0.9); g.add_color_stop_rgba(1, 0.85, 0.95, 1, 0)
        c.set_source(g); c.paint(); c.restore()
        for k in range(8):
            a = k * 0.8; sparkle(c, cx + rad * 0.8 * math.cos(a) * (0.5 + 0.5 * math.sin(k)), PAL_Y - 30 + 25 * math.sin(a * 2), 12 * frost)
    # teeth on the right
    # front of the mouth: gums, teeth and lips on the right
    gloss(c, lambda cc: rrect(cc, 850, PAL_Y - 10, 260, 60, 30), "#F07C95", hl=False)
    gloss(c, lambda cc: rrect(cc, 850, 1190, 260, 70, 30), "#F07C95", hl=False)
    for j in range(3):
        tx = 870 + j * 62
        rrect(c, tx, PAL_Y + 30, 54, 62, 16); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 6)
        rrect(c, tx, 1140, 54, 60, 16); c.set_source_rgb(1, 1, 1); c.fill_preserve(); stroke(c, 6)
    gloss(c, lambda cc: (cc.move_to(1060, PAL_Y - 60), cc.curve_to(1140, PAL_Y - 40, 1150, PAL_Y + 60, 1100, PAL_Y + 110), cc.line_to(1100, PAL_Y - 60), cc.close_path()), "#E4606F", hl=False)
    gloss(c, lambda cc: (cc.move_to(1100, 1110), cc.curve_to(1150, 1170, 1140, 1260, 1060, 1290), cc.line_to(1100, 1290), cc.close_path()), "#E4606F", hl=False)
    gloss(c, tongue, "#E86A86", hl_pos=(0.55, 0.25))
    c.move_to(150, 1300); c.curve_to(350, 1230, 550, 1220, 760, 1260); stroke(c, 5, (0.62, 0.2, 0.3))
    # brain
    bm = "happy"
    if t > M1["start"]: bm = "worried"
    if t > F3["start"]: bm = "panic"
    brain_char(c, 540, 500, 0.95, t, bm, look=(0, 1) if t > M1["start"] else (0.5, 0.5), alarm=(0.5 + 0.5 * math.sin(t * 12)) if zap else 0, shake=1.0 if zap else 0)
    # Scoop slides in along the tongue, hops up to the roof, sticks there
    hop_t = F1["start"] + F1["dur"] - 0.15
    if t < hop_t:
        p = ease((t - 0.0) / (hop_t - 0.0))
        sx, sy = lerp(1180, 560, p), lerp(1200, 1185, p) - 10 * abs(math.sin(t * 9))
        scoop_char(c, sx, sy, 0.85, t, "happy", look=(-1, 0), arms="up")
    else:
        hp = ease((t - hop_t) / 0.35)
        sy = lerp(1185, PAL_Y + 40 + 230 * 0.85, hp)
        sm = "happy" if t < M1["start"] + 1.5 else "sass"
        if t > F3["start"]: sm = "shock"
        scoop_char(c, 540, sy + 3 * math.sin(t * 3), 0.85, t, sm, look=(0.6, -0.4) if t > M2["start"] else (0, 0),
                   arms="up" if t > F3["start"] else "idle", squash=0.25 * math.sin(min(1, (t - hop_t) / 0.4) * math.pi), frost=frost)
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(104 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 250 + k * 118
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < F1["start"] + F1["dur"] + 1.2: R.label(im, "INSIDE YOUR HEAD", 540, 300, 40, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "ROOF OF YOUR MOUTH", 540, 300, 40, bg=(255, 225, 77))
        elif t < F3["start"]: R.label(im, "TINY BLOOD VESSELS", 540, 300, 40, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "PAIN NERVE", 540, 300, 40, bg=(255, 216, 74))
    ops.append(labs)

# ---------------- scene 2: the person ----------------
def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFE7A8")[:3]); g.add_color_stop_rgb(1, *hexc("#FFD27A")[:3]); c.set_source(g); c.paint()
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#7FC8A9")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    sun = 200; ellipse(c, 880, 330, 90, 90); c.set_source_rgba(*hexc("#FFF4C9")); c.fill_preserve(); stroke(c, 6)
    # person
    shirt = "#5B8DEF"
    for side in (-1, 1): limb(c, [(540 + side * 45, 1180), (540 + side * 48, 1300), (540 + side * 50, 1400)], 58, "#3D405B")
    gloss(c, lambda cc: rrect(cc, 430, 860, 220, 340, 90), shirt, hl=False)
    shake = 4 * math.sin(t * 40)
    limb(c, [(450, 900), (330, 820), (470 + shake, 640)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")  # hand on forehead
    limb(c, [(630, 900), (720, 1000), (770, 930)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    # ice cream cone in hand
    c.move_to(745, 930); c.line_to(800, 930); c.line_to(772, 1040); c.close_path(); fill_stroke(c, "#E3A857", OWb)
    for k in range(3): c.move_to(752 + k * 14, 935); c.line_to(770 + k * 6, 1000); stroke(c, 2.5, (0.6, 0.4, 0.2))
    gloss(c, lambda cc: ellipse(cc, 772, 905, 42, 36), "#BDEBFF", hl=False)
    R.head(c, 540 + shake, 690, 0.95, t, "human", "panic", hair="#6B4226", skin="#F5CBA7", sweat=True)
    pul = 0.5 + 0.5 * math.sin(t * 9)
    for k in range(6):
        a = -math.pi * 0.9 + k * 0.36; sparkle(c, 540 + 175 * math.cos(a), 600 + 110 * math.sin(a), 16 + 8 * pul)
    def labs(im):
        R.label(im, "BRAIN FREEZE!", 540, 330, 56, bg=(120, 200, 255), fg=(255, 255, 255))
    ops.append(labs)
    # talking avatars
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#7A2833")); c.paint()
        if who == "acid": scoop_char(c, ax, 560 + rr * 0.95, rr / 170, t, "shock")
        else: brain_char(c, ax, 560 + rr * 0.15, rr / 300, t, "panic")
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
    for (sx, sw_) in ((380, 230), (850, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    brain_char(c, 380, 1170 - bob, 0.72, t, "happy", look=(0.6, 0.2))
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    scoop_char(c, 850, 1515 - hop, 0.82, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            for k, it in enumerate(TL["fix"]):
                st_k = M4["start"] + [0.0, 0.42, 0.68][k] * M4["dur"]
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
        if t < M4["start"]: R.label(im, "HOW DO WE STOP IT?", 540, 420, 48, bg=(255, 225, 77))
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
    if sc["name"] == "head": sc_head(c, t, ops)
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
    F1, M2, F5 = LN["F1"], LN["M2"], LN["F5"]
    hop_t = F1["start"] + F1["dur"] - 0.15
    add(ext("slide"), 0.05, hop_t - 0.05, 0.4)                                  # Scoop slides in on the tongue
    add(ext("hop"), hop_t, 0.6, 0.5)                                              # hops up to the roof of the mouth
    add(ext("squeeze"), M2["start"] + M2["dur"] * 0.55, 1.0, 0.5)                 # vessel snaps wide open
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
    brain_char(c, 360, 380, 0.95, t, "panic", look=(0.3, -0.2), alarm=0.8)
    scoop_char(c, 640, 700, 0.95, t, "shock", look=(-1, -0.4), arms="up", frost=1.0)
    for (x, y, r) in ((120, 120, 26), (600, 110, 20), (80, 520, 22), (560, 300, 16)): sparkle(c, x, y, r)
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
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
