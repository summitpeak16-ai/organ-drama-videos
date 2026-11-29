"""Two-voice Organ Drama audio: dialogue timeline, soft music, real-feeling SFX (no transition whooshes).
usage: python3 audio2.py episode2.json kokoro            (placeholder voices)
       python3 audio2.py episode2.json ext female.mp3 male.mp3   (ElevenLabs takes, split into lines)"""
import json, subprocess, sys, os
import numpy as np, soundfile as sf

EP, MODE = sys.argv[1], sys.argv[2]
OUT = os.environ.get("OD_BUILD", "build"); os.makedirs(OUT, exist_ok=True)
SR = 44100
ep = json.load(open(EP))
lines = ep["lines"]

def load(path):
    a = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(a, dtype=np.float32).copy()

def trim(a, thr=0.012):
    nz = np.where(np.abs(a) > thr)[0]
    if not len(nz): return a
    return a[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]

def split_take(a, n):
    """Split one take into n lines at its n-1 longest pauses."""
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    quiet = env < 0.01
    runs, s = [], None
    for i, q in enumerate(quiet):
        if q and s is None: s = i
        if not q and s is not None: runs.append((s, i)); s = None
    voiced = np.where(~quiet)[0]
    runs = [r for r in runs if r[0] > voiced[0] and r[1] < voiced[-1]]
    cuts = sorted(sorted(runs, key=lambda r: r[1] - r[0], reverse=True)[: n - 1])
    pts = [0] + [((r0 + r1) // 2) * hop for r0, r1 in cuts] + [len(a)]
    return [trim(a[pts[i]:pts[i + 1]]) for i in range(n)]

clips = {}
if MODE == "kokoro":
    from kokoro_onnx import Kokoro
    k = Kokoro("../models/kokoro.onnx", "../models/voices.bin")
    for ln in lines:
        fem = ln["who"] == "acid"
        v = "af_heart" if fem else "am_michael"
        raw, sr = k.create(ln["text"], voice=v, speed=1.05 if fem else 0.93, lang="en-us")
        sf.write(f"{OUT}/{ln['id']}_k.wav", raw, sr)
        pf = 1.12 if fem else 0.97
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/{ln['id']}_k.wav", "-af",
                        f"asetrate={int(sr*pf)},aresample={sr},atempo={1/pf:.4f}", f"{OUT}/{ln['id']}_p.wav"], check=True)
        clips[ln["id"]] = trim(load(f"{OUT}/{ln['id']}_p.wav"))
