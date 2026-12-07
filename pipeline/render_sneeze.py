"""Organ Drama, self-drawn edition: 'Why do we sneeze?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "sn_build")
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
NOSE = "#F59A86"      # warm salmon nose
NOSE_D = "#C8604E"
DUST = "#BDB6DE"      # lavender dust-bunny girl
DUST_L = "#8E86BC"

def nose_body(cc):
    cc.move_to(-70, -250); cc.curve_to(-60, -300, 60, -300, 70, -250)
    cc.curve_to(110, -120, 235, -20, 235, 110); cc.curve_to(235, 235, 120, 262, 0, 242)
    cc.curve_to(-120, 262, -235, 235, -235, 110); cc.curve_to(-235, -20, -110, -120, -70, -250); cc.close_path()

def nose_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", legs=False, sniff=0.0, puff=0.0):
    """Nose: a big friendly salmon nose guy. Origin at the centre of the bulb."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.06 * puff), s * (1 + 0.06 * puff))
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-330, -40 + sw), (330, -170 - abs(sw))
    elif arms == "up": la, ra = (-300, -200 + sw), (300, -200 - sw)
    else: la, ra = (-340, 170 + sw), (340, 150 - sw)
    limb(c, [(-215, 100), (-290, 120), la], 24, NOSE, hand=True, hand_r=24)
    limb(c, [(215, 100), (290, 120), ra], 24, NOSE, hand=True, hand_r=24)
    if legs:
        for side in (-1, 1): limb(c, [(side * 90, 230), (side * 100, 290), (side * 95, 340)], 24, NOSE)
        for side in (-1, 1): ellipse(c, side * 100, 345, 36, 17); fill_stroke(c, NOSE, OWb)
    gloss(c, nose_body, NOSE, hl_pos=(0.32, 0.16))
    # nostrils (flare when sniffing)
    for side in (-1, 1):
        ellipse(c, side * 88, 198, 46 + 10 * sniff, 24 + 8 * sniff); c.set_source_rgba(*hexc("#5E1622")); c.fill_preserve(); stroke(c, 6)
    c.move_to(-60, -200); c.curve_to(-40, -150, -40, -110, -60, -70); c.set_source_rgba(*hexc(NOSE_D)); c.set_line_width(7); c.stroke()
    c.restore()
    hf_face(c, x, y + 10 * s, 0.9 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def fluff(cc, cx, cy, r, t=0.0, n=14):
    for k in range(n + 1):
        a0 = k * 2 * math.pi / n
        x, y = cx + r * math.cos(a0), cy + r * math.sin(a0)
        if k == 0: cc.move_to(x, y)
        else:
            am = a0 - math.pi / n; rr = r * (1.16 + 0.03 * math.sin(t * 6 + k))
            cc.curve_to(cx + rr * math.cos(am - 0.12), cy + rr * math.sin(am - 0.12), cx + rr * math.cos(am + 0.12), cy + rr * math.sin(am + 0.12), x, y)
    cc.close_path()

def dust_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, rot=0.0):
    """Dusty: a fluffy lavender dust-speck girl with a pink bow. Origin at her bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-150, -270 + sw), (150, -270 - sw)
    elif arms == "fly": la, ra = (-200, -200 + sw * 0.4), (200, -210 - sw * 0.4)
    else: la, ra = (-180, -90 + sw), (180, -100 - sw)
    limb(c, [(-110, -140), (-150, -130), la], 16, DUST_L, hand=True, hand_r=17)
    limb(c, [(110, -140), (150, -130), ra], 16, DUST_L, hand=True, hand_r=17)
    for side in (-1, 1): limb(c, [(side * 40, -30), (side * 44, 0), (side * 46, 22)], 16, DUST_L)
    gloss(c, lambda cc: fluff(cc, 0, -140, 118, t), DUST, hl_pos=(0.3, 0.2))
    for k, (bx, by, br) in enumerate([(75, -70, 7), (-85, -80, 6), (95, -165, 5), (-60, -230, 5), (20, -40, 4)]):
        ellipse(c, bx, by, br, br); c.set_source_rgba(*hexc("#6F6799")); c.fill()
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot); c.translate(55 * s, -255 * s); c.rotate(0.3); c.scale(0.55 * s, 0.55 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    c.save(); c.translate(x, y); c.rotate(rot)
    hf_face(c, 0, -140 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.restore()

def wtime(lid, word, frac=0.4):
    ln = LN[lid]
    for w in ln.get("words", []):
        if w[0].lower().strip(",.!?").startswith(word): return w[1]
    return ln["start"] + ln["dur"] * frac

# ---------------- scene 1: inside the nose ----------------
PASS = [(150, 1800), (160, 1250), (270, 800), (640, 430)]

def land_t(): return LN["F1"]["start"] + LN["F1"]["dur"] - 0.2
DUST_U = 0.3

def sig_t(): return LN["M2"]["start"] + 0.4

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    land = land_t(); st = sig_t()
    tickle = min(1, max(0, (t - F2["start"] + 0.2) / 0.3)) * (1 if t < M2["start"] + 0.5 else max(0.35, 1 - (t - M2["start"] - 0.5)))
    tickle = max(tickle, 0.25 * pulse(t, land, 0.1, 0.6))
    dx, dy = bez(PASS, DUST_U)
    # camera: slow push, then push in on the dust speck for F3
    u = t / max(1, F3["start"] + F3["dur"]); z = 1.0 + 0.05 * u
    fz = ease((t - F3["start"]) / 0.8); z += 0.14 * fz
    px, py = lerp(540, 560, fz), lerp(960, 1060, fz)
    alarm = pulse(t, st + 1.1, 0.12, 0.8) + pulse(t, st + 1.9, 0.12, 0.8)
    shx = 6 * min(1, alarm) * math.sin(t * 60)
    c.translate(W / 2 + shx, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#5A1A28", bot="#9C3A4C")
    # nasal passage: from the nostril (bottom-left) up towards the brain
    def passage(cc): cc.move_to(*PASS[0]); cc.curve_to(*PASS[1], *PASS[2], *PASS[3])
    for lw, col in ((330, "#000000"), (312, "#E87A92"), (250, "#F7A9B8")):
        passage(c); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    passage(c); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(60); c.stroke()
    # daylight through the nostril
    ellipse(c, 150, 1790, 150, 90); c.set_source_rgba(*hexc("#CFEFFF")); c.fill_preserve(); stroke(c, 8)
    # nose hairs along both walls, wiggling harder while tickled
    for k in range(16):
        uu = 0.1 + k * 0.028
        x0, y0 = bez(PASS, uu); x1_, y1_ = bez(PASS, uu + 0.01)
        tx, ty = x1_ - x0, y1_ - y0; ln_ = math.hypot(tx, ty) or 1; nx, ny = -ty / ln_, tx / ln_
        for side in (-1, 1):
            bx, by = x0 + side * nx * 140, y0 + side * ny * 140
            wig = math.sin(t * (14 if tickle > 0.3 else 3) + k * 1.3 + side) * (10 + 40 * tickle)
            ex, ey = bx - side * nx * 95 + tx / ln_ * wig, by - side * ny * 95 + ty / ln_ * wig
            c.move_to(bx, by); c.curve_to(bx - side * nx * 50, by - side * ny * 50, ex - tx / ln_ * wig * 0.5, ey - ty / ln_ * wig * 0.5, ex, ey)
            c.set_source_rgba(*hexc("#4A2C22")); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # brain at the top right + the nerve running up to it
    bx, by = 830, 380
    bcol = "#F4B6C8" if alarm < 0.1 else "#FF6B6B"
    gloss(c, lambda cc: fluff(cc, bx, by, 120, 0, 9), bcol, hl=False)
    c.set_source_rgba(*hexc("#C9708A")); c.set_line_width(6)
    for k in range(4):
        c.move_to(bx - 90 + k * 50, by - 70); c.curve_to(bx - 60 + k * 50, by - 20, bx - 110 + k * 50, by + 20, bx - 70 + k * 50, by + 70); c.stroke()
    NERVE = [(330, 1230), (520, 1000), (520, 650), (760, 470)]
    def nerve(cc): cc.move_to(*NERVE[0]); cc.curve_to(*NERVE[1], *NERVE[2], *NERVE[3])
    for lw, col in ((22, "#000000"), (12, "#FFD54A")):
        nerve(c); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
    if st <= t < st + 1.1:  # signal zips up the nerve
        p = ease((t - st) / 1.1)
        for k in range(3):
            sx_, sy_ = bez(NERVE, max(0, p - k * 0.05))
            ellipse(c, sx_, sy_, 26 - k * 6, 26 - k * 6); c.set_source_rgba(1, 1, 0.6, 1 - k * 0.3); c.fill_preserve(); stroke(c, 4)
    if alarm > 0.05: burst(c, bx + 60, by - 110, 70 * back(min(1, alarm * 1.4)), "#FFE14D")
    # the Nose himself, on the right wall
    nm = "happy"
    if t > M1["start"] + 0.9: nm = "worried"
    if t > st + 1.0: nm = "panic"
    look = (-0.9, 0.5) if t < M2["start"] else (0.4, -1) if t < F3["start"] else (-0.9, 0.5)
    sniff = max(0, min(1, (t - F3["start"]) / 1.5)) if t > F3["start"] else 0
    nose_char(c, 800, 1130, 0.6, t, nm, look, arms="up" if nm == "panic" else "idle", sniff=sniff, puff=sniff)
    # Dusty flies in through the nostril and lands on the hairs
    if t < land:
        p = ease(min(1, t / land)) * DUST_U; fx, fy = bez(PASS, p)
        if t < 0.5: fx, fy = lerp(-120, fx, t / 0.5), lerp(1980, fy, t / 0.5)
        dust_char(c, fx, fy + 50, 0.62, t, "happy", look=(0, -1), arms="up", rot=0.25 * math.sin(t * 5))
    else:
        hp = min(1, (t - land) / 0.45)
        fm = "happy" if t < M2["start"] else "shock"
        if F2["start"] <= t < F2["start"] + F2["dur"]: fm = "happy"
        bounce = abs(math.sin(t * 9)) * 26 * (1 if F2["start"] - 0.1 < t < M2["start"] else 0)
        bob = 5 * math.sin(t * 3) + 30 * math.sin(hp * math.pi) * (1 - hp) + bounce
        dust_char(c, dx + 10, dy + 50 - bob, 0.62, t, fm, look=(1, -0.4) if t > M2["start"] else (0.6, 0),
                  arms="up" if (F2["start"] <= t < M2["start"] or t > F3["start"]) else "idle", squash=0.25 * math.sin(hp * math.pi))
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(120 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 600 + k * 134
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "NOSTRIL", 540, 290, 44, bg=(255, 225, 77))
        elif t < F2["start"]: R.label(im, "NOSE HAIRS", 540, 290, 44, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "TICKLE!", 540, 290, 52, bg=(231, 76, 60), fg=(255, 255, 255))
        elif t < st + 1.1: R.label(im, "NERVE SIGNAL", 540, 290, 44, bg=(255, 225, 77))
        else: R.label(im, "INTRUDER ALERT!", 540, 290, 48, bg=(231, 76, 60), fg=(255, 255, 255))
        if sniff > 0.25:  # the nose starts to wind up: AH... AH...
            hx, hy = (800 - px) * z + W / 2 + shx, (880 - py) * z + H / 2
            hic_text(im, hx, hy, int(80 + 30 * sniff), 1, "AH...", (255, 225, 77))
    ops.append(labs)

# ---------------- scene 2: the person sneezes ----------------
def blast_t(): return wtime("M3", "blast", 0.6)

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#CDEBFF")[:3]); g.add_color_stop_rgb(1, *hexc("#9FD3F5")[:3]); c.set_source(g); c.paint()
    c.rectangle(0, 1380, W, 600); c.set_source_rgba(*hexc("#F2C48D")); c.fill(); c.move_to(0, 1380); c.line_to(W, 1380); stroke(c, 6)
    t_in, t_shut, t_bl = wtime("M3", "deep", 0.05), wtime("M3", "shuts", 0.35), blast_t()
    inhale = ease((t - t_in) / 1.6) if t < t_bl else max(0, 1 - ease((t - t_bl) / 0.15))
    snap = pulse(t, t_bl, 0.1, 0.9)
    tilt = -0.22 * inhale + 0.25 * snap
    shirt = "#FF8A3D"
    for side in (-1, 1): limb(c, [(540 + side * 45, 1180), (540 + side * 48, 1300), (540 + side * 50, 1400)], 58, "#3D405B")
    c.save(); c.translate(0, -14 * inhale + 18 * snap)
    gloss(c, lambda cc: rrect(cc, 430 - 8 * inhale, 860, 220 + 16 * inhale, 340, 90), shirt, hl=False)
    hand_up = max(inhale, snap)
    limb(c, [(450, 900), (370, 1030 - 120 * hand_up), (470 - 20 * hand_up, 1010 - 180 * hand_up)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    limb(c, [(630, 900), (700, 1030), (690, 1110)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    hx, hy = 540, 690
    mood = "worried" if t < t_in else "shock" if t < t_shut else "sleepy"
    if t > t_bl + 1.4: mood = "happy"
    R.head(c, hx, hy, 0.95, t, "human", mood, hair="#3B2416", skin="#F5CBA7", tilt=tilt)
    if t_shut <= t < t_bl + 0.9:  # eyes squeezed shut
        c.save(); c.translate(hx, hy); c.rotate(tilt)
        for side in (-1, 1):
            ex, ey = side * 46 * 0.78 * 0.95, -8 * 0.95
            ellipse(c, ex, ey, 30, 34); c.set_source_rgba(*hexc("#F5CBA7")); c.fill()
            c.move_to(ex - 22, ey - 8); c.line_to(ex + 6 * side, ey + 2); c.line_to(ex - 22 * -1 if False else ex + 22, ey - 8)
            c.move_to(ex - 22, ey - 6); c.curve_to(ex - 8, ey + 10, ex + 8, ey + 10, ex + 22, ey - 6); c.new_path()
            c.move_to(ex - 22, ey + 4); c.curve_to(ex - 8, ey - 10, ex + 8, ey - 10, ex + 22, ey + 4); stroke(c, 6)
        c.restore()
    c.restore()
    # spray cone + Dusty shot out of the nose
    nx_, ny_ = hx + 60, hy + 60
    if t >= t_bl:
        q = (t - t_bl)
        for k in range(18):
            pp = (q * 1.8 + k / 18) % 1 if q < 1.2 else None
            if pp is None: break
            a = -0.5 + (k % 7) * 0.12
            ellipse(c, nx_ + 520 * pp * math.cos(a), ny_ + 520 * pp * math.sin(a) + 120 * pp * pp, 9 + k % 3 * 4, 9 + k % 3 * 4)
            c.set_source_rgba(0.75, 0.9, 1, 0.9 * (1 - pp)); c.fill_preserve(); stroke(c, 2.5, (0.3, 0.5, 0.7))
        fp = ease(min(1, q / 0.45)); fx, fy = lerp(nx_, 840, fp), lerp(ny_, 1030, fp) - 120 * math.sin(fp * math.pi)
        fx += 10 * math.sin(t * 7); fy += 12 * math.sin(t * 5)
        for k in range(4):  # speed lines
            yy = fy - 160 + k * 40
            c.move_to(fx - 120 - k * 25, yy); c.line_to(fx - 260 - k * 40, yy); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        dust_char(c, fx, fy, 0.58, t, "shock", look=(-1, 0), arms="fly", rot=0.35 + 0.1 * math.sin(t * 6))
    ach = pulse(t, t_bl, 0.08, 1.6)
    def labs(im):
        R.label(im, "SNEEZE!", 540, 330, 56, bg=(231, 76, 60), fg=(255, 255, 255))
        if inhale > 0.2 and t < t_bl: hic_text(im, 300, 820, int(70 + 40 * inhale), 1, "AH...", (255, 225, 77))
        if ach > 0.02: hic_text(im, 330, 830, int(130 * back(min(1, ach * 1.5))), ach, "ACHOO!", (255, 255, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#5A1A28")); c.paint()
        if who == "acid": dust_char(c, ax, 560 + rr * 1.2, rr / 150, t, "shock")
        else: nose_char(c, ax, 560 + rr * 0.2, rr / 300, t, "worried")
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
    nose_char(c, 370, 1270 - bob, 0.7, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle", legs=True)
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    dust_char(c, 850, 1515 - hop, 0.8, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            ks = [wtime("M4", "tissue", 0.1), wtime("M4", "wash", 0.5), wtime("M4", "never", 0.75)]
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
    F2, M2, F5 = LN["F2"], LN["M2"], LN["F5"]
    land = land_t()
    add(ext("slide"), 0.1, land - 0.15, 0.4)                    # Dusty flies up the nostril
    add(ext("hop"), land, 0.5, 0.5)                             # lands on the nose hairs
    add(ext("squeeze"), F2["start"], M2["start"] - F2["start"], 0.35)  # bouncing on / tickling the hairs
    add(ext("climb"), sig_t(), 1.1, 0.3)                        # signal zips up the nerve
    tb = blast_t()
    add(ext("slide"), wtime("M3", "deep", 0.05), 1.2, 0.25)     # big inhale, head tilts back
    add(ext("hop"), tb, 0.5, 0.6)                               # the sneeze snaps forward
    add(ext("slide"), tb + 0.05, 1.0, 0.45)                     # Dusty shoots out
    add(ext("hop"), F5["start"] - 0.2, 1.6, 0.5)                # follow hop
    mix = voice + music + sfx * 0.8
    sf.write(f"{B}/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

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
    nose_char(c, 290, 430, 0.82, t, "panic", look=(0.3, -0.3), arms="up", sniff=1, puff=1)
    for k in range(14):
        a = -0.4 + (k % 7) * 0.13; pp = 0.25 + (k * 0.37) % 0.7
        ellipse(c, 330 + 380 * pp * math.cos(a), 600 + 380 * pp * math.sin(a), 8 + k % 3 * 4, 8 + k % 3 * 4)
        c.set_source_rgba(0.75, 0.9, 1, 0.95); c.fill_preserve(); stroke(c, 2.5, (0.3, 0.5, 0.7))
    for k in range(3):
        c.move_to(470 - k * 20, 520 + k * 40); c.line_to(360 - k * 30, 520 + k * 40); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(9); c.stroke()
    dust_char(c, 600, 640, 0.62, t, "shock", look=(-1, -0.4), arms="fly", rot=0.35)
    for (x, y, r) in ((120, 120, 26), (620, 110, 20), (60, 640, 22)): sparkle(c, x, y, r)
    burst(c, 150, 190, 95, "#FFE14D")
    buf = np.ndarray((TH, TW, 4), np.uint8, surf.get_data()); img = Image.fromarray(buf[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    for k, (txt, col, sz) in enumerate(((text1, (255, 255, 255), 150), (text2, (255, 225, 77), 170))):
        f = ImageFont.truetype(ANT, sz); tw = d.textlength(txt, font=f); x = 1240 - tw; y = 110 + k * 190
        d.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0), stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
    hic_text(img, 150, 195, 52, 1, "ACHOO!", (231, 60, 76))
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
