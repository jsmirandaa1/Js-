"""SPOT THE DIFFERENCE — vídeo longo 16:9 (28 puzzles, 4 níveis) + 10 shorts verticais (3 puzzles cada) em 2 versões (_yt / _soc).
Uso: python3 build_spot.py [lote]                -> voz + longo + 20 shorts + srt
     python3 build_spot.py lote --frames L|S t1,t2 [k plat]
"""
import os, sys, math, json, random, subprocess, importlib, functools
os.environ["BR_VID"] = "03"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build_brainrush01 as B
import build_brainrush01_shorts as S
from brgfx import *

LOTE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "spot01"
SD = importlib.import_module(f"{LOTE}_data")
FPS, SR = 30, B.SR
OUT = f"/tmp/claude-0/{LOTE}"; os.makedirs(OUT, exist_ok=True)
VN = lambda k: f"{LOTE}_{k}"
NUMW = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
PW, PH = 1000, 660          # tamanho "lógico" de cada cena

# ------------------------------------------------------------------ geração dos puzzles
@functools.lru_cache(maxsize=512)
def emo(name, size): return Image.open(A + f"e_{name.lower().replace(' ', '_')}_3d.png").convert("RGBA").resize((size, size), Image.LANCZOS)

def colorful(name):
    a = np.asarray(emo(name, 64).convert("RGBA")).astype(np.float32); m = a[..., 3] > 128
    if m.sum() < 50: return False
    rgb = a[..., :3][m]; return float((rgb.max(1) - rgb.min(1)).mean()) > 45

@functools.lru_cache(None)
def asymmetric(name):
    a = np.asarray(emo(name, 64)).astype(np.float32); return float(np.abs(a - a[:, ::-1]).mean()) > 18

def make_puzzle(seed, li, short=False):
    rng = random.Random(seed); name, col, nobj, ndiff, types, Tl, Ts = SD.LEVELS[li]
    th = SD.THEMES[seed % len(SD.THEMES)]; pool = th[3]
    objs = []; tries = 0
    while len(objs) < nobj and tries < 4000:
        tries += 1; sz = rng.randint(100, 150) if li < 2 else rng.randint(80, 125)
        x, y = rng.uniform(sz / 2 + 10, PW - sz / 2 - 10), rng.uniform(sz / 2 + 10, PH - sz / 2 - 10)
        if all(math.hypot(x - o["x"], y - o["y"]) > (sz + o["s"]) * 0.52 for o in objs):
            objs.append(dict(e=rng.choice(pool), x=x, y=y, s=sz, rot=rng.uniform(-12, 12)))
    diffs = []; idx = list(range(len(objs))); rng.shuffle(idx)
    for i in idx:
        if len(diffs) >= ndiff: break
        t = types[len(diffs) % len(types)] if li >= 2 else rng.choice(types)
        o = objs[i]
        if t == "hue" and not colorful(o["e"]): t = "swap"
        if t == "flip" and not asymmetric(o["e"]): t = "remove" if rng.random() < 0.5 else "swap"
        if t == "swap": d = dict(i=i, t=t, e2=rng.choice([p for p in pool if p != o["e"]]))
        elif t == "scale": d = dict(i=i, t=t, f=rng.choice([0.62, 1.4]))
        else: d = dict(i=i, t=t)
        diffs.append(d)
    return dict(theme=th, objs=objs, diffs=diffs, li=li)

def hue_shift(im, deg=110):
    a = im.getchannel("A"); h, s_, v = im.convert("RGB").convert("HSV").split()
    h = h.point(lambda x: (x + int(deg / 360 * 255)) % 256); out = Image.merge("HSV", (h, s_, v)).convert("RGBA"); out.putalpha(a); return out

