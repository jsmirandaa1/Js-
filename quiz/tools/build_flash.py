"""GUESS IN 0.1 SECONDS (flash01) e FUNNY RIDDLES (riddles01).
flash: longo 16:9 (100 rodadas, 4 níveis) + 10 shorts _yt/_soc.   riddle: 10 shorts _yt/_soc (4 charadas cada).
Uso: python3 build_flash.py <lote> [--frames L|S t1,t2 [k plat]]
"""
import os, sys, math, json, random, subprocess, importlib, functools
os.environ["BR_VID"] = "03"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build_brainrush01 as B
import build_brainrush01_shorts as S
from brgfx import *

LOTE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "flash01"
D = importlib.import_module(f"{LOTE}_data"); MODE = D.MODE
FPS, SR = 30, B.SR
OUT = f"/tmp/claude-0/{LOTE}"; os.makedirs(OUT, exist_ok=True)
VN = lambda k: f"{LOTE}_{k}"
NUMW = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
PLAT = "yt"

@functools.lru_cache(maxsize=512)
def emo(name, size): return Image.open(A + f"e_{name.lower().replace(' ', '_')}_3d.png").convert("RGBA").resize((size, size), Image.LANCZOS)

# ------------------------------------------------------------------ rodadas
ALL = [(g, e, n) for g, items in getattr(D, "GROUPS", {}).items() for e, n in items]
def flash_round(seed, li):
    r = random.Random(seed); g, e, n = r.choice(ALL)
    same = [x for x in ALL if x[0] == g and x[1] != e]; other = [x for x in ALL if x[0] != g]
    k = D.LEVELS[li][2]; wrong = r.sample(same, min(k, len(same))) + r.sample(other, 3 - min(k, len(same)))
    opts = [(e, n)] + [(x[1], x[2]) for x in wrong]; r.shuffle(opts)
    small = D.LEVELS[li][3]
    pos = (r.uniform(-0.28, 0.28), r.uniform(-0.25, 0.25)) if small else (0, 0)
    return dict(kind="flash", li=li, e=e, name=n, opts=opts, ok=[o[0] for o in opts].index(e), small=small, pos=pos)

def riddle_round(i, seed):
    q, ok, wr, ems = D.R[i]; r = random.Random(seed)
    opts = [(ems[0], ok)] + [(ems[j + 1], wr[j]) for j in range(2)]; r.shuffle(opts)
    return dict(kind="riddle", i=i, q=q, ans=ok, opts=opts, ok=[o[1] for o in opts].index(ok))

# tempos de uma rodada flash
LOOP = getattr(D, "LOOP", False)
T_READY, T_FL, T_PICK, T_SLOW, T_REV = (0.3, D.FLASH, 2.5, 0.85, 1.4) if LOOP else (1.4, D.FLASH if MODE == "flash" else 0, 3.0, 0.9, 2.1)
def flash_dur(): return T_READY + 0.3 + T_PICK + T_SLOW + T_REV

# ------------------------------------------------------------------ voz
def ensure_voice():
    want = {}
    if MODE == "flash":
        want[VN("intro")] = D.INTRO_V; want[VN("outro")] = D.OUTRO_V; want[VN("which")] = "Which one was it?"; want[VN("slow")] = "Slow motion!"
        for i, v in enumerate(D.LEVEL_V): want[VN(f"lv{i}")] = v
        for g, e, n in ALL: want[VN(f"n_{e}")] = n + "!"
    else:
        for i, q in enumerate(D.R): want[VN(f"q{i}")] = q[0]; want[VN(f"a{i}")] = q[1] + "!"
    for k in range(10):
        nx = f"part {NUMW[k + 1]}" if k < 9 else "more"
        want[VN(f"end_yt{k}")] = f"How many did you get? Subscribe for {nx}!"; want[VN(f"end_soc{k}")] = f"How many did you get? Follow for {nx}!"
    todo = {k: v for k, v in want.items() if k not in B.META or B.META[k]["text"] != v}
    if not todo: return
    import soundfile as sf
    from kokoro_onnx import Kokoro
    kk = Kokoro("/tmp/claude-0/kokoro/model.onnx", "/tmp/claude-0/kokoro/voices.npz")
    for name, text in todo.items():
        a, sr = kk.create(text, voice="am_michael", speed=1.08, lang="en-us")
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(nz[0] - 300, 0): nz[-1] + 1500]
        sf.write(f"{B.VOZ}/{name}.wav", a, sr); B.META[name] = {"dur": len(a) / sr, "text": text, "words": []}
    json.dump(B.META, open(f"{B.VOZ}/meta.json", "w"), indent=1); print("voz ok", len(todo), flush=True)
