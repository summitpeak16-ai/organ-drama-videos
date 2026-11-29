"""Organ Drama, Higgsfield-art edition: animates the 5 Higgsfield images with the ElevenLabs dialogue."""
import json, math, os, subprocess, sys
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
TL = json.load(open("build/timeline.json"))
LINES = TL["lines"]; SC = TL["scenes"]; TOTAL = TL["total"]
LN = {l["id"]: l for l in LINES}
M = json.load(open("hf/meta2.json")); M1 = json.load(open("hf/layers.json"))
def rgbf(p): return np.array(Image.open(p).convert("RGB")).astype(np.float32) / 255
P_BG = rgbf("hf/P_bg.png")
CAV = (np.array(Image.open("hf/P_cavity.png").convert("L")) > 127); CAVs = cv2.GaussianBlur(CAV.astype(np.float32), (0, 0), 1.2)
TUBE = cv2.GaussianBlur((np.array(Image.open("hf/P_tube.png").convert("L")) > 127).astype(np.float32), (0, 0), 2)
COUCH = Image.open("hf/couch_1080.png").convert("RGB"); COMP = Image.open("hf/compare_1080.png").convert("RGB")
E_BG = Image.open("hf/E_bg.png").convert("RGB")
def rgba(p): return Image.open(p).convert("RGBA")
POSE = {k: rgba(f"hf/A_{k}.png") for k in ("talk", "surf", "squeeze", "panic")}
POSE["sit"] = rgba("hf/L_acid.png")
FOOD = {k: rgba(f"hf/P_{k}.png") for k in ("turkey", "pie")}
E_ST, E_AC = rgba("hf/P_E_stomach.png"), rgba("hf/P_E_acid.png")
STOM_FACE = Image.open("hf/plate.png").convert("RGB").crop((430, 630, 690, 840))
ACID_FACE = POSE["panic"]
ys_, xs_ = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = 790, 1180
FONTD = "/usr/share/fonts/truetype/google-fonts/ofl/"
ANTON = FONTD + "anton/" + [f for f in os.listdir(FONTD + "anton") if f.endswith(".ttf")][0]
MONT = FONTD + "montserrat/Montserrat[wght].ttf"
_F = {}
def font(path, size, var=None):
    k = (path, size, var)
    if k not in _F:
        f = ImageFont.truetype(path, size)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _F[k] = f
    return _F[k]

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def back(x): x = max(0, min(1, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def line_at(t):
    for l in LINES:
        if l["start"] <= t < l["start"] + l["dur"]: return l
def mouth(who, t):
    l = line_at(t)
    if not l or l["who"] != who: return 0.0
    i = int((t - l["start"]) * FPS); return l["env"][i] if i < len(l["env"]) else 0.0
def bez(p, u):
    v = 1 - u; return tuple(v ** 3 * p[0][k] + 3 * v * v * u * p[1][k] + 3 * v * u * u * p[2][k] + u ** 3 * p[3][k] for k in (0, 1))
def blink(t, seed): return ((t + seed * 1.7) % 3.4) < 0.12
def hexf(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255

# ---------- drawing helpers ----------
OUT = (38, 22, 20)
def draw_mouth(d, cx, cy, w, op, skin, s=1.0):
    d.ellipse((cx - w * 1.2, cy - 16 * s, cx + w * 1.2, cy + 20 * s), fill=skin)
    h = 6 * s + 34 * s * op
    box = (cx - w, cy - h * 0.35, cx + w, cy + h * 0.75)
    d.ellipse(box, fill=(123, 36, 49))
    if h > 14 * s: d.ellipse((cx - w * 0.55, cy + h * 0.15, cx + w * 0.55, cy + h * 0.7), fill=(240, 122, 136))
    d.ellipse(box, outline=OUT, width=max(2, int(5 * s)))
def draw_blink(d, cx, cy, rx, ry, skin, s=1.0):
    d.ellipse((cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 3), fill=skin)
    d.arc((cx - rx, cy - ry * 0.6, cx + rx, cy + ry * 0.9), 15, 165, fill=OUT, width=max(2, int(6 * s)))
def sweat(d, x, y, s=1.0):
    pts = [(x + 14 * s * math.sin(a), y + 22 * s * (-math.cos(a) if a < math.pi / 2 or a > 3 * math.pi / 2 else -math.cos(a) * 0.6)) for a in np.linspace(0, 2 * math.pi, 24)]
    d.polygon(pts, fill=(140, 205, 255), outline=OUT, width=int(4 * s))
def flame(d, x, y, s, t, seed=0):
    f = 1 + 0.18 * math.sin(t * 15 + seed * 2)
    for col, k, ow in (((242, 92, 42), 1.0, 5), ((255, 194, 61), 0.62, 0), ((255, 242, 176), 0.3, 0)):
        pts = []
        for a in np.linspace(0, 2 * math.pi, 30):
            r = (1 - math.sin(a)) ** 0.9
            pts.append((x + 42 * k * s * math.cos(a) * r * 0.9, y - 60 * k * s * f * (1 + math.sin(a)) * 0.9 + 20 * k * s))
        d.polygon(pts, fill=col, outline=OUT if ow else None, width=ow)
def pill(img, text, x, y, size=40, bg=(255, 255, 255), fg=(20, 20, 20), sc=1.0):
    if sc <= 0.05: return
    d = ImageDraw.Draw(img); f = font(MONT, max(8, int(size * sc)), b"Black"); tw = d.textlength(text, font=f)
    hh = size * sc
    d.rounded_rectangle((x - tw / 2 - 26 * sc, y - hh * 0.75, x + tw / 2 + 26 * sc, y + hh * 0.8), radius=int(22 * sc), fill=bg, outline=(0, 0, 0), width=6)
    d.text((x - tw / 2, y - hh * 0.66), text, font=f, fill=fg)

def paste(base, layer, x, y, h=None, rot=0.0, sx=1.0, sy=1.0, anchor=(0.5, 1.0)):
    """Composite an RGBA layer (PIL) onto a float RGB array, anchored at its bottom-centre by default."""
    lw, lh = layer.size
    k = (h / lh) if h else 1.0
    lay = layer.resize((max(1, int(lw * k * sx)), max(1, int(lh * k * sy))), Image.LANCZOS)
    if abs(rot) > 1e-3: lay = lay.rotate(math.degrees(rot), resample=Image.BICUBIC, expand=True)
    lw, lh = lay.size; ox, oy = int(x - lw * anchor[0]), int(y - lh * anchor[1])
    arr = np.asarray(lay).astype(np.float32) / 255
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + lw), min(H, oy + lh)
    if x1 <= x0 or y1 <= y0: return
    sub = arr[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; a = sub[..., 3:4]
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - a) + sub[..., :3] * a

def camera(img_u8, cx, cy, z, theta=0.0):
    Mx = cv2.getRotationMatrix2D((cx, cy), -math.degrees(theta), z)
    Mx[0, 2] += W / 2 - cx; Mx[1, 2] += H / 2 - cy
    return cv2.warpAffine(img_u8, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), Mx
def tp(Mx, x, y): return (Mx[0, 0] * x + Mx[0, 1] * y + Mx[0, 2], Mx[1, 0] * x + Mx[1, 1] * y + Mx[1, 2])

def liquid(img, t, theta, level):
    s, c = math.sin(theta), math.cos(theta)
    yw = (xs_ - CX) * s + (ys_ - CY) * c + CY; xw = (xs_ - CX) * c - (ys_ - CY) * s + CX
    d = yw - (level + 9 * np.sin(xw * 0.018 + t * 3.2) + 5 * np.sin(xw * 0.041 - t * 2.1))
    a = np.clip(d / 1.5 + 0.5, 0, 1) * CAVs
    col = np.where((d < 26)[..., None], hexf("#C8EE6E"), hexf("#A9DD3B"))
    col = np.where((np.abs(d) < 3.2)[..., None], hexf("#5E9A1E"), col)
    img[:] = img * (1 - a[..., None]) + col * a[..., None]
    for k in range(9):
        bx = 420 + (k * 97) % 560; by = level + 60 + ((k * 61 + t * 40) % 260); r = 7 + k % 3 * 4
        m = ((xw - bx) ** 2 + (yw - by) ** 2 < r * r) & CAV & (d > 10)
        img[m] = img[m] * 0.35 + hexf("#E2FF9E") * 0.65

STOM_SKIN = tuple(int(v * 255) for v in P_BG[1050, 771])
ACID_SKIN = (190, 230, 85)
TUBE_P = [(605, 790), (585, 640), (548, 330), (540, -40)]

# ---------- scene A: inside the stomach ----------
def scene_stomach(t):
    F1, F2, M2, F3, M3 = (LN[i] for i in ("F1", "F2", "M2", "F3", "M3"))
    tilt = ease((t - F2["start"] - 0.3) / 1.8)
    theta = math.radians(22) * tilt + math.radians(1.0) * math.sin(t * 1.3)
    img = P_BG.copy()
    lvl = lerp(M["pool_top"] + 8, M["pool_top"] - 45, tilt) + 6 * math.sin(t * 1.1)
    liquid(img, t, theta, lvl)
    for k, name in enumerate(("turkey", "pie")):
        x0, y0, w, h = M[name]
        fl = img.copy(); paste(fl, FOOD[name], x0 + w / 2 + 25 * tilt * (k + 1), y0 + h + 6 * math.sin(t * 2 + k) - 50 * tilt,
                               rot=0.08 * math.sin(t * 1.5 + k) + theta * 0.5)
        img = img * (1 - CAVs[..., None]) + fl * CAVs[..., None]
    burn = ease((t - M3["start"] - 0.2) / 1.6)
    if burn > 0:
        a = TUBE[..., None] * burn * (0.55 + 0.1 * math.sin(t * 9))
        img = img * (1 - a) + hexf("#FF3B1F") * a
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
    mo = mouth("stomach", t)
    if mo > 0.08: draw_mouth(d, 771, 1093, 46, mo, STOM_SKIN, 1.35)
    if blink(t, 0): draw_blink(d, 679, 1001, 48, 50, STOM_SKIN, 1.3); draw_blink(d, 869, 1015, 48, 50, STOM_SKIN, 1.3)
    if t > F2["start"] + 0.5: sweat(d, 960, 930 + ((t * 40) % 50), 1.3)
    img = np.asarray(pil).astype(np.float32) / 255
    # Acid's path
    talkA = mouth("acid", t); hop = abs(math.sin(t * 7)) * 10 * (talkA > 0.08)
    home = (382, 1282)
    sq_t = F3["start"] + F3["dur"] * 0.45
    if t < F2["start"]:
        a = POSE["sit"].copy(); da = ImageDraw.Draw(a)
        if talkA > 0.08: draw_mouth(da, 140, 212, 22, talkA, ACID_SKIN, 0.85)
        if blink(t, 1): draw_blink(da, 87, 181, 28, 30, ACID_SKIN, 0.9); draw_blink(da, 186, 170, 28, 30, ACID_SKIN, 0.9)
        sq = 1 + 0.03 * math.sin(t * 13) * (talkA > 0.08)
        paste(img, a, home[0], home[1] - hop - abs(math.sin(t * 3)) * 3, sx=1 / sq ** 0.5, sy=sq, rot=0.04 * math.sin(t * 2))
    elif t < M2["start"] + 0.3:
        pop = back((t - F2["start"]) / 0.3)
        paste(img, POSE["panic"], home[0], home[1] - 6 - hop, h=330 * pop, rot=0.06 * math.sin(t * 18))
    elif t < sq_t:
        u = ease((t - M2["start"] - 0.3) / (sq_t - M2["start"] - 0.5))
        path = [(home[0], home[1]), (470, 1150), (560, 960), (612, 880)]
        x, y = bez(path, u)
        paste(img, POSE["surf"], x, y - 8 * math.sin(t * 6) - hop, h=lerp(300, 240, u), rot=lerp(-0.25, -0.1, u) + 0.05 * math.sin(t * 5))
    else:
        u = ease((t - sq_t) / (M3["start"] + M3["dur"] - sq_t + 0.4))
        x, y = bez(TUBE_P, lerp(0.02, 0.62, u))
        if t < M3["start"]:
            squish = math.sin(min(1, (t - sq_t) / 0.8) * math.pi)
            paste(img, POSE["squeeze"], x, y + 60, h=210, sx=1 - 0.25 * squish, sy=1 + 0.15 * squish, anchor=(0.5, 0.5))
        else:
            paste(img, POSE["panic"], x, y + 40, h=170, rot=0.08 * math.sin(t * 16), anchor=(0.5, 0.5))
            pd = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); dd = ImageDraw.Draw(pd)
            for k in range(4):
                fx, fy = bez(TUBE_P, lerp(0.02, 0.62, u) - 0.06 + k * 0.05)
                flame(dd, fx + (55 if k % 2 else -55), fy + 30, 0.55 * burn + 0.01, t, k)
            img = np.asarray(pd).astype(np.float32) / 255
    # camera
    climb = ease((t - sq_t - 0.3) / 2.2)
    z = lerp(1.03 + 0.03 * min(1, t / 8) + 0.05 * tilt, 1.22, climb)
    cx, cy = lerp(720, 600, climb), lerp(1120, 790, climb)
    out, Mx = camera((np.clip(img, 0, 1) * 255).astype(np.uint8), cx, cy, z, theta * (1 - climb * 0.5))
    pil = Image.fromarray(out)
    if F2["start"] - 0.1 < t < M2["start"] + 1.0: pill(pil, "HE LAID DOWN!", 540, 330, 44, (255, 225, 77), sc=back((t - F2["start"] + 0.1) / 0.35))
    if M2["start"] + 1.0 < t < sq_t + 0.6:
        rx, ry = tp(Mx, 605, 771); pill(pil, "TOP DOOR (VALVE)", 540, 330, 40, sc=back((t - M2["start"] - 1.0) / 0.35))
    if t > M3["start"]: pill(pil, "FOOD PIPE", 540, 330, 44, (255, 225, 77), sc=back((t - M3["start"]) / 0.35))
    return pil

# ---------- scene B: on the couch ----------
def avatar(pil, x, y, r, who, t):
    act = line_at(t) is not None and line_at(t)["who"] == who
    k = 1.0 + (0.1 + 0.05 * mouth(who, t) if act else 0)
    rr = int(r * k); d = ImageDraw.Draw(pil)
    d.ellipse((x - rr - 10, y - rr - 10, x + rr + 10, y + rr + 10), fill=(255, 225, 77) if act else (255, 255, 255), outline=(0, 0, 0), width=7)
    src = STOM_FACE if who == "stomach" else ACID_FACE.crop((0, 0, ACID_FACE.width, int(ACID_FACE.height * 0.78)))
    s = src.copy(); s.thumbnail((2 * rr, 2 * rr)) if False else None
    sw, shh = src.size; sc = (2 * rr) / min(sw, shh); s = src.resize((int(sw * sc), int(shh * sc)), Image.LANCZOS)
    bgc = Image.new("RGB", (2 * rr, 2 * rr), (160, 60, 72) if who == "stomach" else (250, 235, 200))
    if s.mode == "RGBA": bgc.paste(s, ((2 * rr - s.width) // 2, (2 * rr - s.height) // 2), s)
    else: bgc.paste(s, ((2 * rr - s.width) // 2, (2 * rr - s.height) // 2))
    mask = Image.new("L", (2 * rr, 2 * rr), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * rr, 2 * rr), fill=255)
    pil.paste(bgc, (x - rr, y - rr), mask)
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(0, 0, 0), width=5)

def scene_couch(t, st, en):
    u = (t - st) / (en - st)
    z = lerp(1.0, 1.12, ease(u)); cx, cy = lerp(540, 540, u), lerp(960, 1080, ease(u))
    out, Mx = camera(np.asarray(COUCH), cx, cy, z, math.radians(0.6) * math.sin(t * 1.5))
    pil = Image.fromarray(out)
    gx, gy = tp(Mx, 513, 1146)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    pul = 0.5 + 0.5 * math.sin(t * 8)
    for r, a in ((190, 40), (140, 70), (90, 110)):
        rr = r * (0.9 + 0.2 * pul); gd.ellipse((gx - rr, gy - rr, gx + rr, gy + rr), fill=(255, 40, 20, int(a * (0.6 + 0.4 * pul))))
    glow = glow.filter(ImageFilter.GaussianBlur(28)); pil.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(pil)
    if t > LN["M4"]["start"]:
        for k in range(3):
            ph = ((t * 0.9 + k / 3) % 1)
            flame(d, gx - 50 + k * 50, gy - 40 - ph * 160, 0.5 * (1 - ph) + 0.05, t, k)
    avatar(pil, 250, 345, 112, "acid", t); avatar(pil, 830, 345, 112, "stomach", t)
    if t > LN["M4"]["start"] + LN["M4"]["dur"] * 0.55:
        pill(pil, "HEARTBURN", 540, 560, 54, (231, 76, 60), (255, 255, 255), back((t - LN["M4"]["start"] - LN["M4"]["dur"] * 0.55) / 0.35))
    return pil

# ---------- scene C: sitting up vs lying down ----------
def scene_compare(t, st, en):
    M5 = LN["M5"]; ws = [w for w in M5.get("words", []) if w[0].lower().startswith("when")]
    half = ws[1][1] - 0.15 if len(ws) > 1 else M5["start"] + M5["dur"] * 0.55
    u1 = ease((t - M5["start"] + 0.2) / 0.9); u2 = ease((t - half) / 0.9)
    L_ = (277, 994); R_ = (802, 994)
    cx = lerp(lerp(540, L_[0], u1), R_[0], u2); cy = lerp(960, 1000, u1)
    z = lerp(1.0, 1.32, u1)
    out, Mx = camera(np.asarray(COMP), cx, cy, z)
    pil = Image.fromarray(out); d = ImageDraw.Draw(pil)
    if t < M5["start"]:
        avatar(pil, 250, 345, 105, "acid", t); avatar(pil, 830, 345, 105, "stomach", t)
        pill(pil, "HOW DO WE STOP IT?", 540, 540, 48, (255, 225, 77), sc=back((t - st) / 0.35))
    elif t < half:
        pill(pil, "SITTING UP", 540, 330, 48, (46, 204, 113), (255, 255, 255), back((t - M5["start"]) / 0.35))
        pill(pil, "GRAVITY KEEPS ACID DOWN", 540, 1320, 36, sc=back((t - M5["start"] - 0.6) / 0.35))
    else:
        pill(pil, "LYING DOWN", 540, 330, 48, (231, 76, 60), (255, 255, 255), back((t - half) / 0.35))
        pill(pil, "ACID FLOWS BACK UP", 540, 1320, 36, sc=back((t - half - 0.6) / 0.35))
    return pil

# ---------- scene D: body fix + follow ----------
def scene_tips(t, st, en):
    M6, F6 = LN["M6"], LN["F6"]
    img = np.asarray(E_BG).astype(np.float32) / 255
    end = ease((t - F6["start"] + 0.2) / 0.5)
    s = E_ST.copy(); ds = ImageDraw.Draw(s)
    mo = mouth("stomach", t)
    if mo > 0.08: draw_mouth(ds, 406, 356, 34, mo, (240, 125, 135), 1.0)
    x0, y0, w, h = M["E_stomach"]
    bob = abs(math.sin(t * (6 if mo > 0.08 else 2.5))) * (12 if mo > 0.08 else 5) + 25 * abs(math.sin(t * 6)) * end
    sq = 1 + 0.02 * math.sin(t * 12) * (mo > 0.08)
    paste(img, s, x0 + w / 2, y0 + h - bob, sx=1 / sq ** 0.5, sy=sq, rot=0.03 * math.sin(t * 2))
    a = E_AC.copy(); da = ImageDraw.Draw(a); ma = mouth("acid", t)
    if ma > 0.08: draw_mouth(da, 162, 221, 22, ma, ACID_SKIN, 0.85)
    if blink(t, 1): draw_blink(da, 119, 182, 30, 32, ACID_SKIN, 0.9); draw_blink(da, 211, 189, 30, 32, ACID_SKIN, 0.9)
    x0, y0, w, h = M["E_acid"]
    hop = abs(math.sin(t * 7)) * (10 if ma > 0.08 else 3) + 45 * abs(math.sin(t * 5)) * end
    paste(img, a, x0 + w / 2, y0 + h - hop, rot=0.06 * math.sin(t * 3))
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
    f0 = font(MONT, 96, b"Black"); tw = d.textlength("BODY FIX", font=f0)
    d.text((540 - tw / 2, 225), "BODY FIX", font=f0, fill=(255, 225, 77), stroke_width=12, stroke_fill=(0, 0, 0))
    for k, it in enumerate(TL["fix"] if end < 0.5 else []):
        st_k = M6["start"] + [0.0, 0.48, 0.66][k] * M6["dur"]
        if t < st_k: continue
        sc = back((t - st_k) / 0.3); f = font(MONT, max(8, int(40 * sc)), b"Black"); y = 380 + k * 118
        d.rounded_rectangle((40, y, 1040, y + 100), radius=28, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
        d.ellipse((62, y + 18, 126, y + 82), fill=(26, 188, 156), outline=(0, 0, 0), width=6)
        d.line((78, y + 50, 92, y + 64, 112, y + 36), fill=(255, 255, 255), width=10)
        d.text((146, y + 26), it, font=f, fill=(20, 20, 20))
    if end > 0.02:
        b_ = back(end); f2 = font(MONT, max(8, int(50 * b_)), b"Black"); msg = "FOLLOW FOR MORE ORGAN DRAMA"; tw = d.textlength(msg, font=f2)
        d.rounded_rectangle((540 - tw / 2 - 34, 450, 540 + tw / 2 + 34, 450 + 96 * b_), radius=48, fill=(231, 76, 60), outline=(0, 0, 0), width=7)
        d.text((540 - tw / 2, 464), msg, font=f2, fill=(255, 255, 255))
    return pil

# ---------- captions + brand ----------
def chunks(l):
    words = l["text"].split(); groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or len(" ".join(cur)) > 11 or w[-1] in ",.!?": groups.append(cur); cur = []
    if cur: groups.append(cur)
    ws = l.get("words") or []; ns = sum(map(len, groups))
    st = [ws[min(len(ws) - 1, int(i * len(ws) / ns))][1] for i in range(ns)] if ws else [l["start"] + l["dur"] * i / ns for i in range(ns)]
    out, k = [], 0
    for g in groups: out.append([st[k], None, g]); k += len(g)
    for i in range(len(out)): out[i][1] = out[i + 1][0] if i + 1 < len(out) else l["start"] + l["dur"] + 0.2
    return out
CH = [c for l in LINES for c in chunks(l)]; KEY = set(TL["keywords"])
def caption(img, t, Y=1440):
    for st, en, g in CH:
        if st <= t < en:
            p = min(1, (t - st) / 0.12); sc = 0.75 + 0.25 * back(p)
            f = font(ANTON, int(138 * sc)); d = ImageDraw.Draw(img)
            raw = [w.upper().replace("’", "'") for w in g]; wd = [d.textlength(w + " ", font=f) for w in raw]
            x = W / 2 - sum(wd) / 2 + d.textlength(" ", font=f) / 2
            for w, ww in zip(raw, wd):
                col = (255, 225, 77) if w.strip(",.!?\"") in KEY else (255, 255, 255)
                d.text((x + 7, Y + 9), w, font=f, fill=(0, 0, 0), stroke_width=13, stroke_fill=(0, 0, 0))
                d.text((x, Y), w, font=f, fill=col, stroke_width=12, stroke_fill=(0, 0, 0)); x += ww
            return
def brand(img):
    d = ImageDraw.Draw(img); f = font(MONT, 28, b"Black")
    d.rounded_rectangle((36, 150, 300, 202), radius=26, fill=(0, 0, 0)); d.text((60, 159), "ORGAN DRAMA", font=f, fill=(255, 225, 77))

def frame(t):
    sc = next(s for s in SC if s["start"] <= t < s["end"]) if t < SC[-1]["end"] else SC[-1]
    n = sc["name"]
    if n == "stomach": im = scene_stomach(t)
    elif n == "couch": im = scene_couch(t, sc["start"], sc["end"])
    elif n == "compare": im = scene_compare(t, sc["start"], sc["end"])
    else: im = scene_tips(t, sc["start"], sc["end"])
    caption(im, t, 850 if n == "tips" else 1440); brand(im); return im

# ---------- audio: dialogue, soft music, movement-only effects ----------
def build_audio():
    SR = 44100; n = int(TOTAL * SR); voice = np.zeros(n, np.float32); rng = np.random.default_rng(5)
    for l in LINES:
        a, _ = sf.read(f"build/{l['id']}.wav", dtype="float32"); s = int(l["start"] * SR); voice[s:s + len(a)] += a[: n - s]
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
    def add(sig, at):
        s = int(at * SR)
        if 0 <= s < n: sfx[s:s + len(sig)] += sig[: n - s]
    def noise_band(dur, lo, hi, amp, shape="hump"):
        m = int(dur * SR); x = rng.standard_normal(m).astype(np.float32)
        x = np.convolve(x, np.ones(lo) / lo, "same") - np.convolve(x, np.ones(hi) / hi, "same")
        e = np.sin(np.linspace(0, np.pi, m)) ** 2 if shape == "hump" else np.exp(-np.arange(m) / SR / 0.05)
        return x * e * amp
    def bloop(f0, f1, dur, amp):
        m = int(dur * SR); tt = np.arange(m) / SR; f = f0 * (f1 / f0) ** (tt / dur)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (dur / 3)) * amp).astype(np.float32)
    F2, M2, F3, M3 = LN["F2"], LN["M2"], LN["F3"], LN["M3"]
    add(noise_band(1.8, 12, 80, 0.55), F2["start"] + 0.3)                       # liquid sloshes as the body tips
    sq_t = F3["start"] + F3["dur"] * 0.45
    add(noise_band(sq_t - M2["start"] - 0.5, 6, 60, 0.22), M2["start"] + 0.3)   # Acid surfs to the door
    add(noise_band(0.5, 20, 200, 0.6) + bloop(180, 650, 0.5, 0.25), sq_t)      # squeezing through the valve
    k = 0
    while sq_t + 0.9 + k * 0.45 < M3["start"] + M3["dur"]:                      # climbing the food pipe
        add(bloop(240, 120, 0.12, 0.16), sq_t + 0.9 + k * 0.45); k += 1
    # ElevenLabs sound effects, when present, replace the synthesized ones (movement only)
    def ext(name):
        p = f"hf/sfx_{name}.wav"
        if not os.path.exists(p): return None
        a, _ = sf.read(p, dtype="float32"); a = a.mean(axis=1) if a.ndim > 1 else a
        return a / (np.max(np.abs(a)) + 1e-6)
    names = ("slosh", "slide", "squeeze", "climb", "hop")
    if all(ext(k) is not None for k in names):
        sfx[:] = 0
        def fit(a, dur, fade=0.15):
            a = a[: int(dur * SR)].copy(); fl = min(len(a), int(fade * SR)); a[-fl:] *= np.linspace(1, 0, fl); return a
        add(fit(ext("slosh"), 2.0) * 0.55, F2["start"] + 0.3)
        add(fit(ext("slide"), max(0.6, sq_t - M2["start"] - 0.5)) * 0.4, M2["start"] + 0.3)
        add(fit(ext("squeeze"), 1.0) * 0.55, sq_t)
        add(fit(ext("climb"), M3["start"] + M3["dur"] - sq_t - 0.9) * 0.4, sq_t + 0.9)
        add(fit(ext("hop"), 1.6) * 0.5, LN["F6"]["start"] - 0.2)
    mix = voice + music + sfx * 0.8
    sf.write("hf/episode.wav", mix / np.max(np.abs(mix)) * 0.93, SR)

def render(i0, i1, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for fi in range(i0, i1): p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(out + ".tmp.mp4", out)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]: frame(float(tt)).save(f"hf/e_{tt}.jpg", quality=88)
    else:
        from multiprocessing import Pool
        build_audio(); N = int(TOTAL * FPS); parts = 4; cuts = [N * i // parts for i in range(parts + 1)]
        with Pool(2) as pool: pool.starmap(render, [(cuts[i], cuts[i + 1], f"hf/part{i}.mp4") for i in range(parts)])
        with open("hf/parts.txt", "w") as f:
            for i in range(parts): f.write(f"file 'part{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "hf/parts.txt", "-i", "hf/episode.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", sys.argv[2]], check=True)
        print("done")