@functools.lru_cache(maxsize=256)
def scene(pz_key, variant, W_, H_):
    pz = PZ[pz_key]; th = pz["theme"]; sc = W_ / PW
    im = grad(W_, H_, th[1], th[2]).convert("RGBA")
    dd = {d["i"]: d for d in pz["diffs"]}
    for i, o in enumerate(pz["objs"]):
        e, s_, rot, flip = o["e"], o["s"], o["rot"], False
        if variant == 1 and i in dd:
            d = dd[i]
            if d["t"] == "remove": continue
            if d["t"] == "swap": e = d["e2"]
            if d["t"] == "scale": s_ = int(s_ * d["f"])
            if d["t"] == "flip": flip = True
        img = emo(e, max(8, int(s_ * sc)))
        if variant == 1 and i in dd and dd[i]["t"] == "hue": img = hue_shift(img)
        if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(img, (int(o["x"] * sc - img.width / 2), int(o["y"] * sc - img.height / 2)))
    m = rrect((W_, H_), int(28 * sc), (255, 255, 255, 255)).getchannel("A"); im.putalpha(m)
    out = Image.new("RGBA", (W_ + 16, H_ + 16), (0, 0, 0, 0)); out.alpha_composite(rrect((W_ + 16, H_ + 16), int(32 * sc), GOLD_L + (255,)))
    out.alpha_composite(im, (8, 8)); return out

def circles(img, pz_key, cx, cy, W_, H_, upto, t_since):
    pz = PZ[pz_key]; sc = W_ / PW; d = ImageDraw.Draw(img); x0, y0 = cx - (W_ + 16) / 2 + 8, cy - (H_ + 16) / 2 + 8
    for j, df in enumerate(pz["diffs"][:upto]):
        o = pz["objs"][df["i"]]; r = o["s"] * sc * (0.62 if df["t"] != "scale" else 0.62 * max(1, df["f"]))
        p = eback(min(1, (t_since - j * 0.45) / 0.3)); rr = r * max(0.01, p)
        X, Y = x0 + o["x"] * sc, y0 + o["y"] * sc
        d.ellipse((X - rr, Y - rr, X + rr, Y + rr), outline=(255, 40, 60), width=max(5, int(9 * sc)))

# ------------------------------------------------------------------ voz
def ensure_voice():
    want = {VN("intro"): SD.INTRO_V, VN("outro"): SD.OUTRO_V, VN("reveal"): SD.REVEAL_V}
    for i, v in enumerate(SD.LEVEL_V): want[VN(f"lv{i}")] = v
    for n, v in SD.FIND_V.items(): want[VN(f"find{n}")] = v
    for k in range(10):
        want[VN(f"end_yt{k}")] = f"How many did you find? Subscribe for part {NUMW[k + 1]}!"
        want[VN(f"end_soc{k}")] = f"How many did you find? Follow for part {NUMW[k + 1]}!"
    want[VN("end_yt9")] = "How many did you find? Subscribe for more brain games!"; want[VN("end_soc9")] = "How many did you find? Follow for more brain games!"
    todo = {k: v for k, v in want.items() if k not in B.META or B.META[k]["text"] != v}
    if not todo: return
    import soundfile as sf
    from kokoro_onnx import Kokoro
    kk = Kokoro("/tmp/claude-0/kokoro/model.onnx", "/tmp/claude-0/kokoro/voices.npz")
    for name, text in todo.items():
        a, sr = kk.create(text, voice="am_michael", speed=1.1, lang="en-us")
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(nz[0] - 300, 0): nz[-1] + 1500]
        sf.write(f"{B.VOZ}/{name}.wav", a, sr); B.META[name] = {"dur": len(a) / sr, "text": text, "words": []}
    json.dump(B.META, open(f"{B.VOZ}/meta.json", "w"), indent=1); print("voz ok", len(todo), flush=True)
dur = lambda k: B.META[VN(k)]["dur"]

# ------------------------------------------------------------------ linhas do tempo
PZ = {}
def puzzle_scene(key, seed, li, short, T):
    PZ[key] = make_puzzle(seed, li, short); n = len(PZ[key]["diffs"])
    rv = 0.6 + 0.45 * n + 1.6
    return dict(kind="puzzle", key=key, li=li, T=T, n=n, dur=T + rv)

def timeline_long():
    TL = []; t = 0.0
    d = dur("intro"); TL.append(dict(kind="intro", start=t, dur=0.4 + d + 0.8)); t += TL[-1]["dur"]
    gi = 0
    for li in range(4):
        d = dur(f"lv{li}"); TL.append(dict(kind="level", li=li, start=t, dur=0.3 + d + 1.0)); t += TL[-1]["dur"]
        for j in range(SD.PER_LEVEL):
            sc = puzzle_scene(f"L{gi}", 1000 + gi * 7, li, False, SD.LEVELS[li][5]); sc.update(start=t, gi=gi); TL.append(sc); t += sc["dur"]; gi += 1
    d = dur("outro"); TL.append(dict(kind="outro", start=t, dur=0.4 + d + 2.5)); t += TL[-1]["dur"]
    return TL, t