else:
    fem, mal = load(sys.argv[3]), load(sys.argv[4])
    fl = [l for l in lines if l["who"] == "acid"]; ml = [l for l in lines if l["who"] == "stomach"]
    def cut_at(a, starts):
        """Cut just before each line's first word, at the quietest 20 ms in the gap before it."""
        hop = int(0.02 * SR); pts = [0]
        for st in starts[1:]:
            lo, hi = int((st - 0.7) * SR), int((st + 0.05) * SR)
            best = min(range(lo, hi - hop, hop // 2), key=lambda i: np.mean(a[i:i + hop] ** 2))
            pts.append(best + hop // 2)
        pts.append(len(a))
        return [trim(a[pts[i]:pts[i + 1]]) for i in range(len(starts))]
    if len(sys.argv) > 5 and sys.argv[5] == "auto":
        # find each line's first word in a word-timed transcript of the take
        from faster_whisper import WhisperModel
        import re
        wm = WhisperModel("base.en", device="cpu", compute_type="int8")
        def norm(w): return re.sub(r"[^a-z]", "", w.lower())
        def starts_for(path, lines_):
            a16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
            segs, _ = wm.transcribe(np.frombuffer(a16, np.float32), word_timestamps=True)
            ws = [(norm(w.word), w.start) for s_ in segs for w in s_.words]
            out, j = [0.0], 0
            for ln in lines_[1:]:
                first = [norm(x) for x in re.sub(r"\[[^\]]*\]", "", ln["text"]).split()[:2]]
                best = None
                for k in range(j + 1, len(ws)):
                    if ws[k][0] and (ws[k][0] == first[0] or ws[k][0][:3] == first[0][:3]) and (len(first) < 2 or k + 1 >= len(ws) or ws[k + 1][0][:3] == first[1][:3]):
                        best = k; break
                if best is None:
                    for k in range(j + 1, len(ws)):
                        if ws[k][0][:3] == first[0][:3]: best = k; break
                j = best if best is not None else j + 1
                out.append(ws[j][1])
            print(path, ["%.2f" % x for x in out])
            return out
        fparts = cut_at(fem, starts_for(sys.argv[3], fl)); mparts = cut_at(mal, starts_for(sys.argv[4], ml))
    elif len(sys.argv) > 6:
        fs = [float(x) for x in sys.argv[5].split(",")]; ms = [float(x) for x in sys.argv[6].split(",")]
        fparts, mparts = cut_at(fem, fs), cut_at(mal, ms)
    else:
        fparts, mparts = split_take(fem, len(fl)), split_take(mal, len(ml))
    for l, a in zip(fl, fparts): clips[l["id"]] = a
    for l, a in zip(ml, mparts): clips[l["id"]] = a
def squeeze_pauses(a, maxp=0.26, thr=0.02):
    hop = int(0.01 * SR); q = [np.sqrt(np.mean(a[i:i + hop] ** 2)) < thr for i in range(0, len(a), hop)]
    out, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        seg = a[i * hop:j * hop]
        if q[i] and (j - i) * 0.01 > maxp:
            k = int(maxp * SR / 2); seg = np.concatenate([seg[:k], seg[-k:]])
        out.append(seg); i = j
    return np.concatenate(out)
DROP = [x for x in os.environ.get("OD_DROP", "").split(",") if x]
SPEED = float(os.environ.get("OD_SPEED", "1.0"))
for i in clips: clips[i] = squeeze_pauses(clips[i], maxp=float(os.environ.get("OD_MAXP", "0.26")))
if abs(SPEED - 1) > 1e-3:
    for i in list(clips):
        sf.write(f"{OUT}/_s.wav", clips[i], SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/_s.wav", "-af", f"atempo={SPEED}", f"{OUT}/_t.wav"], check=True)
        clips[i] = trim(load(f"{OUT}/_t.wav"))
lines = [l for l in lines if l["id"] not in DROP]
for i, a in clips.items(): sf.write(f"{OUT}/{i}.wav", a, SR)

GAP, SCENE_GAP = float(os.environ.get("OD_GAP", "0.18")), float(os.environ.get("OD_SGAP", "0.3"))
t = 0.3; timeline = []; voice = np.zeros(int(SR * 200), np.float32); prev = None
for ln in lines:
    a = clips[ln["id"]]
    if prev is not None: t += SCENE_GAP if ln["scene"] != prev else GAP
    s = int(t * SR); voice[s:s + len(a)] += a
    hop = SR // 30
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1; env = [min(1, e / (m * 0.55)) for e in env]
    timeline.append({**ln, "start": round(t, 3), "dur": round(len(a) / SR, 3), "env": env})
    t += len(a) / SR; prev = ln["scene"]
total = t + float(os.environ.get("OD_TAIL", "1.8"))
n = int(total * SR); voice = voice[:n]
voice = voice / (np.max(np.abs(voice)) + 1e-6) * 0.9

scenes = []
for ln in timeline:
    if scenes and scenes[-1]["name"] == ln["scene"]: scenes[-1]["end"] = ln["start"] + ln["dur"]
    else: scenes.append({"name": ln["scene"], "start": ln["start"], "end": ln["start"] + ln["dur"]})
scenes[0]["start"] = 0.0
for i in range(len(scenes) - 1):
    mid = (scenes[i]["end"] + scenes[i + 1]["start"]) / 2; scenes[i]["end"] = mid; scenes[i + 1]["start"] = mid
scenes[-1]["end"] = total

rng = np.random.default_rng(7)
def lp(x, k):  # simple moving-average low-pass
    return np.convolve(x, np.ones(k) / k, mode="same").astype(np.float32)
def env_ad(nn, a=0.005, d=0.2):
    tt = np.arange(nn) / SR; return np.minimum(1, tt / a) * np.exp(-tt / d)

# ---- music: soft ukulele-ish plucks + light shaker, low in the mix ----
music = np.zeros(n, np.float32)
def pluck(f, dur, amp):
    nn = int(dur * SR); tt = np.arange(nn) / SR
    w = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.5 for h in (1, 2, 3, 4))
    return (lp(w.astype(np.float32), 6) * env_ad(nn, 0.004, 0.22) * amp).astype(np.float32)
def nf(m): return 440 * 2 ** ((m - 69) / 12)
prog = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)]
pat = [0, 2, 1, 3, 2, 1, 3, 2]
beat = 60 / 100; i = 0; pos = 0.0
while pos < total:
    ch = prog[(i // 8) % 4]
    p = pluck(nf(ch[pat[i % 8]]), 0.5, 0.11 if i % 2 == 0 else 0.07)
    s = int(pos * SR); music[s:s + len(p)] += p[: max(0, n - s)]
    if i % 4 == 0:
        b = pluck(nf(ch[0] - 12), 0.8, 0.16); music[s:s + len(b)] += b[: max(0, n - s)]
    sh = (rng.standard_normal(int(0.05 * SR)) * env_ad(int(0.05 * SR), 0.002, 0.015) * 0.025).astype(np.float32)
    sh = sh - lp(sh, 8); music[s:s + len(sh)] += sh[: max(0, n - s)]
    i += 1; pos += beat / 2
fade = np.ones(n, np.float32); fl_ = int(1.5 * SR); fade[-fl_:] = np.linspace(1, 0, fl_)
music *= fade

# ---- SFX ----
sfx = np.zeros(n, np.float32)
def add(sig, at, g=1.0):
    s = int(at * SR)
    if 0 <= s < n: sfx[s:s + len(sig)] += (sig[: n - s] * g)
def bloop(f0=300, f1=900, dur=0.12, amp=0.35):  # water-drop 'plop'
    nn = int(dur * SR); tt = np.arange(nn) / SR
    f = f0 * (f1 / f0) ** (tt / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * env_ad(nn, 0.002, dur / 3) * amp).astype(np.float32)
def splash(dur=0.35, amp=0.18):
    nn = int(dur * SR); x = rng.standard_normal(nn).astype(np.float32)
    x = lp(x, 3) - lp(x, 40); return x * env_ad(nn, 0.01, 0.1) * amp
def rumble(dur=1.4, amp=0.35):  # tummy gurgle
    nn = int(dur * SR); tt = np.arange(nn) / SR
    x = lp(rng.standard_normal(nn).astype(np.float32), 120) * 6
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt) * np.sin(2 * np.pi * 1.3 * tt)
    f = 70 + 40 * np.sin(2 * np.pi * 2.2 * tt); tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4
    e = np.sin(np.linspace(0, np.pi, nn))
    return ((x + tone) * mod * e * amp).astype(np.float32)
def slosh(dur=1.0, amp=0.2):
    nn = int(dur * SR); x = rng.standard_normal(nn).astype(np.float32)
    x = lp(x, 12) - lp(x, 80); e = np.sin(np.linspace(0, np.pi, nn)) ** 2
    return x * e * amp * 2.5
def squish(dur=0.45, amp=0.3):
    nn = int(dur * SR); tt = np.arange(nn) / SR
    x = (lp(rng.standard_normal(nn).astype(np.float32), 20) * 4)
    f = 180 + 500 * tt / dur; tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return ((x * 0.6 + tone * 0.5) * np.sin(np.linspace(0, np.pi, nn)) * amp).astype(np.float32)
def sizzle(dur, amp=0.07):
    nn = int(dur * SR); x = rng.standard_normal(nn).astype(np.float32)
    x = x - lp(x, 5)
    crack = (rng.random(nn) > 0.9993).astype(np.float32); crack = np.convolve(crack, np.exp(-np.arange(200) / 30), mode="same")
    e = np.minimum(1, np.linspace(0, 4, nn)) * np.minimum(1, np.linspace(4, 0, nn))
    return (x * amp + crack * 0.25 * rng.standard_normal(nn)) * e
def pop(amp=0.25): return bloop(500, 1300, 0.07, amp)
def chime(amp=0.2):
    nn = int(1.4 * SR); tt = np.arange(nn) / SR
    w = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1046, 1), (1568, 0.5), (2093, 0.3)))
    return (w * np.exp(-tt * 3) * amp).astype(np.float32)

