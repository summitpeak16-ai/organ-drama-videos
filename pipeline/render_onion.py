"""Organ Drama, self-drawn edition: 'Why do onions make you cry?' (no external art)."""
import os, sys
os.environ.setdefault("OD_OW", "8"); os.environ.setdefault("OD_BUILD", "on_build")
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
EYEW = "#FFF7F2"    # eyeball white
IRIS = "#3FA7E0"
GAS = "#E7D9FF"     # onion-gas girl, pale lavender
GAS_D = "#B9A2F0"
TEAR = "#7FCBFF"

def eye_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", sting=0.0):
    """Eye: a big glossy eyeball guy with an eyelid cap and lashes. Origin at body centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    talk = R.talking("stomach", t); sw = math.sin(t * (8 if talk else 3)) * (25 if talk else 8)
    if arms == "wave": la, ra = (-300, -40 + sw), (300, -170 - abs(sw))
    elif arms == "rub": la, ra = (-120, -60 + sw * 0.6), (120, -60 - sw * 0.6)
    else: la, ra = (-320, 90 + sw), (320, 70 - sw)
    limb(c, [(-200, 60), (-260, 80), la], 22, "#F6C9C0", hand=True, hand_r=22)
    limb(c, [(200, 60), (260, 80), ra], 22, "#F6C9C0", hand=True, hand_r=22)
    for side in (-1, 1): limb(c, [(side * 80, 200), (side * 90, 250), (side * 90, 290)], 22, "#F6C9C0")
    for side in (-1, 1): ellipse(c, side * 95, 295, 34, 16); fill_stroke(c, "#F6C9C0", OWb)
    gloss(c, lambda cc: ellipse(cc, 0, 0, 240, 230), EYEW)
    c.save(); ellipse(c, 0, 0, 240, 230); c.clip()
    # red veins (more when stung)
    c.set_source_rgba(0.85, 0.15, 0.2, 0.35 + 0.55 * sting); c.set_line_width(4 + 2 * sting)
    for k in range(8):
        a = k * math.pi / 4 + 0.3; r0 = 235
        c.move_to(r0 * math.cos(a), r0 * math.sin(a))
        c.curve_to(170 * math.cos(a + 0.12), 170 * math.sin(a + 0.12), 140 * math.cos(a - 0.1), 140 * math.sin(a - 0.1), 110 * math.cos(a + 0.05), 110 * math.sin(a + 0.05)); c.stroke()
    if sting > 0.02:
        ellipse(c, 0, 0, 240, 230); c.set_source_rgba(1, 0.3, 0.35, 0.25 * sting); c.fill()
    # blue iris ring as a belly badge
    ellipse(c, 0, 125, 92, 70); c.set_source_rgba(*hexc(IRIS)); c.fill_preserve(); stroke(c, 6)
    ellipse(c, 0, 125, 44, 34); c.set_source_rgba(*hexc("#10202E")); c.fill()
    ellipse(c, -22, 108, 14, 10); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()
    # eyelid cap with lashes
    c.move_to(-236, -60); c.curve_to(-200, -270, 200, -270, 236, -60); c.curve_to(120, -120, -120, -120, -236, -60); c.close_path()
    fill_stroke(c, "#F2A99B", OWb)
    for k in range(7):
        a = math.pi + 0.35 + k * (math.pi - 0.7) / 6
        x0, y0 = 236 * math.cos(a), -60 + 150 * math.sin(a) * 1.0
        c.move_to(x0 * 0.9, y0 - 40); c.line_to(x0 * 1.02, y0 - 80)
    stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 10 * s, 0.95 * s, t, "stomach", mood, look, seed=3, sweat=mood in ("panic", "worried"))

def gas_char(c, x, y, s, t, mood="happy", look=(0, 0), arms="idle", squash=0.0, alpha=1.0):
    """Onion Gas: a cute wispy cloud girl with a pink bow and a little sprout. Origin at bottom centre."""
    c.push_group()
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.2 * squash), s * (1 - 0.2 * squash))
    talk = R.talking("acid", t); sw = math.sin(t * (9 if talk else 4)) * (28 if talk else 10)
    if arms == "up": la, ra = (-160, -260 + sw), (160, -260 - sw)
    else: la, ra = (-190, -90 + sw), (190, -100 - sw)
    limb(c, [(-110, -140), (-150, -130), la], 16, GAS_D, hand=True, hand_r=17)
    limb(c, [(110, -140), (150, -130), ra], 16, GAS_D, hand=True, hand_r=17)
    # wispy tail instead of legs
    c.move_to(-50, -40); c.curve_to(-30, 20 + 10 * math.sin(t * 5), 30, -10, 10, 40 + 8 * math.sin(t * 6)); c.curve_to(50, 0, 60, -30, 50, -40); c.close_path()
    fill_stroke(c, GAS, 6)
    def cloud(cc):
        cc.new_path()
        for (bx, by, br) in ((0, -150, 118), (-95, -110, 70), (95, -110, 70), (-70, -225, 70), (70, -225, 70), (0, -255, 72)):
            cc.new_sub_path(); cc.arc(bx, by, br, 0, 2 * math.pi)
    cloud(c); c.set_source_rgba(0, 0, 0); c.set_line_width(OWb * 2); c.stroke()
    gloss(c, cloud, GAS, lw=0.1, hl_pos=(0.3, 0.2))
    # sprout on top (onion tip)
    c.move_to(0, -320); c.curve_to(-10, -370, 20, -400, 10, -430); stroke(c, 10, (0.2, 0.55, 0.2))
    c.move_to(0, -320); c.curve_to(-10, -370, 20, -400, 10, -430); c.set_source_rgba(*hexc("#6CCB5F")); c.set_line_width(5); c.stroke()
    c.restore()
    c.save(); c.translate(x + 70 * s, y - 280 * s); c.rotate(0.3); c.scale(0.5 * s, 0.5 * s)
    for side in (-1, 1):
        c.move_to(0, 0); c.curve_to(side * 30, -55, side * 95, -45, side * 85, 0); c.curve_to(side * 95, 45, side * 30, 55, 0, 0); c.close_path()
        c.set_source_rgba(*hexc("#FF5FA2")); c.fill_preserve(); stroke(c, 8)
    ellipse(c, 0, 0, 22, 24); c.set_source_rgba(*hexc("#E23D86")); c.fill_preserve(); stroke(c, 8)
    c.restore()
    hf_face(c, x, y - 165 * s * (1 - 0.2 * squash), 0.74 * s, t, "acid", mood, look, lashes=True, seed=1)
    c.pop_group_to_source(); c.paint_with_alpha(alpha)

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

def pop_text(img, x, y, sz, txt="OUCH!", a=1.0, col=(231, 60, 76)):
    if a <= 0.02 or sz < 6: return
    d = ImageDraw.Draw(img); f = _AF.setdefault(("pt", sz), ImageFont.truetype(ANT, sz)); tw = d.textlength(txt, font=f)
    d.text((x - tw / 2 + 5, y - sz * 0.6 + 7), txt, font=f, fill=(0, 0, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    d.text((x - tw / 2, y - sz * 0.6), txt, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))

def teardrop(c, x, y, r, a=1.0):
    c.save(); c.translate(x, y); c.move_to(0, -r * 1.6); c.curve_to(r * 1.1, -r * 0.2, r, r, 0, r); c.curve_to(-r, r, -r * 1.1, -r * 0.2, 0, -r * 1.6); c.close_path()
    c.set_source_rgba(*hexc(TEAR)[:3], a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke()
    ellipse(c, -r * 0.3, -r * 0.2, r * 0.22, r * 0.3); c.set_source_rgba(1, 1, 1, 0.8 * a); c.fill(); c.restore()

def onion(c, x, y, s, cut=0.0):
    """A chopped onion on a board: whole half + some sliced rings."""
    c.save(); c.translate(x, y); c.scale(s, s)
    def half(cc): cc.move_to(-130, 0); cc.curve_to(-130, -170, 130, -170, 130, 0); cc.close_path()
    gloss(c, half, "#F3E6F7", hl_pos=(0.3, 0.3))
    for k in range(1, 4):
        r = 130 * (1 - k * 0.23); c.move_to(-r, 0); c.curve_to(-r, -r * 1.3, r, -r * 1.3, r, 0); stroke(c, 4, (0.65, 0.45, 0.75))
    c.move_to(-130, 0); c.curve_to(-130, -170, 130, -170, 130, 0)
    c.set_source_rgba(*hexc("#B0703A")); c.set_line_width(10); c.stroke()
    for k in range(3):
        ellipse(c, 200 + k * 40, -18, 26, 22); c.set_source_rgba(*hexc("#F3E6F7")); c.fill_preserve(); stroke(c, 5)
        ellipse(c, 200 + k * 40, -18, 13, 11); stroke(c, 3, (0.65, 0.45, 0.75))
    c.restore()

def knife(c, x, y, s, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(0, 0); c.line_to(260, -10); c.curve_to(300, -12, 310, -60, 280, -70); c.line_to(0, -70); c.close_path(); fill_stroke(c, "#D9E2EA", 6)
    c.move_to(20, -58); c.line_to(250, -60); stroke(c, 4, (1, 1, 1))
    rrect(c, -170, -62, 175, 54, 22); fill_stroke(c, "#6B4226", 6)
    c.restore()

# ---------------- scene 1: chopping board -> eye ----------------
def pulse(t, t0, up=0.12, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return ease((t - t0) / up)
    return max(0.0, 1 - ease((t - t0 - up) / down))

def chop_times():
    M1 = LN["M1"]; return [M1["start"] + M1["dur"] * k for k in (0.08, 0.3, 0.52)]

def gas_path():
    return [(300, 1700), (140, 1350), (600, 1150), (780, 1000)]

def sc_inside(c, t, ops):
    F1, M1, F2, M2, F3 = (LN[i] for i in ("F1", "M1", "F2", "M2", "F3"))
    CT = chop_times(); chop = sum(pulse(t, h, 0.08, 0.25) for h in CT)
    land = F2["start"] + F2["dur"] * 0.7
    sting = ease((t - M2["start"]) / 0.4)
    squeeze_t = M2["start"] + M2["dur"] * 0.62
    gland = pulse(t, squeeze_t, 0.15, 0.6)
    flood = ease((t - squeeze_t) / 0.8)
    # camera: slow push, then pan up toward the eye when the gas lands
    u = ease((t - F2["start"]) / 2.0); z = 1.0 + 0.03 * t / 17 + 0.06 * u
    px, py = 540, lerp(1000, 900, u)
    shx = 6 * min(1, chop) * math.sin(t * 60)
    c.translate(W / 2 + shx, H / 2); c.scale(z, z); c.translate(-px, -py)
    tissue_bg(c, t, top="#4A1C2E", bot="#8E3A55")
    # eye socket glow
    ellipse(c, 560, 830, 470, 450); c.set_source_rgba(1, 0.75, 0.8, 0.12); c.fill()
    # tear gland at the upper-outer corner with a little duct
    gx, gy = 905, 480; gs = 1 - 0.25 * gland
    c.save(); c.translate(gx, gy); c.scale(1.0 + 0.1 * gland, gs)
    def _gl(cc):
        for (bx, by, br) in ((-60, 8, 44), (-15, -18, 50), (35, -10, 48), (75, 14, 38), (10, 24, 46)): cc.new_sub_path(); cc.arc(bx, by, br, 0, 2 * math.pi)
    _gl(c); c.set_source_rgb(0, 0, 0); c.set_line_width(OWb * 2); c.stroke()
    gloss(c, _gl, "#F48FB1", lw=0.1)
    teardrop(c, -20, 8, 12); teardrop(c, 30, 4, 10)
    c.restore()
    for lw, col in ((34, "#000000"), (20, "#F7A6B8")):
        c.move_to(870, 530); c.curve_to(860, 560, 840, 580, 820, 600); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # nerve zaps when stung
    if sting > 0.05 and t < squeeze_t + 0.6:
        for k in range(3):
            a = -0.9 + k * 0.5; r0 = 300; fl = (math.sin(t * 30 + k) > 0)
            if not fl: continue
            x0, y0 = 560 + 330 * math.cos(a), 830 + 330 * math.sin(a)
            c.move_to(x0, y0); c.line_to(x0 + 40, y0 - 30); c.line_to(x0 + 20, y0 - 40); c.line_to(x0 + 70, y0 - 80)
            c.set_source_rgba(*hexc("#FFE14D")); c.set_line_width(10); c.stroke()
    # the Eye
    em = "happy"
    if t > M1["start"]: em = "worried"
    if t > M2["start"]: em = "panic"
    if t > F3["start"] + 0.8: em = "happy"
    look = (-0.6, 1) if t < land else (-0.4, 0.6) if t < F3["start"] else (-0.8, 0.8)
    eye_char(c, 560, 830, 1.12, t, em, look, arms="rub" if M2["start"] < t < F3["start"] else "idle", sting=sting * (1 - flood * 0.7))
    # cutting board + onion + knife at the bottom
    rrect(c, 40, 1720, 760, 90, 30); fill_stroke(c, "#E0A86A", OWb)
    for k in range(3): c.move_to(80, 1745 + k * 20); c.line_to(760, 1745 + k * 20); stroke(c, 3, (0.7, 0.45, 0.25))
    onion(c, 300, 1720, 0.9)
    kr = -0.25 + 0.3 * min(1, chop)
    knife(c, 560, 1640 + 70 * min(1, chop), 0.85, kr)
    # broken onion cells popping on each chop
    for h in CT:
        p = (t - h) / 0.6
        if 0 < p < 1:
            for k in range(6):
                a = k * math.pi / 3 + h; rr = 40 + 90 * p
                ellipse(c, 450 + rr * math.cos(a), 1640 + rr * math.sin(a) * 0.6, 14 * (1 - p) + 3, 12 * (1 - p) + 3)
                c.set_source_rgba(0.9, 0.85, 1, 1 - p); c.fill()
    # gas wisps rising during M1
    for k in range(8):
        p = ((t * 0.35) + k / 8) % 1
        if t < 0.3: break
        wx = 300 + 140 * math.sin(k * 1.7 + p * 4); wy = 1640 - 800 * p
        ellipse(c, wx, wy, 26 + 20 * p, 20 + 16 * p); c.set_source_rgba(0.85, 0.78, 1, 0.45 * (1 - p)); c.fill()
    # tears: flood from the gland down across the eye
    if flood > 0.01:
        for k in range(14):
            p = ((t - squeeze_t) * 0.9 + k / 14) % 1
            tx = 810 - 230 * p + 25 * math.sin(k * 2.3); ty = 600 + 560 * p
            teardrop(c, tx, ty, 18 + 6 * (k % 3), min(1, flood * 1.5))
        # a wave sheet along the eye surface
        ellipse(c, 560, 1185, 330 * flood, 40 * flood); c.set_source_rgba(*hexc(TEAR)[:3], 0.8); c.fill_preserve(); stroke(c, 5)
    # Onion Gas: rises from the onion (F1), drifts and lands on the eye (F2), washed away (F3)
    if t < land:
        p = ease(t / land); gxp, gyp = bez(gas_path(), p)
        gas_char(c, gxp, gyp, 0.5, t, "happy", look=(0.6, -1), arms="up")
    else:
        hp = min(1, (t - land) / 0.45)
        gm = "sass"
        if t > M2["start"] + 0.4: gm = "shock"
        wash = ease((t - F3["start"] - 0.3) / 1.6)
        bob = 6 * math.sin(t * 3) + 30 * math.sin(hp * math.pi) * (1 - hp)
        wx, wy = lerp(780, 140, wash), lerp(1000, 1330, wash) - bob
        c.save(); c.translate(wx, wy); c.rotate(-1.2 * wash); c.translate(-wx, -wy)
        gas_char(c, wx, wy, 0.5, t, gm if wash < 0.05 else "panic", look=(0.3, -0.8), arms="up" if t > F3["start"] else "idle",
                 squash=0.3 * math.sin(hp * math.pi), alpha=1 - 0.5 * wash)
        c.restore()
    def labs(im):
        hook = os.environ.get("OD_HOOK") or TL.get("hook")
        if hook and t < 2.6:
            d = ImageDraw.Draw(im); words = hook.upper().split(); mid = (len(words) + 1) // 2
            for k, ln_ in enumerate((" ".join(words[:mid]), " ".join(words[mid:]))):
                sz = int(110 * min(1, 0.6 + 0.4 * back(t / 0.3))); f = _AF.setdefault(("h", sz), ImageFont.truetype(ANT, sz))
                tw = d.textlength(ln_, font=f); y = 250 + k * 124
                d.text((540 - tw / 2 + 6, y + 8), ln_, font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(0, 0, 0))
                d.text((540 - tw / 2, y), ln_, font=f, fill=(255, 225, 77) if k else (255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
        elif t < M1["start"]: R.label(im, "ONION GAS", 540, 290, 44, bg=(255, 225, 77))
        elif t < F2["start"]: R.label(im, "ONION CELLS BREAK", 540, 290, 42, bg=(255, 225, 77))
        elif t < M2["start"]: R.label(im, "GAS HITS THE EYE", 540, 290, 42, bg=(255, 225, 77))
        elif t < squeeze_t: R.label(im, "NERVES STING!", 540, 290, 48, bg=(231, 76, 60), fg=(255, 255, 255))
        else: R.label(im, "TEAR GLAND", 540, 290, 46, bg=(127, 203, 255))
        if sting > 0.05 and t < F3["start"]:
            a = pulse(t, M2["start"], 0.1, 1.2)
            pop_text(im, 190, 640, int(90 * back(min(1, a * 1.5))), "OUCH!", a)
    ops.append(labs)

# ---------------- scene 2: the person ----------------
def person_chops(st, en):
    return [st + 0.4 + k * 0.55 for k in range(int((en - st - 0.6) / 0.55))]

def sc_person(c, t, ops, st, en):
    u = (t - st) / (en - st)
    c.translate(W / 2, H * 0.42); z = 1.0 + 0.08 * ease(u); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#FFF1D6")[:3]); g.add_color_stop_rgb(1, *hexc("#FFD9A8")[:3]); c.set_source(g); c.paint()
    for k in range(6): rrect(c, 60 + k * 170, 160, 140, 120, 14); c.set_source_rgba(1, 1, 1, 0.5); c.fill()  # kitchen tiles
    c.rectangle(0, 1240, W, 700); c.set_source_rgba(*hexc("#C98B5A")); c.fill(); c.move_to(0, 1240); c.line_to(W, 1240); stroke(c, 6)
    CH = person_chops(st, en); ch = sum(pulse(t, h, 0.08, 0.25) for h in CH)
    shirt = "#2EB67D"
    gloss(c, lambda cc: rrect(cc, 410, 860, 260, 380, 90), shirt, hl=False)
    limb(c, [(440, 920), (360, 1060), (420, 1200)], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    limb(c, [(640, 920), (720, 1060), (680, 1180 + 30 * min(1, ch))], 44, shirt, hand=True, hand_r=28, skin="#F5CBA7")
    rrect(c, 250, 1200, 580, 70, 26); fill_stroke(c, "#E0A86A", OWb)
    onion(c, 430, 1205, 0.55)
    knife(c, 650, 1180 + 30 * min(1, ch), 0.6, -0.2 + 0.25 * min(1, ch))
    R.head(c, 540, 690, 0.95, t, "human", "worried", hair="#1F2A44", skin="#F5CBA7", sweat=False)
    for k in range(6):  # streaming tears
        p = ((t - st) * 0.8 + k / 6) % 1; side = -1 if k % 2 else 1
        teardrop(c, 540 + side * 58, 700 + 230 * p, 14, 1 - p * 0.6)
    for k in range(6):  # onion gas wisps
        p = ((t - st) * 0.4 + k / 6) % 1
        ellipse(c, 430 + 60 * math.sin(k * 2 + p * 5), 1150 - 380 * p, 24 + 18 * p, 18 + 14 * p); c.set_source_rgba(0.8, 0.72, 1, 0.5 * (1 - p)); c.fill()
    def labs(im):
        R.label(im, "ONION TEARS!", 540, 330, 56, bg=(127, 203, 255))
    ops.append(labs)
    for (ax, who) in ((170, "acid"), (910, "stomach")):
        act = R.talking(who, t); rr = 105 * (1.08 if act else 0.95)
        ellipse(c, ax, 560, rr + 10, rr + 10); c.set_source_rgba(*hexc("#FFE14D" if act else "#FFFFFF")); c.fill_preserve(); stroke(c, 7)
        c.save(); ellipse(c, ax, 560, rr, rr); c.clip(); c.set_source_rgba(*hexc("#5A1A28")); c.paint()
        if who == "acid": gas_char(c, ax, 560 + rr * 1.25, rr / 170, t, "shock")
        else: eye_char(c, ax, 560 + rr * 0.35, rr / 300, t, "happy")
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
    for (sx, sw_) in ((370, 220), (830, 120)):
        ellipse(c, sx, 1520, sw_, 22); c.set_source_rgba(0.3, 0.5, 0.45, 0.25); c.fill()
    bob = abs(math.sin(t * (6 if R.talking("stomach", t) else 2.5))) * 10 + 20 * abs(math.sin(t * 6)) * end
    eye_char(c, 370, 1240 - bob, 0.75, t, "happy", look=(0.6, 0.2), arms="wave" if end > 0 else "idle")
    hop = abs(math.sin(t * 7)) * (10 if R.talking("acid", t) else 3) + 45 * abs(math.sin(t * 5)) * end
    gas_char(c, 830, 1500 - hop, 0.72, t, "happy", look=(-1, -0.3), arms="up" if end > 0 else "idle")
    def lst(im):
        d = ImageDraw.Draw(im)
        tx = "BODY FIX"; f0 = mont(96); tw = d.textlength(tx, font=f0)
        d.text((540 - tw / 2, 225), tx, font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
        if t < F5["start"] - 0.1:
            for k, it in enumerate(TL["fix"]):
                st_k = M4["start"] + [0.0, 0.36, 0.62][k] * M4["dur"]
                if t < st_k: continue
                sc = back((t - st_k) / 0.3); f = mont(max(8, int(44 * sc))); y = 380 + k * 118
                d.rounded_rectangle((40, y, 1040, y + 100), radius=28, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
                d.ellipse((62, y + 18, 126, y + 82), fill=(26, 188, 156), outline=(0, 0, 0), width=6)
                d.line((78, y + 50, 92, y + 64, 112, y + 36), fill=(255, 255, 255), width=10)
                d.text((146, y + 24), it, font=f, fill=(20, 20, 20))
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
        if a.ndim > 1: a = a.mean(axis=1)
        return a / (np.max(np.abs(a)) + 1e-6)
    def add(a, at, dur, g):
        a = a[: int(dur * SR)].copy(); k = min(len(a), int(0.15 * SR)); a[-k:] *= np.linspace(1, 0, k)
        s = int(at * SR); sfx[s:s + len(a)] += a[: n - s] * g
    F2, M2, F3, F5 = LN["F2"], LN["M2"], LN["F3"], LN["F5"]
    land = F2["start"] + F2["dur"] * 0.7
    add(ext("slide"), 0.3, 2.6, 0.3)                                              # gas floats up
    for h in chop_times(): add(ext("hop"), h, 0.3, 0.45)                          # knife chops
    add(ext("hop"), land, 0.5, 0.45)                                              # gas lands on the eye
    add(ext("squeeze"), M2["start"] + M2["dur"] * 0.62, 0.7, 0.5)                 # tear gland squeezes
    add(ext("slosh"), M2["start"] + M2["dur"] * 0.62 + 0.3, 1.8, 0.4)            # tear wave washes her away
    sc_p = next(s for s in TL["scenes"] if s["name"] == "person")
    for h in person_chops(sc_p["start"], sc_p["end"]): add(ext("hop"), h, 0.25, 0.25)  # person chopping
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
    g.add_color_stop_rgb(0, *hexc("#8FD3FF")[:3]); g.add_color_stop_rgb(1, *hexc("#3A1F6B")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW * 0.3, TH * 0.55)
    for k in range(16):
        a = k * math.pi / 8; c.move_to(0, 0); c.arc(0, 0, 1400, a, a + 0.13); c.close_path(); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    t = 99.0
    eye_char(c, 290, 400, 0.8, t, "panic", look=(0.3, -0.3), arms="wave", sting=0.8)
    for k, (tx, ty) in enumerate(((235, 430), (345, 460), (220, 540), (360, 580))): teardrop(c, tx, ty, 20)
    gas_char(c, 585, 715, 0.7, t, "sass", look=(-1, -0.4), arms="up")
    onion(c, 120, 715, 0.7)
    for (x, y, r) in ((120, 110, 26), (600, 110, 20), (560, 300, 16)): sparkle(c, x, y, r)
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