PLAT = "yt"
def timeline_short(k):
    TL = []; t = 0.0
    for j, li in enumerate([0, 1, 2] if k % 2 == 0 else [1, 2, 3]):
        sc = puzzle_scene(f"S{k}_{j}", 5000 + k * 31 + j * 3, li, True, SD.LEVELS[li][6]); sc.update(start=t, n_in=j, mid=(j == 1)); TL.append(sc); t += sc["dur"]
    ev = f"end_{PLAT}{k}"; d = dur(ev); TL.append(dict(kind="outro", start=t, dur=0.2 + d + 1.6, endv=ev)); t += TL[-1]["dur"]
    return TL, t

def audio(TL, total, path):
    Nn = int((total + 0.3) * SR); voice = np.zeros(Nn, np.float32); fx = np.zeros(Nn)
    def put(at, name):
        v = B.load_voice(VN(name)); i = int(at * SR); voice[i:i + len(v)] += v[: Nn - i]
    def sfx(at, kind):
        s_ = B.sfx(kind); i = int(at * SR); fx[i:i + len(s_)] += s_[: Nn - i]
    for sc in TL:
        s0 = sc["start"]
        if sc["kind"] == "intro": put(s0 + 0.4, "intro"); sfx(s0, "impact")
        elif sc["kind"] == "level": put(s0 + 0.3, f"lv{sc['li']}"); sfx(s0, "impact" if sc["li"] == 3 else "whoosh")
        elif sc["kind"] == "puzzle":
            sfx(s0, "qstart"); put(s0 + 0.2, f"find{sc['n']}"); T = sc["T"]
            for j in range(3): sfx(s0 + T - 3 + j, "tick" if j < 2 else "tick2")
            put(s0 + T + 0.1, "reveal")
            for j in range(sc["n"]): sfx(s0 + T + 0.6 + j * 0.45, "pluck")
            sfx(s0 + T + 0.6 + sc["n"] * 0.45, "correct")
            if sc.get("mid"): sfx(s0 + 0.1, "pluck")
        else: put(s0 + 0.3, sc.get("endv", "outro")); sfx(s0, "whoosh")
    voice *= 0.9 / max(1e-6, np.abs(voice).max())
    drone, pad, pulse, hats, kick = B.music(Nn)
    mus = drone * 0.8 + pad * 2.4 + pulse * 0.8 + hats * 0.7 + kick * 0.35
    duck = B.smooth(np.clip(B.smooth((np.abs(voice) > 0.02).astype(np.float32), 0.3) * 3, 0, 1), 0.2)
    tt = np.arange(Nn) / SR; fade = np.clip(tt / 0.3, 0, 1) * np.clip((total - tt) / 1.0, 0, 1)
    m = voice + mus * (0.42 - 0.27 * duck) * 0.55 * fade + fx * 0.8; m = np.tanh(m * 1.1) / np.tanh(1.1)
    import soundfile as sf; sf.write(path, m.astype(np.float32), SR)

# ------------------------------------------------------------------ peças
@functools.lru_cache(maxsize=8)
def lvl_chip(li):
    name, col = SD.LEVELS[li][0], SD.LEVELS[li][1]; t_ = text_img(f"LEVEL {li+1}  •  {name}", F("anton", 46), fill=(14, 10, 4), shadow=False)
    im = rrect((t_.width + 70, t_.height + 26), (t_.height + 26) // 2, col + (255,)); im.alpha_composite(t_, (35, 13)); return im
@functools.lru_cache(None)
def gt(txt, size, white=False): return gold_text(txt, F("anton", size), top=(255, 255, 255) if white else GOLD_L, bot=(205, 205, 210) if white else GOLD_D)

def timer_bar(img, x0, x1, y, frac, h=26):
    d = ImageDraw.Draw(img); d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), h / 2, fill=(50, 44, 30))
    if frac > 0: d.rounded_rectangle((x0, y - h / 2, x0 + (x1 - x0) * frac, y + h / 2), h / 2, fill=GOLD if frac > 0.3 else (255, 100, 60))