dur = lambda k: B.META[VN(k)]["dur"]

# ------------------------------------------------------------------ linhas do tempo
def rdur(rd):
    if rd["kind"] == "flash": return flash_dur()
    return 0.3 + dur(f"q{rd['i']}") + 0.3 + D.RIDDLE_T + 0.2 + dur(f"a{rd['i']}") + 1.4

def timeline_long():
    TL = []; t = 0.0
    d = dur("intro"); TL.append(dict(kind="intro", start=t, dur=0.4 + d + 0.8)); t += TL[-1]["dur"]; gi = 0
    for li in range(4):
        d = dur(f"lv{li}"); TL.append(dict(kind="level", li=li, start=t, dur=0.3 + d + 1.3)); t += TL[-1]["dur"]
        for j in range(D.PER_LEVEL):
            rd = flash_round(1000 + gi * 13, li); rd.update(start=t, dur=rdur(rd), gi=gi); TL.append(rd); t += rd["dur"]; gi += 1
    d = dur("outro"); TL.append(dict(kind="outro", start=t, dur=0.4 + d + 2.5)); t += TL[-1]["dur"]
    return TL, t

def timeline_short(k):
    TL = []; t = 0.0
    rounds = [flash_round(getattr(D, "SEED_BASE", 7000) + k * 101 + j * 7, li) for j, li in enumerate(D.SHORT_LEVELS)] if MODE == "flash" else [riddle_round(k * 4 + j, 900 + k * 4 + j) for j in range(4)]
    for j, rd in enumerate(rounds):
        rd.update(start=t, dur=rdur(rd), n_in=j, n_tot=len(rounds), mid=(j == len(rounds) // 2)); TL.append(rd); t += rd["dur"]
    if LOOP: return TL, t
    ev = f"end_{PLAT}{k}"; d = dur(ev); TL.append(dict(kind="outro", start=t, dur=0.2 + d + 1.6, endv=ev)); t += TL[-1]["dur"]
    return TL, t

# ------------------------------------------------------------------ áudio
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
        elif sc["kind"] == "flash":
            if not LOOP:
                for j in range(3): sfx(s0 + 0.2 + j * 0.4, "tick")
            sfx(s0 + T_READY, "whoosh"); put(s0 + T_READY + 0.35, "which")
            for j in range(3): sfx(s0 + T_READY + 0.3 + j, "tick2" if j == 2 else "tick")
            t2 = s0 + T_READY + 0.3 + T_PICK
            if not LOOP: put(t2, "slow")
            sfx(t2 + 0.2, "whoosh")
            t3 = t2 + T_SLOW; sfx(t3, "correct"); put(t3 + 0.15, f"n_{sc['e']}")
        elif sc["kind"] == "riddle":
            put(s0 + 0.3, f"q{sc['i']}"); t1 = s0 + 0.3 + dur(f"q{sc['i']}") + 0.3
            for j in range(int(D.RIDDLE_T)): sfx(t1 + j, "tick2" if j >= D.RIDDLE_T - 3 else "tick")
            t2 = t1 + D.RIDDLE_T; sfx(t2, "correct"); put(t2 + 0.2, f"a{sc['i']}")
        else: put(s0 + 0.3, sc.get("endv", "outro")); sfx(s0, "whoosh")
        if sc.get("mid"): sfx(s0 + 0.1, "pluck")
    voice *= 0.9 / max(1e-6, np.abs(voice).max())
    drone, pad, pulse, hats, kick = B.music(Nn)
    mus = drone * 0.8 + pad * 2.4 + pulse * 0.8 + hats * 0.7 + kick * 0.35
    duck = B.smooth(np.clip(B.smooth((np.abs(voice) > 0.02).astype(np.float32), 0.3) * 3, 0, 1), 0.2)
    tt = np.arange(Nn) / SR; fade = np.ones(Nn) if LOOP else np.clip(tt / 0.3, 0, 1) * np.clip((total - tt) / 1.0, 0, 1)
    m = voice + mus * (0.42 - 0.27 * duck) * 0.55 * fade + fx * 0.8; m = np.tanh(m * 1.1) / np.tanh(1.1)
    import soundfile as sf; sf.write(path, m.astype(np.float32), SR)

# ------------------------------------------------------------------ peças
@functools.lru_cache(None)
def gt(txt, size, white=False): return gold_text(txt, F("anton", size), top=(255, 255, 255) if white else GOLD_L, bot=(205, 205, 210) if white else GOLD_D)
@functools.lru_cache(maxsize=8)
def lvl_chip(li):
    name, col = D.LEVELS[li][0], D.LEVELS[li][1]; t_ = text_img(f"LEVEL {li+1}  •  {name}", F("anton", 46), fill=(14, 10, 4), shadow=False)
    im = rrect((t_.width + 70, t_.height + 26), (t_.height + 26) // 2, col + (255,)); im.alpha_composite(t_, (35, 13)); return im

@functools.lru_cache(maxsize=512)
def opt_img(letter, text, emo_name, state, w_, h_):
    if state == "ok":
        im = grad(w_, h_, GOLD_L, GOLD_D).convert("RGBA"); im.putalpha(rrect((w_, h_), 26, (255, 255, 255, 255)).getchannel("A")); tc = (24, 14, 2)
    else: im = rrect((w_, h_), 26, (22, 20, 26, 245), GOLD + (255,), 3); tc = WHITE
    d = ImageDraw.Draw(im); r = h_ * 0.32; cx, cy = 18 + r, h_ / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 14, 2) if state == "ok" else GOLD)
    d.text((cx, cy + 2), letter, font=F("anton", int(r * 1.3)), anchor="mm", fill=GOLD_L if state == "ok" else (16, 12, 4))
    x0 = int(cx + r + 18); x1 = w_ - (h_ if emo_name else 18)
    fs = int(h_ * 0.38); f = F("mont", fs); lines = wrap(text, f, x1 - x0)
    while (len(lines) > 2 or (len(lines) == 2 and fs * 2.3 > h_)) and fs > 22: fs -= 2; f = F("mont", fs); lines = wrap(text, f, x1 - x0)
    lh = int(fs * 1.15); y0 = h_ / 2 - lh * (len(lines) - 1) / 2
    for j, l in enumerate(lines): d.text((x0, y0 + j * lh), l, font=f, anchor="lm", fill=tc)
    if emo_name: im.alpha_composite(emo(emo_name, int(h_ * 0.78)), (w_ - int(h_ * 0.89), int(h_ * 0.11)))
    return im

@functools.lru_cache(maxsize=64)
def noise_frame(seed, w_, h_):
    rng = np.random.default_rng(seed); n = rng.integers(0, 255, (h_ // 6, w_ // 6), dtype=np.uint8)
    im = Image.fromarray(n).resize((w_, h_), Image.NEAREST).convert("RGB"); g = np.asarray(im).astype(np.float32) * np.array([1.0, 0.85, 0.5]) * 0.55
    return Image.fromarray(g.astype(np.uint8)).convert("RGBA")

def stage_box(w_, h_):
    return rrect((w_, h_), 34, (12, 11, 16, 255), GOLD + (255,), 5)

def draw_flash(img, sc, tl, cx, cy, w_, h_, opt_xy, opt_wh, timer_xy, tscale, big_label_y):
    st = stage_box(w_, h_); inner = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
    size = int(min(w_, h_) * (0.42 if sc["small"] else 0.78)); ox, oy = sc["pos"][0] * w_, sc["pos"][1] * h_
    t1 = T_READY; t2 = t1 + 0.3 + T_PICK; t3 = t2 + T_SLOW
    show_img = False; noise = False; label = None
    if LOOP and tl < t1: noise = True
    elif tl < t1 - 0.1:
        n = 3 - int(tl / (T_READY / 3 - 0.01)); label = str(max(1, n))
    elif tl < t1: noise = True
    elif tl < t1 + T_FL: show_img = True
    elif tl < t1 + 0.3: noise = True
    elif tl < t2: label = "?"
    elif tl < t2 + 0.15: noise = True
    elif tl < t2 + 0.15 + 0.5: show_img = True
    elif tl < t3: noise = True
    else: show_img = True
    if noise: inner.alpha_composite(noise_frame(int(tl * 30) % 8, w_, h_))
    if show_img: paste_c(inner, emo(sc["e"], size), w_ / 2 + ox, h_ / 2 + oy)
    m = rrect((w_, h_), 34, (255, 255, 255, 255)).getchannel("A"); inner.putalpha(Image.fromarray(np.minimum(np.asarray(inner.getchannel("A")), np.asarray(m))))
    st.alpha_composite(inner); paste_c(img, st, cx, cy)
    if label:
        paste_c(img, gt(label, 260 if label != "?" else 280), cx, cy, scale=1 + 0.15 * max(0, 1 - (tl % (T_READY / 3)) / 0.2) if label != "?" else 1 + 0.05 * math.sin(tl * 6))
    if t2 <= tl < t3: paste_c(img, B.pill("SLOW MOTION", 40), cx, cy - h_ / 2 + 50)
    if t1 + 0.3 <= tl < t2: paste_c(img, gt("WHICH ONE WAS IT?", 64), cx, big_label_y)
    # timer
    if t1 + 0.3 <= tl < t2: e = tl - t1 - 0.3; paste_c(img, B.timer(1 - e / T_PICK, 3 - int(e), max(0, 1 - (e % 1) / 0.25), urgent=e > 2), *timer_xy, scale=tscale)
    elif tl >= t3: paste_c(img, B.timer(1, 0, 0, done=True), *timer_xy, scale=tscale)
    # opções
    for j, (e, n) in enumerate(sc["opts"]):
        x, y = opt_xy(j); state = "ok" if tl >= t3 and j == sc["ok"] else "n"
        a = 1.0 if tl < t3 or j == sc["ok"] else 0.3
        paste_c(img, opt_img("ABCD"[j], n, None, state, *opt_wh), x, y, alpha=a, scale=1 + (0.06 * math.sin(min(1, (tl - t3) / 0.4) * math.pi) if state == "ok" else 0))
    if t3 <= tl < t3 + 0.2: img.alpha_composite(Image.new("RGBA", img.size, (255, 230, 160, int(60 * (1 - (tl - t3) / 0.2)))))

@functools.lru_cache(maxsize=64)
def q_box(txt, w_):
    f = F("anton", 78); lines = wrap(txt.upper(), f, w_ - 80)
    if len(lines) > 3: f = F("anton", 64); lines = wrap(txt.upper(), f, w_ - 80)
    lh = int(f.size * 1.12); h = lh * len(lines) + 70
    im = rrect((w_, h), 34, (16, 14, 10, 240), GOLD + (255,), 5); d = ImageDraw.Draw(im); asc, _ = f.getmetrics()
    for k, l in enumerate(lines): d.text((w_ / 2, 35 + asc + k * lh), l, font=f, anchor="ms", fill=WHITE)
    return im

def draw_riddle(img, sc, tl, W_):
    qd = dur(f"q{sc['i']}"); t1 = 0.3 + qd + 0.3; t2 = t1 + D.RIDDLE_T
    qb = q_box(sc["q"], 980); paste_c(img, qb, W_ / 2, 470 + qb.height / 2, scale=0.94 + 0.06 * eout(tl / 0.3))
    paste_c(img, emoji("thinking_face", 130), W_ - 120, 470 + 10 * math.sin(tl * 3), scale=0.8)
    y0 = 470 + qb.height + 120
    for j, (e, txt) in enumerate(sc["opts"]):
        p = eout((tl - 0.3 - j * 0.15) / 0.3)
        if p <= 0: continue
        state = "ok" if tl >= t2 and j == sc["ok"] else "n"; a = p if tl < t2 or j == sc["ok"] else 0.3
        paste_c(img, opt_img("ABC"[j], txt, e, state, 960, 165), W_ / 2, y0 + j * 190, alpha=a,
                scale=1 + (0.06 * math.sin(min(1, (tl - t2) / 0.4) * math.pi) if state == "ok" else 0))
    by = y0 + 3 * 190 - 30; d = ImageDraw.Draw(img); x0, x1 = 80, W_ - 80
    if t1 <= tl < t2:
        frac = 1 - (tl - t1) / D.RIDDLE_T; d.rounded_rectangle((x0, by - 16, x1, by + 16), 16, fill=(50, 44, 30))
        d.rounded_rectangle((x0, by - 16, x0 + (x1 - x0) * frac, by + 16), 16, fill=GOLD if frac > 0.33 else (255, 100, 60))
        d.text((x1, by - 48), f"{math.ceil(t2 - tl)}s", font=F("anton", 48), anchor="rm", fill=WHITE)
    if t2 <= tl < t2 + 0.2: img.alpha_composite(Image.new("RGBA", img.size, (255, 230, 160, int(60 * (1 - (tl - t2) / 0.2)))))
    if tl >= t2 + 0.2: paste_c(img, emoji("face_with_tears_of_joy", 150) if os.path.exists(A + "e_face_with_tears_of_joy_3d.png") else emoji("grinning_face", 150), 120, 470 + 10 * math.sin(tl * 4), scale=eback((tl - t2 - 0.2) / 0.3))

# ------------------------------------------------------------------ CTAs (iguais às outras séries)
@functools.lru_cache(None)
def hook_img(txt):
    f = F("anton", 100); lines = wrap(txt, f, 980); ims = [gold_text(l, f) for l in lines]
    h = sum(i.height for i in ims) - 40 * (len(ims) - 1); out = Image.new("RGBA", (max(i.width for i in ims), h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((out.width - i.width) // 2, y)); y += i.height - 40
    return out
@functools.lru_cache(None)
def mini_cta(plat):
    yt = plat == "yt"; t_ = text_img("SUBSCRIBE FOR MORE" if yt else "FOLLOW FOR MORE", F("anton", 46), fill=WHITE, shadow=False)
    e = emoji("bell" if yt else "point_right", 70); w_, h_ = t_.width + e.width + 70, 92
    im = rrect((w_, h_), h_ // 2, (215, 30, 40, 235) if yt else (40, 40, 48, 235), (255, 255, 255, 255), 3)
    im.alpha_composite(e, (22, 11)); im.alpha_composite(t_, (22 + e.width + 14, (h_ - t_.height) // 2)); return im

@functools.lru_cache(None)
def cta_pill(plat):
    yt = plat == "yt"; t_ = text_img("STILL PERFECT? " + ("SUBSCRIBE!" if yt else "FOLLOW!"), F("anton", 66), fill=WHITE, shadow=False)
    e = emoji("bell" if yt else "point_right", 104); w_, h_ = t_.width + e.width + 90, 136
    im = rrect((w_, h_), h_ // 2, (215, 30, 40, 255) if yt else (40, 40, 48, 255), (255, 255, 255, 255), 4)
    im.alpha_composite(e, (30, 16)); im.alpha_composite(t_, (30 + e.width + 20, (h_ - t_.height) // 2))
    out = Image.new("RGBA", (w_ + 60, h_ + 60), (0, 0, 0, 0)); out.alpha_composite(glow_of(im, 18, (255, 80, 80) if yt else (255, 200, 90), 0.8), (30, 30)); out.alpha_composite(im, (30, 30)); return out
@functools.lru_cache(None)
def end_btn(plat, part):
    yt = plat == "yt"; t_ = text_img(("SUBSCRIBE" if yt else "FOLLOW") + (f" FOR PART {part}" if part <= 10 else " FOR MORE"), F("anton", 68), fill=WHITE if yt else (24, 14, 2), shadow=False)
    e = emoji("bell" if yt else "point_right", 120); w_, h_ = t_.width + e.width + 100, 150
    if yt: im = rrect((w_, h_), h_ // 2, (215, 30, 40, 255))
    else: im = grad(w_, h_, GOLD_L, GOLD_D).convert("RGBA"); im.putalpha(rrect((w_, h_), h_ // 2, (255, 255, 255, 255)).getchannel("A"))
    im.alpha_composite(e, (35, 15)); im.alpha_composite(t_, (35 + e.width + 25, (h_ - t_.height) // 2))
    out = Image.new("RGBA", (w_ + 60, h_ + 60), (0, 0, 0, 0)); out.alpha_composite(glow_of(im, 20, (255, 60, 60) if yt else (255, 190, 60), 0.9), (30, 30)); out.alpha_composite(im, (30, 30)); return out

# ------------------------------------------------------------------ quadros
W, H = 1920, 1080
TLL = None
def frame_long(t):
    global TLL
    if TLL is None: TLL = timeline_long()[0]
    img = B.background().copy(); B.particles(img, t, 0.4)
    sc = next((s for s in TLL if s["start"] <= t < s["start"] + s["dur"]), TLL[-1]); tl = t - sc["start"]
    if sc["kind"] == "intro":
        paste_c(img, gt(D.TITLE1, 150), W / 2, 400, scale=eback(tl / 0.5)); paste_c(img, gt(D.TITLE2, 100, True), W / 2, 560, scale=eback((tl - 0.3) / 0.5))
        if tl > 1.2: paste_c(img, text_img("EASY  •  MEDIUM  •  HARD  •  IMPOSSIBLE", F("bebas", 60), fill=(220, 220, 220), spacing=4), W / 2, 690, alpha=ease((tl - 1.2) / 0.4))
        paste_c(img, emoji("eyes", 200), W / 2, 830, scale=eback((tl - 0.6) / 0.4) if tl > 0.6 else 0.01)
    elif sc["kind"] == "level":
        li = sc["li"]; name, col = D.LEVELS[li][0], D.LEVELS[li][1]
        paste_c(img, gt(f"LEVEL {li+1}", 170), W / 2, 380, scale=eback(tl / 0.4))
        paste_c(img, gold_text(name, F("anton", 150), top=tuple(min(255, c + 60) for c in col), bot=col), W / 2, 570, scale=eback((tl - 0.25) / 0.4))
        if D.CHECKPOINTS[li] and tl > 1.0: paste_c(img, B.pill(D.CHECKPOINTS[li], 44), W / 2, 800, scale=eback((tl - 1.0) / 0.4))
    elif sc["kind"] == "flash":
        paste_c(img, B.small_logo(), 210, 66); paste_c(img, lvl_chip(sc["li"]), W / 2 - 250, 70); paste_c(img, gt(f"{sc['gi']+1}/100", 64), W - 170, 70)
        draw_flash(img, sc, tl, 640, 560, 940, 780, lambda j: (1470, 300 + j * 175), (720, 145), (1470, 960), 0.55, 980)
    else:
        lg = B.logo(1.0); paste_c(img, lg, W / 2, 230, scale=0.8)
        for k, (rg, nm) in enumerate(D.BANDS):
            if tl > 0.4 + k * 0.35: paste_c(img, B.band_img(rg, nm, k == len(D.BANDS) - 1), W / 2, 420 + k * 120, scale=eout((tl - 0.4 - k * 0.35) / 0.3))
        if tl > 2.5: paste_c(img, B.sub_btn(), W / 2, 1010, scale=eback((tl - 2.5) / 0.4))
    return img.convert("RGB")

WS, HS = 1080, 1920
def frame_short(k, t, TL):
    img = S.bg_v().copy(); S.particles(img, t, 0.4)
    sc = next((s for s in TL if s["start"] <= t < s["start"] + s["dur"]), TL[-1]); tl = t - sc["start"]
    if sc["kind"] in ("flash", "riddle"):
        if LOOP: paste_c(img, mini_cta(PLAT), WS / 2, 1790, scale=1 + 0.03 * math.sin(t * 5))
        if not LOOP and sc.get("mid") and tl < 3.0: paste_c(img, cta_pill(PLAT), WS / 2, 190, scale=eback(tl / 0.35) * (1 + 0.04 * math.sin(tl * 7)))
        else: hi = hook_img(D.SHORT_HOOKS[k]); paste_c(img, hi, WS / 2, 190)
        if sc["kind"] == "flash":
            paste_c(img, lvl_chip(sc["li"]), WS / 2 - 190, 330); paste_c(img, text_img(f"PART {k+1}  •  {sc['n_in']+1}/{sc['n_tot']}", F("anton", 52), fill=WHITE), WS / 2 + 240, 330)
            draw_flash(img, sc, tl, WS / 2, 760, 980, 700, lambda j: (WS / 2 + (-250 if j % 2 == 0 else 250), 1260 + (j // 2) * 160), (480, 135), (WS / 2, 1620), 0.6, 1140)
        else:
            paste_c(img, text_img(f"PART {k+1}  •  RIDDLE {sc['n_in']+1}/{sc['n_tot']}", F("anton", 56), fill=WHITE), WS / 2, 340)
            draw_riddle(img, sc, tl, WS)
    else:
        paste_c(img, hook_img(D.SHORT_HOOKS[k]), WS / 2, 230)
        paste_c(img, S.gold_text_cached_v("HOW MANY", 150), WS / 2, 720, scale=eback(tl / 0.3))
        paste_c(img, S.gold_text_cached_v("DID YOU GET?", 150), WS / 2, 900, scale=eback((tl - 0.15) / 0.3))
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
        if sc["kind"] == "intro": it = [(D.INTRO_V, s0 + 0.4, s0 + sc["dur"])]
        elif sc["kind"] == "level": it = [(D.LEVEL_V[sc["li"]], s0 + 0.3, s0 + sc["dur"])]
        elif sc["kind"] == "flash":
            t2 = s0 + T_READY + 0.3 + T_PICK; it = [("Which one was it?", s0 + T_READY + 0.35, t2), ("Slow motion!", t2, t2 + T_SLOW), (sc["name"] + "!", t2 + T_SLOW + 0.15, s0 + sc["dur"])]
        else: it = [(D.OUTRO_V, s0 + 0.4, s0 + sc["dur"])]
        for txt, a, b in it: out.append(f"{len(out)+1}\n{fmt(a)} --> {fmt(b)}\n{txt}\n")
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
    from concurrent.futures import ThreadPoolExecutor
    if MODE == "flash" and not LOOP:
        TL, total = timeline_long(); print("longo", round(total, 1), "s", flush=True)
        open(f"{OUT}/{LOTE}.srt", "w").write(srt_long()); audio(TL, total, f"{OUT}/long.wav")
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, __file__, LOTE, "--part", str(i), "4"]), range(4)))
        open(f"{OUT}/parts.txt", "w").write("".join(f"file 'part{i}.mp4'\n" for i in range(4)))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/parts.txt", "-i", f"{OUT}/long.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{OUT}/{LOTE}.mp4"], check=True)
        print("LONGO OK", flush=True)
    jobs = [(k, p_) for k in range(10) for p_ in ("yt", "soc")]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: subprocess.run([sys.executable, __file__, LOTE, "--short", str(j[0]), j[1]]), jobs))
    print("TUDO OK", flush=True)
