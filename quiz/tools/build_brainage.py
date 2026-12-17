"""HOW OLD IS YOUR BRAIN? — vídeo longo 16:9 (8 rodadas × 6 desafios = 48 pts → idade do cérebro) + 8 shorts LOOP (1 por tipo) _yt/_soc.
Uso: python3 build_brainage.py [lote] [--frames L|S t1,t2 [k plat]]
"""
import os, sys, math, json, random, subprocess, importlib, functools
os.environ["BR_VID"] = "03"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build_brainrush01 as B
import build_brainrush01_shorts as S
_argv = sys.argv; sys.argv = [sys.argv[0], "flash01"]
import build_flash as BF
sys.argv = _argv
from brgfx import *

LOTE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "brainage01"
D = importlib.import_module(f"{LOTE}_data")
FPS, SR = 30, B.SR
OUT = f"/tmp/claude-0/{LOTE}"; os.makedirs(OUT, exist_ok=True)
VN = lambda k: f"{LOTE}_{k}"
PLAT = "yt"
emo = BF.emo
SEED = getattr(D, "SEED", 0)
ALL = [(g, e, n) for g, items in D.GROUPS.items() for e, n in items]
NAME = lambda e: D.MEM_NAMES.get(e, e)

def plural(e): n = NAME(e).upper(); return n if n.endswith("H") else n + "S"