def draw_puzzle(img, sc, tl, A_xy, B_xy, W_, H_, count_xy, timer_xy, bar):
    T = sc["T"]; key = sc["key"]
    a = scene(key, 0, W_, H_); b = scene(key, 1, W_, H_)
    p = eout(tl / 0.35); paste_c(img, a, A_xy[0], A_xy[1], alpha=p); paste_c(img, b, B_xy[0], B_xy[1], alpha=p)
    if tl < T:
        rem = T - tl; frac = rem / T
        if bar: timer_bar(img, *bar, frac)
        paste_c(img, B.timer(frac, max(1, math.ceil(rem)), max(0, 1 - (tl % 1) / 0.25), urgent=rem < 3), *timer_xy, scale=0.55)
    else:
        r = tl - T; up = min(sc["n"], int((r - 0.6) / 0.45) + 1) if r > 0.6 else 0
        circles(img, key, A_xy[0], A_xy[1], W_, H_, up, r - 0.6); circles(img, key, B_xy[0], B_xy[1], W_, H_, up, r - 0.6)
        paste_c(img, B.timer(1, 0, 0, done=True), *timer_xy, scale=0.5)
        if r < 0.2: img.alpha_composite(Image.new("RGBA", img.size, (255, 230, 160, int(60 * (1 - r / 0.2)))))
    fn = gt(f"FIND {sc['n']} DIFFERENCES", 64); paste_c(img, fn, *count_xy)

# ------------------------------------------------------------------ longo 16:9
W, H = 1920, 1080
TLL = None
def frame_long(t):
    global TLL
    if TLL is None: TLL = timeline_long()[0]
    img = B.background().copy(); B.particles(img, t, 0.4)
    sc = next((s for s in TLL if s["start"] <= t < s["start"] + s["dur"]), TLL[-1]); tl = t - sc["start"]
    if sc["kind"] == "intro":
        paste_c(img, gt("SPOT THE DIFFERENCE", 150), W / 2, 400, scale=eback(tl / 0.5))
        paste_c(img, gt("28 PUZZLES", 100, True), W / 2, 560, scale=eback((tl - 0.3) / 0.5))
        if tl > 1.2: paste_c(img, text_img("EASY  •  MEDIUM  •  HARD  •  IMPOSSIBLE", F("bebas", 60), fill=(220, 220, 220), spacing=4), W / 2, 690, alpha=ease((tl - 1.2) / 0.4))
        paste_c(img, emoji("magnifying_glass_tilted_left", 200), W / 2 + 600, 420 + 10 * math.sin(tl * 3), scale=eback((tl - 0.5) / 0.4) if tl > 0.5 else 0.01)
    elif sc["kind"] == "level":
        li = sc["li"]; name, col = SD.LEVELS[li][0], SD.LEVELS[li][1]
        paste_c(img, gt(f"LEVEL {li+1}", 170), W / 2, 400, scale=eback(tl / 0.4))
        paste_c(img, gold_text(name, F("anton", 150), top=tuple(min(255, c + 60) for c in col), bot=col), W / 2, 590, scale=eback((tl - 0.25) / 0.4))
        if tl > 0.8: paste_c(img, text_img(f"{SD.LEVELS[li][3]} DIFFERENCES PER PUZZLE", F("bebas", 60), fill=WHITE, spacing=4), W / 2, 740, alpha=ease((tl - 0.8) / 0.4))
    elif sc["kind"] == "puzzle":
        paste_c(img, B.small_logo(), 210, 66); paste_c(img, lvl_chip(sc["li"]), W / 2 - 330, 70)
        paste_c(img, gt(f"PUZZLE {sc['gi']+1}/28", 60), W - 220, 70)
        draw_puzzle(img, sc, tl, (490, 560), (1430, 560), 880, 580, (W / 2 + 200, 70), (W / 2, 975), (260, 1660, 1040))
    else:
        lg = B.logo(1.0); paste_c(img, lg, W / 2, 330, scale=0.9)
        paste_c(img, gt("HOW MANY DID YOU SOLVE?", 100), W / 2, 600, scale=eback(tl / 0.4))
        if tl > 1.0: paste_c(img, B.sub_btn(), W / 2, 800, scale=eback((tl - 1.0) / 0.4))
    return img.convert("RGB")

