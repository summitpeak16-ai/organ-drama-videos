"""Cut the Higgsfield images into layers at 1080x1920.
Inputs (hf/): plate.png (stomach scene without Acid), sheet.png (Acid 2x2 poses), couch.png, compare.png, ending.png"""
import json, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

K = 1080 / 768
def up(a, interp=cv2.INTER_LANCZOS4): return cv2.resize(a, (1080, 1920), interpolation=interp)
def load(n): return np.array(Image.open(f"hf/{n}.png").convert("RGB"))
meta = {}

# ---------- stomach plate: cavity, liquid pool, floating food ----------
rgb = load("plate"); im = rgb.astype(int); R, G, B = im[..., 0], im[..., 1], im[..., 2]
lime = (G > 170) & (R > 120) & (R < 235) & (B < 140) & (G > R + 10)
lab, n = ndi.label(lime)
pool = lab == (1 + int(np.argmax(ndi.sum(lime, lab, range(1, n + 1)))))
filled = ndi.binary_fill_holes(ndi.binary_closing(pool, iterations=3))
holes = filled & ~pool
hl, hn = ndi.label(holes)
foods = sorted([(np.where(hl == i)[1].mean(), hl == i) for i in range(1, hn + 1) if (hl == i).sum() > 1500], key=lambda f: f[0])
seed = (520, 850); sc = im[seed[1], seed[0]]
near = (np.abs(R - sc[0]) < 18) & (np.abs(G - sc[1]) < 18) & (np.abs(B - sc[2]) < 18)
box = np.zeros_like(near); box[780:900, 330:680] = True
ol, on = ndi.label(near & box)
opening = ol == ol[seed[1], seed[0]] if ol[seed[1], seed[0]] else ol == (1 + int(np.argmax(ndi.sum(near & box, ol, range(1, on + 1)))))
limeish = (G > R + 8) & (B < 170) & (G > 150)
lb = np.zeros_like(limeish); lb[820:1100, 180:680] = True
cavity = ndi.binary_fill_holes(ndi.binary_closing(filled | opening | (limeish & lb), iterations=8))
op_col = np.median(rgb[opening], axis=0).astype(np.uint8)
bg = rgb.copy()
cav_in = ndi.binary_erosion(cavity, iterations=2)
greenish = (G > R - 5) & ndi.binary_dilation(cavity, iterations=7)
bg[cav_in | greenish] = op_col
Image.fromarray(up(bg)).save("hf/P_bg.png")
Image.fromarray(up(cav_in.astype(np.uint8) * 255, cv2.INTER_NEAREST)).save("hf/P_cavity.png")
def cut(src, m, name):
    a = np.dstack([src, (m * 255).astype(np.uint8)])
    ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    w, h = int((x1 - x0) * K), int((y1 - y0) * K)
    Image.fromarray(cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_LANCZOS4)).save(f"hf/P_{name}.png")
    return [x0 * K, y0 * K, w, h]
for name, (_, m) in zip(("turkey", "pie"), foods[:2]):
    meta[name] = cut(rgb, ndi.binary_dilation(m, iterations=3), name)
meta["pool_top"] = float(np.where(pool)[0].min() * K)
# esophagus tube mask (for the burning tint): per row, the widest light-pink run near the tube column
tube = np.zeros(pool.shape, bool)
pinkish = (R > 205) & (G > 95) & (B > 105) & (R - G > 40)
for y in range(0, 535):
    row = pinkish[y, 320:500]; best, cur, start = (0, 0, 0), 0, 0
    for x, v in enumerate(row):
        if v:
            if cur == 0: start = x
            cur += 1
            if cur > best[0]: best = (cur, start, x)
        else: cur = 0
    if best[0] > 25: tube[y, 320 + best[1]:321 + best[2]] = True
tube = ndi.binary_closing(tube, iterations=3)
Image.fromarray(up(tube.astype(np.uint8) * 255, cv2.INTER_NEAREST)).save("hf/P_tube.png")
meta["tube_px"] = int(tube.sum())

# ---------- Acid poses from the 2x2 sheet (white background) ----------
sh = load("sheet")
names = ["talk", "surf", "squeeze", "panic"]
for q, name in enumerate(names):
    qx, qy = (q % 2) * 512, (q // 2) * 512
    crop = sh[qy:qy + 512, qx:qx + 512].copy()
    c = crop.astype(int)
    white = (c.min(axis=2) > 232)
    wl, _ = ndi.label(white)
    border = set(np.unique(np.concatenate([wl[0], wl[-1], wl[:, 0], wl[:, -1]]))) - {0}
    bgm = np.isin(wl, list(border))
    fg = ~bgm
    fl, fn = ndi.label(fg)
    keep = np.zeros_like(fg)
    for i in range(1, fn + 1):
        m = fl == i; ys, xs = np.where(m)
        if m.sum() < 120: continue
        if name == "squeeze" and (ys.max() - ys.min()) < 30 and (xs.max() - xs.min()) > 100: continue  # the gap line
        keep |= m
    alpha = cv2.GaussianBlur((keep * 255).astype(np.uint8), (3, 3), 0)
    ys, xs = np.where(keep); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Image.fromarray(np.dstack([crop, alpha])[y0:y1, x0:x1]).save(f"hf/A_{name}.png")

# ---------- ending: cut both characters off the mint background ----------
en = load("ending"); e = en.astype(int)
mint = np.array([179, 240, 214])
d_mint = np.abs(e - mint).sum(axis=2)
floorish = (e.min(axis=2) > 205) & (e[..., 1] > 225)
bgish = (d_mint < 70) | floorish | ((np.abs(e[..., 0] - e[..., 1] + 20) < 40) & (e[..., 1] > 190) & (e[..., 0] < 215) & (e[..., 2] > 180))
bl, _ = ndi.label(bgish)
border = set(np.unique(np.concatenate([bl[0], bl[-1], bl[:, 0], bl[:, -1]]))) - {0}
fg = ~np.isin(bl, list(border))
fl, fn = ndi.label(fg)
comps = sorted([(int((fl == i).sum()), i) for i in range(1, fn + 1)], reverse=True)[:2]
chars = {}
for s, i in comps:
    m = ndi.binary_fill_holes(fl == i); xs = np.where(m)[1]
    chars["stomach" if xs.mean() < 420 else "acid"] = m
plate_e = en.copy()
allm = ndi.binary_dilation(chars["stomach"] | chars["acid"], iterations=4)
plate_e = cv2.inpaint(plate_e, allm.astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
Image.fromarray(up(plate_e)).save("hf/E_bg.png")
for k, m in chars.items(): meta["E_" + k] = cut(en, ndi.binary_dilation(m, iterations=1), "E_" + k)
for k in ("couch", "compare"): Image.fromarray(up(load(k))).save(f"hf/{k}_1080.png")
json.dump(meta, open("hf/meta2.json", "w"))
print(meta)