L = {l["id"]: l for l in timeline}
def slide(dur=0.8, amp=0.12):  # soft swoosh of a character gliding
    nn = int(dur * SR); x = rng.standard_normal(nn).astype(np.float32)
    x = lp(x, 6) - lp(x, 60); e = np.sin(np.linspace(0, np.pi, nn)) ** 1.5
    return x * e * amp * 2
def squelch(amp=0.18): return (bloop(220, 120, 0.12, amp) + splash(0.12, amp * 0.4)).astype(np.float32)
f1 = L["F1"]
for j in range(3):  # food drops into the stomach
    q_land = 0.04 + j * 0.27 + 0.24
    at = f1["start"] + q_land * f1["dur"]
    add(bloop(260, 700, 0.14, 0.3), at - 0.02); add(splash(0.3, 0.12), at)
F2, M2, F3, M3 = L["F2"], L["M2"], L["F3"], L["M3"]
add(slosh(1.6, 0.22), F2["start"] + 0.2)                      # stomach tips, liquid sloshes
add(slide(M2["dur"] * 0.8, 0.1), M2["start"] + 0.3)          # acid surfs toward the door
sq0 = F3["start"] + F3["dur"] * 0.45
add(squish(0.55, 0.3), sq0 + 0.15)                            # squeezes through the valve
for k in range(5): add(squelch(0.12), sq0 + 1.0 + k * 0.45)   # climbing the food pipe
mix = voice + music * 0.55 + sfx
mix = mix / (np.max(np.abs(mix)) + 1e-6) * 0.93
sf.write(f"{OUT}/mix.wav", mix, SR)
try:
    from faster_whisper import WhisperModel
    wm = WhisperModel("base.en", device="cpu", compute_type="int8")
    for ln in timeline:
        a16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{OUT}/{ln['id']}.wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        segs, _ = wm.transcribe(np.frombuffer(a16, np.float32), word_timestamps=True)
        ln["words"] = [[w.word.strip(), ln["start"] + w.start, ln["start"] + w.end] for s_ in segs for w in s_.words]
except Exception as e:
    print("no word timing:", e)
json.dump({"hook": ep.get("hook"), "steps": ep.get("steps", {}), "total": total, "scenes": scenes, "lines": timeline, "fix": ep["fix"],
           "keywords": ep["keywords"], "title": ep["title"]}, open(f"{OUT}/timeline.json", "w"))
print("total", round(total, 2)); [print(s["name"], round(s["start"], 2), round(s["end"], 2)) for s in scenes]