# ------------------------------------------------------------------ shorts 9:16
WS, HS = 1080, 1920
@functools.lru_cache(None)
def hook_img(txt):
    f = F("anton", 100); lines = wrap(txt, f, 980); ims = [gold_text(l, f) for l in lines]
    h = sum(i.height for i in ims) - 40 * (len(ims) - 1); out = Image.new("RGBA", (max(i.width for i in ims), h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((out.width - i.width) // 2, y)); y += i.height - 40
    return out
@functools.lru_cache(None)
def cta_pill(plat):
    yt = plat == "yt"; t_ = text_img("FOUND THEM? " + ("SUBSCRIBE!" if yt else "FOLLOW!"), F("anton", 66), fill=WHITE, shadow=False)
    e = emoji("bell" if yt else "point_right", 104); w_, h_ = t_.width + e.width + 90, 136
    im = rrect((w_, h_), h_ // 2, (215, 30, 40, 255) if yt else (40, 40, 48, 255), (255, 255, 255, 255), 4)
    im.alpha_composite(e, (30, 16)); im.alpha_composite(t_, (30 + e.width + 20, (h_ - t_.height) // 2))
    out = Image.new("RGBA", (w_ + 60, h_ + 60), (0, 0, 0, 0)); out.alpha_composite(glow_of(im, 18, (255, 80, 80) if yt else (255, 200, 90), 0.8), (30, 30)); out.alpha_composite(im, (30, 30)); return out
@functools.lru_cache(None)
def end_btn(plat, part):
    yt = plat == "yt"; t_ = text_img(("SUBSCRIBE" if yt else "FOLLOW") + (f" FOR PART {part}" if part <= 10 else " FOR MORE QUIZZES"), F("anton", 68), fill=WHITE if yt else (24, 14, 2), shadow=False)
    e = emoji("bell" if yt else "point_right", 120); w_, h_ = t_.width + e.width + 100, 150
    if yt: im = rrect((w_, h_), h_ // 2, (215, 30, 40, 255))
    else: im = grad(w_, h_, GOLD_L, GOLD_D).convert("RGBA"); im.putalpha(rrect((w_, h_), h_ // 2, (255, 255, 255, 255)).getchannel("A"))
    im.alpha_composite(e, (35, 15)); im.alpha_composite(t_, (35 + e.width + 25, (h_ - t_.height) // 2))
    out = Image.new("RGBA", (w_ + 60, h_ + 60), (0, 0, 0, 0)); out.alpha_composite(glow_of(im, 20, (255, 60, 60) if yt else (255, 190, 60), 0.9), (30, 30)); out.alpha_composite(im, (30, 30)); return out

def frame_short(k, t, TL):
    img = S.bg_v().copy(); S.particles(img, t, 0.4)
    sc = next((s for s in TL if s["start"] <= t < s["start"] + s["dur"]), TL[-1]); tl = t - sc["start"]
    if sc["kind"] == "puzzle":
        if sc.get("mid") and tl < sc["T"]: paste_c(img, cta_pill(PLAT), WS / 2, 175, scale=eback(tl / 0.35) * (1 + 0.04 * math.sin(tl * 7)))
        else: hi = hook_img(SD.SHORT_HOOKS[k]); paste_c(img, hi, WS / 2, 175)
        paste_c(img, lvl_chip(sc["li"]), WS / 2 - 200, 275); paste_c(img, text_img(f"PART {k+1}  •  {sc['n_in']+1}/3", F("anton", 52), fill=WHITE), WS / 2 + 250, 275)
        draw_puzzle(img, sc, tl, (WS / 2, 712), (WS / 2, 1338), 1000, 600, (WS / 2, 370), (WS / 2, 1760), None)
    else:
        paste_c(img, hook_img(SD.SHORT_HOOKS[k]), WS / 2, 230)
        paste_c(img, S.gold_text_cached_v("HOW MANY", 150), WS / 2, 720, scale=eback(tl / 0.3))
        paste_c(img, S.gold_text_cached_v("DID YOU FIND?", 150), WS / 2, 900, scale=eback((tl - 0.15) / 0.3))
        if tl > 0.5: paste_c(img, text_img("COMMENT YOUR SCORE!", F("anton", 80), fill=WHITE), WS / 2, 1090, alpha=ease((tl - 0.5) / 0.3))
        if tl > 0.9: paste_c(img, end_btn(PLAT, k + 2), WS / 2, 1290, scale=eback((tl - 0.9) / 0.3) * (1 + 0.04 * math.sin(tl * 6)))
    return img.convert("RGB")

# ------------------------------------------------------------------ render
def ff(path, w, h, wav):
    return subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"] +
                            (["-i", wav] if wav else []) + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p"] +
                            (["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"] if wav else []) +
                            ["-movflags", "+faststart", path], stdin=subprocess.PIPE)

def srt_long():
    TL, total = timeline_long(); out = []
    def fmt(x):
        ms = int(round(x * 1000)); h_, ms = divmod(ms, 3600000); m_, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000); return f"{h_:02d}:{m_:02d}:{s_:02d},{ms:03d}"
    for sc in TL:
        s0 = sc["start"]
        if sc["kind"] == "intro": items = [(SD.INTRO_V, s0 + 0.4, s0 + sc["dur"])]
        elif sc["kind"] == "level": items = [(SD.LEVEL_V[sc["li"]], s0 + 0.3, s0 + sc["dur"])]
        elif sc["kind"] == "puzzle": items = [(SD.FIND_V[sc["n"]], s0 + 0.2, s0 + 2.5), (SD.REVEAL_V, s0 + sc["T"] + 0.1, s0 + sc["dur"])]
        else: items = [(SD.OUTRO_V, s0 + 0.4, s0 + sc["dur"])]
        for txt, a, b in items: out.append(f"{len(out)+1}\n{fmt(a)} --> {fmt(b)}\n{txt}\n")
    return "\n".join(out)

if __name__ == "__main__":
    if "--frames" in sys.argv:
        i = sys.argv.index("--frames"); mode = sys.argv[i + 1]; ts = [float(x) for x in sys.argv[i + 2].split(",")]
        for x in ts:
            if mode == "L": frame_long(x).save(f"{OUT}/L_{x:06.1f}.png")
            else:
                k = int(sys.argv[i + 3]); PLAT = sys.argv[i + 4] if len(sys.argv) > i + 4 else "yt"
                TL, _ = timeline_short(k); frame_short(k, x, TL).save(f"{OUT}/S{k}{PLAT}_{x:05.1f}.png")
        sys.exit()
    if "--part" in sys.argv:
        i, n = int(sys.argv[-2]), int(sys.argv[-1]); TL, total = timeline_long(); NF = int(total * FPS)
        a, b = NF * i // n, NF * (i + 1) // n; p = ff(f"{OUT}/part{i}.mp4", W, H, None)
        for f in range(a, b): p.stdin.write(frame_long(f / FPS).tobytes())
        p.stdin.close(); p.wait(); sys.exit()
    if "--short" in sys.argv:
        i = sys.argv.index("--short"); k = int(sys.argv[i + 1]); PLAT = sys.argv[i + 2]
        TL, total = timeline_short(k); audio(TL, total, f"{OUT}/s{k}_{PLAT}.wav")
        p = ff(f"{OUT}/{LOTE}_short{k+1}_{PLAT}.mp4", WS, HS, f"{OUT}/s{k}_{PLAT}.wav")
        for f in range(int(total * FPS)): p.stdin.write(frame_short(k, f / FPS, TL).tobytes())
        p.stdin.close(); p.wait(); print("short", k + 1, PLAT, round(total, 1), flush=True); sys.exit()
    ensure_voice()
    TL, total = timeline_long(); print("longo", round(total, 1), "s", flush=True)
    open(f"{OUT}/{LOTE}.srt", "w").write(srt_long()); audio(TL, total, f"{OUT}/long.wav")
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, __file__, LOTE, "--part", str(i), "4"]), range(4)))
    open(f"{OUT}/parts.txt", "w").write("".join(f"file 'part{i}.mp4'\n" for i in range(4)))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/parts.txt", "-i", f"{OUT}/long.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{OUT}/{LOTE}.mp4"], check=True)
    print("LONGO OK", flush=True)
    jobs = [(k, p_) for k in range(10) for p_ in ("yt", "soc")]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: subprocess.run([sys.executable, __file__, LOTE, "--short", str(j[0]), j[1]]), jobs))
    print("TUDO OK", flush=True)