# ------------------------------------------------------------------ geração dos desafios
def gen(kind, lvl, seed):
    """lvl 0..2 (fácil→difícil). Retorna dict com prompt, opts [(emoji|None, texto)], ok, say, e dados p/ desenhar."""
    r = random.Random(seed)
    if kind == "boss": kind = r.choice(["flash", "stroop", "memory", "math", "odd", "pattern", "count"]); lvl = 2
    if kind == "flash":
        g, e, n = r.choice(ALL); same = [x for x in ALL if x[0] == g and x[1] != e]; other = [x for x in ALL if x[0] != g]
        k = [0, 2, 3][lvl]; wrong = r.sample(same, min(k, len(same))) + r.sample(other, 3 - min(k, len(same)))
        opts = [(e, n)] + [(x[1], x[2]) for x in wrong]; r.shuffle(opts)
        return dict(kind="flash", lvl=lvl, prompt="WHICH ONE WAS IT?", e=e, small=lvl == 2, pos=(r.uniform(-.25, .25), r.uniform(-.2, .2)) if lvl == 2 else (0, 0),
                    opts=[(None, o[1]) for o in opts], ok=[o[0] for o in opts].index(e), say=n, T=3.5)
    if kind == "stroop":
        cs = r.sample(D.COLORS, 4); word, ink = cs[0], cs[1]
        opts = [(None, c[0]) for c in cs]; r.shuffle(opts)
        return dict(kind="stroop", lvl=lvl, prompt="WHAT COLOR IS THE WORD?", word=word, ink=ink, opts=opts, ok=[o[1] for o in opts].index(ink[0]),
                    say=ink[0].title(), T=[3.2, 2.8, 2.4][lvl], mislead=lvl >= 1)
    if kind == "memory":
        n = [6, 6, 8][lvl]; items = r.sample(D.MEM_POOL, n + 3); grid, extra = items[:n], items[n:]
        miss = r.randrange(n); opts = [(grid[miss], NAME(grid[miss]))] + [(x, NAME(x)) for x in extra]; r.shuffle(opts)
        return dict(kind="memory", lvl=lvl, prompt="WHICH ONE IS MISSING?", grid=grid, miss=miss, opts=opts, ok=[o[0] for o in opts].index(grid[miss]),
                    say=NAME(grid[miss]), M=[4.0, 3.5, 3.5][lvl], T=4.5)
    if kind == "math":
        while True:
            a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 12)
            ex, v = [(f"{a} + {b} × {c}", a + b * c), (f"{a} × {b} − {c}", a * b - c), (f"({a} + {b}) × {c}", (a + b) * c)][lvl] if lvl < 2 else \
                r.choice([(f"{a} × {b} + {c} × 2", a * b + c * 2), (f"{a * b} ÷ {b} + {c}", a + c), (f"({a} + {c}) × {b} − {a}", (a + c) * b - a)])
            if v > 0: break
        if lvl == 0: ex, v = f"{a} + {b} × {c}", a + b * c
        wr = set()
        trap = (a + b) * c if lvl == 0 else v + r.choice([-2, 2, 10])
        for w in [trap, v + r.choice([1, -1, 3]), v + r.choice([4, -4, 6, 5])]:
            if w != v and w > 0: wr.add(w)
        while len(wr) < 3: wr.add(v + r.randint(2, 9))
        opts = [(None, str(v))] + [(None, str(w)) for w in list(wr)[:3]]; r.shuffle(opts)
        return dict(kind="math", lvl=lvl, prompt="SOLVE IT!", expr=ex, opts=opts, ok=[o[1] for o in opts].index(str(v)), say=str(v), T=[5.5, 6.0, 6.5][lvl])
    if kind == "odd":
        base, odd = r.choice(D.ODD_PAIRS[lvl])
        if r.random() < 0.5: base, odd = odd, base
        box = r.randrange(4); cell = r.randrange([9, 9, 16][lvl])
        return dict(kind="odd", lvl=lvl, prompt="WHICH BOX IS DIFFERENT?", base=base, odd=odd, box=box, cell=cell, g=[3, 3, 4][lvl],
                    opts=[(None, f"BOX {L}") for L in "ABCD"], ok=box, say=f"Box {'ABCD'[box]}", T=[5.0, 5.0, 6.0][lvl])
    if kind == "pattern":
        a = r.randint(1, 6); d_ = r.randint(2, 7)
        seqs = [[a + d_ * i for i in range(5)], [a * 2 ** i for i in range(5)], [(i + a) ** 2 for i in range(5)]]
        if lvl == 2:
            f = [1, 1]; [f.append(f[-1] + f[-2]) for _ in range(5)]; s0 = r.randint(1, 3)
            seqs = [[x * s0 for x in f[2:7]], [a + i * (i + 1) for i in range(5)], [a + d_ * i if i % 2 == 0 else a + d_ * i + 10 for i in range(5)]]
        seq = r.choice(seqs[:2] if lvl == 0 else seqs); v = seq[-1]
        wr = {v + 1, v - 2 if v > 3 else v + 3, v + seq[-2] - seq[-3] if lvl else v + 2} - {v}
        while len(wr) < 3: wr.add(v + r.randint(3, 9))
        opts = [(None, str(v))] + [(None, str(w)) for w in list(wr)[:3]]; r.shuffle(opts)
        return dict(kind="pattern", lvl=lvl, prompt="WHAT COMES NEXT?", seq=seq[:-1], opts=opts, ok=[o[1] for o in opts].index(str(v)), say=str(v), T=[5.5, 6.0, 6.5][lvl])
    if kind == "count":
        tgt, dis = r.choice(D.COUNT_SETS); n = r.randint([4, 5, 6][lvl], [6, 8, 10][lvl]); m = [4, 8, 12][lvl]
        pts = []; tries = 0
        while len(pts) < n + m and tries < 3000:
            tries += 1; x, y = r.uniform(0.08, 0.92), r.uniform(0.1, 0.9)
            if all(math.hypot(x - p[0], (y - p[1]) * 0.7) > 0.13 for p in pts): pts.append((x, y))
        items = [(tgt, p) for p in pts[:n]] + [(r.choice(dis), p) for p in pts[n:n + m]]
        wr = {n + 1, n - 1, n + 2} if n > 1 else {n + 1, n + 2, n + 3}
        opts = [(None, str(n))] + [(None, str(w)) for w in wr]; r.shuffle(opts)
        return dict(kind="count", lvl=lvl, prompt=f"HOW MANY {plural(tgt)}?", tgt=tgt, items=items,
                    opts=opts, ok=[o[1] for o in opts].index(str(n)), say=str(n), M=[3.0, 2.6, 2.4][lvl], T=4.0)
    raise ValueError(kind)

def phases(c):
    """(memorizar/mostrar, responder, revelar) em segundos."""
    pre = {"flash": 0.75, "memory": c.get("M", 0), "count": c.get("M", 0)}.get(c["kind"], 0.0)
    return pre, c["T"], 2.2

# ------------------------------------------------------------------ desenho do palco
def stage(c, tl, W_, H_):
    """Imagem RGBA do conteúdo do palco no tempo tl (desde o início do desafio)."""
    pre, T, R_ = phases(c); im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rev = tl >= pre + T; k = c["kind"]; m = min(W_, H_)
    if k == "flash":
        ts = [0.25, 0.25 + 0.12, 0.25 + 0.12 + 0.38]
        show = (ts[0] <= tl < ts[1]) or rev; noise = (tl < ts[0]) or (ts[1] <= tl < ts[2])
        if noise: im.alpha_composite(BF.noise_frame(int(tl * 30) % 8, W_, H_))
        if show: paste_c(im, emo(c["e"], int(m * (0.42 if c["small"] else 0.78))), W_ / 2 + c["pos"][0] * W_, H_ / 2 + c["pos"][1] * H_)
        if not show and not noise: paste_c(im, BF.gt("?", int(m * 0.5)), W_ / 2, H_ / 2)
    elif k == "stroop":
        f = F("anton", int(m * 0.36)); t_ = text_img(c["word"][0], f, fill=c["ink"][1], shadow=False)
        paste_c(im, t_, W_ / 2, H_ / 2, scale=1 + 0.03 * math.sin(tl * 5))
    elif k == "memory":
        n = len(c["grid"]); cols = 3 if n == 6 else 4; rows = math.ceil(n / cols); es = int(min(W_ / cols, H_ / rows) * 0.62)
        for i, e in enumerate(c["grid"]):
            x = W_ * (i % cols + 0.5) / cols; y = H_ * (i // cols + 0.5) / rows
            if tl < pre or rev or i != c["miss"]: paste_c(im, emo(e, es), x, y, scale=1 if not (rev and i == c["miss"]) else 1 + 0.12 * math.sin(min(1, (tl - pre - T) / 0.4) * math.pi))
            else: paste_c(im, BF.gt("?", int(es * 0.9)), x, y)
            if rev and i == c["miss"]: rr = es * 0.62; d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 60, 70), width=8)
        if tl < pre: paste_c(im, B.pill(f"MEMORIZE! {math.ceil(pre - tl)}", 40), W_ / 2, 46)
    elif k == "math":
        paste_c(im, text_img(c["expr"] + " = ?", F("anton", int(m * 0.17)), fill=WHITE), W_ / 2, H_ / 2)
        if c["lvl"] == 0 and not rev: paste_c(im, text_img("TIP: × BEFORE +", F("bebas", int(m * 0.06)), fill=(180, 180, 180), spacing=3), W_ / 2, H_ * 0.82)
    elif k == "odd":
        g = c["g"]
        for b in range(4):
            bx, by = (b % 2) * W_ / 2, (b // 2) * H_ / 2; d.rounded_rectangle((bx + 10, by + 10, bx + W_ / 2 - 10, by + H_ / 2 - 10), 22, outline=GOLD, width=4,
                                                                                  fill=(255, 220, 120, 40) if rev and b == c["box"] else None)
            es = int(min(W_ / 2, H_ / 2) / g * 0.7)
            for j in range(g * g):
                x = bx + W_ / 2 * (j % g + 0.5) / g; y = by + H_ / 2 * (j // g + 0.5) / g + 8
                e = c["odd"] if (b == c["box"] and j == c["cell"]) else c["base"]
                paste_c(im, emo(e, es), x, y)
                if rev and b == c["box"] and j == c["cell"]: rr = es * 0.7; d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 60, 70), width=7)
            d.text((bx + 34, by + 34), "ABCD"[b], font=F("anton", int(m * 0.07)), anchor="mm", fill=GOLD_L)
    elif k == "pattern":
        s_ = "  ,  ".join(str(x) for x in c["seq"]) + "  ,  " + (c["opts"][c["ok"]][1] if rev else "?")
        f = F("anton", int(m * 0.14)); t_ = text_img(s_, f, fill=WHITE)
        if t_.width > W_ - 60: t_ = text_img(s_, F("anton", int(m * 0.14 * (W_ - 60) / t_.width)), fill=WHITE)
        paste_c(im, t_, W_ / 2, H_ / 2)
    elif k == "count":
        if tl < pre or rev:
            for e, (x, y) in c["items"]: paste_c(im, emo(e, int(m * 0.14)), x * W_, y * H_)
            if tl < pre: paste_c(im, B.pill(f"COUNT THE {plural(c['tgt'])}! {math.ceil(pre - tl)}", 36), W_ / 2, 42)
        else: paste_c(im, BF.gt("?", int(m * 0.5)), W_ / 2, H_ / 2)
    return im

def draw_challenge(img, c, tl, st_xy, st_wh, prompt_xy, prompt_size, opt_xy, opt_wh, timer_xy, tscale):
    pre, T, R_ = phases(c); W_, H_ = st_wh
    box = BF.stage_box(W_, H_); inner = stage(c, tl, W_, H_)
    msk = rrect((W_, H_), 34, (255, 255, 255, 255)).getchannel("A"); inner.putalpha(Image.fromarray(np.minimum(np.asarray(inner.getchannel("A")), np.asarray(msk))))
    box.alpha_composite(inner); paste_c(img, box, *st_xy, scale=0.96 + 0.04 * eout(tl / 0.25))
    if tl >= pre: paste_c(img, prompt_img(c["prompt"], prompt_size), *prompt_xy, alpha=ease((tl - pre) / 0.2))
    rev = tl >= pre + T
    for j, (e, txt) in enumerate(c["opts"]):
        if tl < pre: continue
        p = eout((tl - pre - j * 0.06) / 0.2); state = "ok" if rev and j == c["ok"] else "n"; a = p if not rev or j == c["ok"] else 0.3
        ox, oy = opt_xy(j)
        o = BF.opt_img("ABCD"[j], txt, e, state, *opt_wh)
        if c["kind"] == "stroop" and c.get("mislead") and state == "n":
            o = o.copy(); dd = ImageDraw.Draw(o); r = opt_wh[1] * 0.32; x0 = int(18 + 2 * r + 18)
            dd.rectangle((x0 - 4, 8, opt_wh[0] - 12, opt_wh[1] - 8), fill=(22, 20, 26))
            cand = [cc for cc in D.COLORS if cc[0] != txt and cc[0] != c["ink"][0]]; col = cand[(j * 3 + c["lvl"]) % len(cand)][1]
            dd.text((x0, opt_wh[1] / 2), txt, font=F("mont", int(opt_wh[1] * 0.38)), anchor="lm", fill=col)
        paste_c(img, o, ox, oy, alpha=a, scale=1 + (0.06 * math.sin(min(1, (tl - pre - T) / 0.4) * math.pi) if state == "ok" else 0))
    if pre <= tl < pre + T:
        e_ = tl - pre; paste_c(img, B.timer(1 - e_ / T, math.ceil(T - e_), max(0, 1 - (e_ % 1) / 0.25), urgent=T - e_ < 2), *timer_xy, scale=tscale)
    elif rev:
        paste_c(img, B.timer(1, 0, 0, done=True), *timer_xy, scale=tscale)
        if tl - pre - T < 0.2: img.alpha_composite(Image.new("RGBA", img.size, (255, 230, 160, int(55 * (1 - (tl - pre - T) / 0.2)))))
        paste_c(img, plus_one(), timer_xy[0] + 250, timer_xy[1], scale=eback((tl - pre - T) / 0.3) if tl - pre - T < 0.5 else 1)

@functools.lru_cache(None)
def prompt_img(txt, size): return BF.gt(txt, size)
@functools.lru_cache(None)
def plus_one(): return text_img("+1 IF YOU GOT IT!", F("anton", 40), fill=(120, 235, 140))
@functools.lru_cache(maxsize=16)
def round_chip(ri):
    k, name, icon, _ = D.ROUNDS[ri]; t_ = text_img(f"ROUND {ri+1}  •  {name}", F("anton", 46), fill=(14, 10, 4), shadow=False)
    im = rrect((t_.width + 70, t_.height + 26), (t_.height + 26) // 2, GOLD_L + (255,)); im.alpha_composite(t_, (35, 13)); return im

# ------------------------------------------------------------------ linha do tempo
def cdur(c): pre, T, R_ = phases(c); return pre + T + R_

def all_challenges():
    out = []
    for ri, (k, *_ ) in enumerate(D.ROUNDS):
        for j in range(D.PER_ROUND): out.append((ri, gen(k, min(2, j // 2), SEED + 300 + ri * 97 + j * 13)))
    return out

def timeline_long():
    TL = []; t = 0.0; ch = all_challenges()
    d = dur("cold"); TL.append(dict(kind="cold", start=t, dur=0.2 + d + 0.3)); t += TL[-1]["dur"]
    gi = 0
    for ri in range(len(D.ROUNDS)):
        if ri == 4: d = dur("half"); TL.append(dict(kind="half", start=t, dur=0.3 + d + 1.0)); t += TL[-1]["dur"]
        d = dur(f"r{ri}"); TL.append(dict(kind="round", ri=ri, start=t, dur=0.3 + d + 0.6)); t += TL[-1]["dur"]
        for _, c in [x for x in ch if x[0] == ri]:
            sc = dict(c, kind_c=c["kind"]); sc.update(kind="ch", c=c, ri=ri, gi=gi, start=t, dur=cdur(c)); TL.append(sc); t += sc["dur"]; gi += 1
    d = dur("result"); TL.append(dict(kind="result", start=t, dur=0.5 + d + 2.0)); t += TL[-1]["dur"]
    d = dur("outro"); TL.append(dict(kind="outro", start=t, dur=0.4 + d + 2.0)); t += TL[-1]["dur"]
    return TL, t

def timeline_short(k):
    TL = []; t = 0.0; kind = D.ROUNDS[k][0]
    for j, lvl in enumerate([1, 2, 2]):
        c = gen(kind, lvl, SEED + 5000 + k * 71 + j * 11); sc = dict(kind="ch", c=c, ri=k, gi=j, start=t, dur=cdur(c)); TL.append(sc); t += sc["dur"]
    return TL, t

# ------------------------------------------------------------------ voz e áudio
def ensure_voice():
    want = {VN("cold"): D.COLD_V, VN("half"): D.HALF_V, VN("result"): D.RESULT_V, VN("outro"): D.OUTRO_V}
    for i, r in enumerate(D.ROUNDS): want[VN(f"r{i}")] = r[3]
    says = {c["say"] for _, c in all_challenges()} | {gen(D.ROUNDS[k][0], lvl, SEED + 5000 + k * 71 + j * 11)["say"] for k in range(len(D.ROUNDS)) for j, lvl in enumerate([1, 2, 2])}
    for s_ in says: want[VN(f"a_{s_}")] = s_ + "!"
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

def audio(TL, total, path, loop=False):
    Nn = int((total + 0.3) * SR); voice = np.zeros(Nn, np.float32); fx = np.zeros(Nn)
    def put(at, name):
        v = B.load_voice(VN(name)); i = int(at * SR); voice[i:i + len(v)] += v[: Nn - i]
    def sfx(at, kind):
        s_ = B.sfx(kind); i = int(at * SR); fx[i:i + len(s_)] += s_[: Nn - i]
    for sc in TL:
        s0 = sc["start"]
        if sc["kind"] == "cold": put(s0 + 0.2, "cold"); sfx(s0, "impact")
        elif sc["kind"] in ("half", "result", "outro"): put(s0 + 0.4, sc["kind"]); sfx(s0, "whoosh")
        elif sc["kind"] == "round": put(s0 + 0.3, f"r{sc['ri']}"); sfx(s0, "impact" if sc["ri"] == 7 else "whoosh")
        else:
            c = sc["c"]; pre, T, R_ = phases(c)
            if c["kind"] == "flash": sfx(s0 + 0.25, "whoosh")
            elif c["kind"] in ("memory", "count"): sfx(s0, "qstart"); sfx(s0 + pre, "whoosh")
            else: sfx(s0, "qstart")
            for j in range(int(T)): sfx(s0 + pre + T - int(T) + j, "tick2" if j >= int(T) - 2 else "tick")
            sfx(s0 + pre + T, "correct"); put(s0 + pre + T + 0.15, f"a_{c['say']}")
    voice *= 0.9 / max(1e-6, np.abs(voice).max())
    drone, pad, pulse, hats, kick = B.music(Nn)
    mus = drone * 0.8 + pad * 2.4 + pulse * 0.8 + hats * 0.7 + kick * 0.35
    duck = B.smooth(np.clip(B.smooth((np.abs(voice) > 0.02).astype(np.float32), 0.3) * 3, 0, 1), 0.2)
    tt = np.arange(Nn) / SR; fade = np.ones(Nn) if loop else np.clip(tt / 0.2, 0, 1) * np.clip((total - tt) / 1.0, 0, 1)
    m = voice + mus * (0.42 - 0.27 * duck) * 0.55 * fade + fx * 0.8; m = np.tanh(m * 1.1) / np.tanh(1.1)
    import soundfile as sf; sf.write(path, m.astype(np.float32), SR)

# ------------------------------------------------------------------ quadros
W, H = 1920, 1080
TLL = None
@functools.lru_cache(None)
def age_row(rng, age, label, on):
    w_, h_ = 900, 96
    if on: im = grad(w_, h_, GOLD_L, GOLD_D).convert("RGBA"); im.putalpha(rrect((w_, h_), 24, (255, 255, 255, 255)).getchannel("A")); tc = (24, 14, 2)
    else: im = rrect((w_, h_), 24, (22, 20, 26, 240), GOLD + (255,), 2); tc = WHITE
    d = ImageDraw.Draw(im); d.text((30, h_ / 2), f"{rng} PTS", font=F("anton", 46), anchor="lm", fill=tc if on else GOLD_L)
    d.text((330, h_ / 2), f"AGE {age}", font=F("anton", 52), anchor="lm", fill=tc); d.text((560, h_ / 2), label, font=F("mont", 34), anchor="lm", fill=tc); return im

def frame_long(t):
    global TLL
    if TLL is None: TLL = timeline_long()[0]
    img = B.background().copy(); B.particles(img, t, 0.4)
    sc = next((s for s in TLL if s["start"] <= t < s["start"] + s["dur"]), TLL[-1]); tl = t - sc["start"]
    if sc["kind"] == "cold":
        ct = getattr(D, "COLD_T", ("HOW OLD IS", "YOUR BRAIN?")); paste_c(img, BF.gt(ct[0], 140), W / 2, 380, scale=eback(tl / 0.35)); paste_c(img, BF.gt(ct[1], 160, True), W / 2, 560, scale=eback((tl - 0.15) / 0.35))
        paste_c(img, emoji("brain", 200), W / 2, 790, scale=eback((tl - 0.3) / 0.35) if tl > 0.3 else 0.01)
    elif sc["kind"] == "round":
        k, name, icon, _ = D.ROUNDS[sc["ri"]]
        paste_c(img, emoji(icon, 220), W / 2, 330, scale=eback(tl / 0.4)); paste_c(img, BF.gt(f"ROUND {sc['ri']+1}", 120), W / 2, 540, scale=eback((tl - 0.1) / 0.4))
        paste_c(img, BF.gt(name, 150, True), W / 2, 700, scale=eback((tl - 0.25) / 0.4))
        if k == "stroop" and tl > 1.0:
            paste_c(img, text_img("BLUE", F("anton", 120), fill=D.COLORS[0][1]), W / 2 - 160, 900); paste_c(img, text_img("= RED!", F("anton", 80), fill=WHITE), W / 2 + 110, 900)
    elif sc["kind"] == "half":
        paste_c(img, BF.gt("HALFTIME!", 170), W / 2, 420, scale=eback(tl / 0.4)); paste_c(img, B.pill("24+ POINTS? GREAT BRAIN!", 56), W / 2, 640, scale=eback((tl - 0.4) / 0.4))
    elif sc["kind"] == "ch":
        c = sc["c"]; paste_c(img, B.small_logo(), 210, 66); paste_c(img, round_chip(sc["ri"]), W / 2 - 150, 70); paste_c(img, BF.gt(f"{sc['gi']+1}/48", 64), W - 170, 70)
        draw_challenge(img, c, tl, (600, 560), (1000, 760), (1500, 230), 58, lambda j: (1500, 390 + j * 150), (700, 125), (1500, 985), 0.55)
        paste_c(img, text_img("KEEP COUNT: +1 FOR EACH CORRECT ANSWER", F("bebas", 40), fill=(170, 170, 170), spacing=3), 600, 1015)
    elif sc["kind"] == "result":
        paste_c(img, BF.gt(getattr(D, "RESULT_T", "YOUR BRAIN AGE"), 110), W / 2, 110, scale=eback(tl / 0.4)); paste_c(img, emoji("brain", 180), 260, 560 + 10 * math.sin(tl * 3))
        paste_c(img, emoji("old_man", 160), 1680, 820, scale=eback((tl - 12) / 0.4) if tl > 12 else 0.01)
        voc = dur("result"); per = (voc - 2.5) / len(D.AGES)
        for i, (rng, age, lab) in enumerate(D.AGES):
            ts = 0.5 + 2.5 + i * per
            if tl > ts - 0.2: on = ts <= tl < ts + per or (i == 0 and tl >= 0.5 + voc); paste_c(img, age_row(rng, age, lab, on), W / 2 + 60, 250 + i * 125, scale=eout((tl - ts + 0.2) / 0.3))
    else:
        lg = B.logo(1.0); paste_c(img, lg, W / 2, 330, scale=0.9); paste_c(img, BF.gt(getattr(D, "OUTRO_T", "WHAT'S YOUR BRAIN AGE?"), 96), W / 2, 590, scale=eback(tl / 0.4))
        if tl > 1.0: paste_c(img, B.sub_btn(), W / 2, 800, scale=eback((tl - 1.0) / 0.4))
    return img.convert("RGB")

WS, HS = 1080, 1920
def frame_short(k, t, TL):
    img = S.bg_v().copy(); S.particles(img, t, 0.4)
    sc = next((s for s in TL if s["start"] <= t < s["start"] + s["dur"]), TL[-1]); tl = t - sc["start"]; c = sc["c"]
    paste_c(img, BF.hook_img(D.SHORT_HOOKS[D.ROUNDS[k][0]]), WS / 2, 185)
    paste_c(img, round_chip(k), WS / 2, 320)
    draw_challenge(img, c, tl, (WS / 2, 760), (980, 720), (WS / 2, 1185), 56, lambda j: (WS / 2 + (-250 if j % 2 == 0 else 250), 1320 + (j // 2) * 150), (480, 130), (WS / 2, 1630), 0.5)
    paste_c(img, BF.mini_cta(PLAT), WS / 2, 1790, scale=1 + 0.03 * math.sin(t * 5))
    return img.convert("RGB")

# ------------------------------------------------------------------ render
def srt_long():
    TL, total = timeline_long(); out = []
    def fmt(x):
        ms = int(round(x * 1000)); h_, ms = divmod(ms, 3600000); m_, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000); return f"{h_:02d}:{m_:02d}:{s_:02d},{ms:03d}"
    for sc in TL:
        s0 = sc["start"]
        if sc["kind"] in ("cold", "half", "result", "outro"): it = [({"cold": D.COLD_V, "half": D.HALF_V, "result": D.RESULT_V, "outro": D.OUTRO_V}[sc["kind"]], s0 + 0.3, s0 + sc["dur"])]
        elif sc["kind"] == "round": it = [(D.ROUNDS[sc["ri"]][3], s0 + 0.3, s0 + sc["dur"])]
        else: pre, T, R_ = phases(sc["c"]); it = [(sc["c"]["say"] + "!", s0 + pre + T + 0.15, s0 + sc["dur"])]
        for txt, a, b in it: out.append(f"{len(out)+1}\n{fmt(a)} --> {fmt(b)}\n{txt}\n")
    return "\n".join(out)

if __name__ == "__main__":
    if "--frames" in sys.argv:
        i = sys.argv.index("--frames"); mode = sys.argv[i + 1]; ts = [float(x) for x in sys.argv[i + 2].split(",")]
        for x in ts:
            if mode == "L": frame_long(x).save(f"{OUT}/L_{x:06.1f}.png")
            else:
                k = int(sys.argv[i + 3]); PLAT = sys.argv[i + 4] if len(sys.argv) > i + 4 else "yt"; BF.PLAT = PLAT
                TL, _ = timeline_short(k); frame_short(k, x, TL).save(f"{OUT}/S{k}{PLAT}_{x:05.1f}.png")
        sys.exit()
    if "--part" in sys.argv:
        i, n = int(sys.argv[-2]), int(sys.argv[-1]); TL, total = timeline_long(); NF = int(total * FPS)
        a, b = NF * i // n, NF * (i + 1) // n; p = BF.ff(f"{OUT}/part{i}.mp4", W, H, None)
        for f in range(a, b): p.stdin.write(frame_long(f / FPS).tobytes())
        p.stdin.close(); p.wait(); sys.exit()
    if "--short" in sys.argv:
        i = sys.argv.index("--short"); k = int(sys.argv[i + 1]); PLAT = sys.argv[i + 2]
        TL, total = timeline_short(k); audio(TL, total, f"{OUT}/s{k}_{PLAT}.wav", loop=True)
        p = BF.ff(f"{OUT}/{LOTE}_short{k+1}_{PLAT}.mp4", WS, HS, f"{OUT}/s{k}_{PLAT}.wav")
        for f in range(int(total * FPS)): p.stdin.write(frame_short(k, f / FPS, TL).tobytes())
        p.stdin.close(); p.wait(); print("short", k + 1, PLAT, round(total, 1), flush=True); sys.exit()
    ensure_voice()
    from concurrent.futures import ThreadPoolExecutor
    if "--shorts-only" in sys.argv:
        jobs = [(k, p_) for k in range(len(D.ROUNDS)) for p_ in ("yt", "soc")]
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: subprocess.run([sys.executable, __file__, LOTE, "--short", str(j[0]), j[1]]), jobs))
        print("TUDO OK", flush=True); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    TL, total = timeline_long(); print("longo", round(total, 1), "s", flush=True)
    open(f"{OUT}/{LOTE}.srt", "w").write(srt_long()); audio(TL, total, f"{OUT}/long.wav")
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, __file__, LOTE, "--part", str(i), "4"]), range(4)))
    open(f"{OUT}/parts.txt", "w").write("".join(f"file 'part{i}.mp4'\n" for i in range(4)))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/parts.txt", "-i", f"{OUT}/long.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{OUT}/{LOTE}.mp4"], check=True)
    print("LONGO OK", flush=True)
    if "--long-only" in sys.argv: sys.exit()
    jobs = [(k, p_) for k in range(len(D.ROUNDS)) for p_ in ("yt", "soc")]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: subprocess.run([sys.executable, __file__, LOTE, "--short", str(j[0]), j[1]]), jobs))
    print("TUDO OK", flush=True)
