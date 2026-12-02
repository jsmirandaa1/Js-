# Monta o vídeo longo 16:9 (documentário): Ken Burns + dissolve nas imagens, cartelas de capítulo, trilha ambiente sintetizada.
# Uso: WORK=work/cesio python3 tools/longo_build.py roteiros/longo-cesio137.json videos/longo_cesio137.mp4
# Antes: tools/longo_gen.py (voz + imagens). Fontes: work/Playfair-Black.ttf
import os, sys, json, math, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

J = json.load(open(sys.argv[1])); OUT = sys.argv[2]
WK = os.environ.get("WORK", "work/longo"); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIF = os.environ.get("SERIF", f"{ROOT}/work/Playfair-Black.ttf"); SANS = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
W, H, FPS = 1920, 1080, 24
RED = (215, 25, 30); WHT = (245, 245, 245)
SEGS = J["segmentos"]

def wav_read(fn):
    w = wave.open(fn); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr

# ---------- linha do tempo ----------
voz = [wav_read(f"{WK}/voz/{i:03d}.wav") for i in range(len(SEGS))]
SR = voz[0][1]
t = 0.5; vis = []; voice_at = []; cards = []; booms = []
for i, s in enumerate(SEGS):
    seg_vis_start = t
    if i == 4:  # cartela de título depois do gancho
        cards.append(("title", t, t + 4.2)); booms.append(t)
        vis.append((f"{WK}/img/capa.png", t, t + 4.2)); t += 4.2; seg_vis_start = t
    if s.get("cap"):
        cards.append(("cap", t, t + 3.4, s["cap"], s["nome"])); booms.append(t); t += 1.6
    elif "cap" in s:
        t += 1.2
    voice_at.append(t)
    dur = len(voz[i][0]) / SR
    t += dur + 0.55
    n = len(s["p"]); span = (t - seg_vis_start) / n
    for k in range(n): vis.append((f"{WK}/img/{i:03d}_{k}.png", seg_vis_start + k * span, seg_vis_start + (k + 1) * span))
DUR = t + 2.0
vis[-1] = (vis[-1][0], vis[-1][1], DUR)
print(f"duração: {DUR/60:.2f} min, {len(vis)} imagens")

# ---------- imagens (upscale + grade) ----------
SW, SH = int(W * 1.18), int(H * 1.18)
cache = {}
def load(fn):
    if fn not in cache:
        im = Image.open(fn).convert("RGB").resize((SW, SH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(0.9)
        if len(cache) > 6: cache.pop(next(iter(cache)))
        cache[fn] = im
    return cache[fn]

def kb(idx, fn, a, b, tt):
    """Ken Burns: alterna zoom in/out e direção do pan"""
    im = load(fn); p = min(1, max(0, (tt - a) / max(0.1, b - a)))
    p = p * p * (3 - 2 * p) * 0.6 + p * 0.4
    z0, z1 = (1.0, 1.15) if idx % 2 == 0 else (1.15, 1.0)
    z = z0 + (z1 - z0) * p
    cw, ch = SW / z, SH / z
    dx = [(0.2, 0.8), (0.8, 0.2), (0.5, 0.5), (0.3, 0.6)][idx % 4]
    cx = (SW - cw) * (dx[0] + (dx[1] - dx[0]) * p); cy = (SH - ch) * 0.5
    return im.resize((W, H), Image.BILINEAR, box=(cx, cy, cx + cw, cy + ch))

# ---------- cartelas ----------
def F(fn, s): return ImageFont.truetype(fn, s)
def card_img(c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 150)); im.alpha_composite(sh)
    if c[0] == "title":
        d.text((W / 2, 430), "O BRILHO AZUL", font=F(SERIF, 150), fill=RED, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        d.text((W / 2, 580), "O acidente do Césio-137 em Goiânia", font=F(SANS, 54), fill=WHT, anchor="mm")
        d.line([(W / 2 - 220, 660), (W / 2 + 220, 660)], fill=RED, width=4)
        d.text((W / 2, 715), "GOIÂNIA · 1987", font=F(SANS, 40), fill=(200, 200, 200), anchor="mm")
    else:
        d.text((W / 2, 440), c[3], font=F(SANS, 46), fill=(210, 210, 210), anchor="mm")
        d.line([(W / 2 - 120, 490), (W / 2 + 120, 490)], fill=RED, width=4)
        s = 120
        while d.textlength(c[4], font=F(SERIF, s)) > 1600: s -= 6
        d.text((W / 2, 600), c[4], font=F(SERIF, s), fill=WHT, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    return im
CARDS = [(c, card_img(c)) for c in cards]

# ---------- render ----------
XF = 0.7
def frame(tt):
    cur = [j for j, (fn, a, b) in enumerate(vis) if a <= tt < b] or [len(vis) - 1]
    j = cur[0]; fn, a, b = vis[j]
    f = kb(j, fn, a, b + XF, tt)
    if j > 0 and tt - a < XF:  # dissolve da imagem anterior
        pf, pa, pb = vis[j - 1]
        f = Image.blend(kb(j - 1, pf, pa, pb + XF, tt), f, (tt - a) / XF)
    for c, im in CARDS:
        a0, b0 = c[1], c[2]
        if a0 <= tt < b0:
            al = min(1, (tt - a0) / 0.5, (b0 - tt) / 0.6)
            ov = im if al >= 1 else Image.fromarray((np.array(im) * np.array([1, 1, 1, al])).astype(np.uint8))
            f = f.convert("RGBA"); f.alpha_composite(ov); f = f.convert("RGB")
    if tt < 1.0: f = Image.blend(Image.new("RGB", (W, H)), f, tt)
    if tt > DUR - 1.5: f = Image.blend(Image.new("RGB", (W, H)), f, max(0, (DUR - tt) / 1.5))
    return f

if os.environ.get("PREVIEW"):
    for x in map(float, os.environ["PREVIEW"].split(",")): frame(x).save(f"{WK}/prev_{x:06.1f}.png")
    sys.exit()

# ---------- áudio ----------
N = int(DUR * SR) + SR
vo = np.zeros(N)
for (x, _), a in zip(voz, voice_at): s0 = int(a * SR); vo[s0:s0 + len(x)] += x
tt = np.arange(N) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
mus = np.zeros(N)
chords = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 63], [45, 52, 57, 61]]  # Dm Bb Cm A (tenso)
L = 12.0
for k in range(int(DUR / L) + 2):
    s0 = int(k * L * SR); n = min(int((L + 4) * SR), N - s0)
    if n <= 0: break
    x = np.arange(n) / SR; env = np.minimum(1, x / 4) * np.minimum(1, (L + 4 - x) / 4)
    pad = sum(np.sin(2 * np.pi * hz(m) * x + q) + 0.5 * np.sin(2 * np.pi * hz(m) * 1.004 * x) for q, m in enumerate(chords[k % 4]))
    mus[s0:s0 + n] += 0.05 * pad * env
    mus[s0:s0 + n] += 0.12 * np.sin(2 * np.pi * hz(chords[k % 4][0] - 12) * x) * env
    for q in range(3):  # notas esparsas tipo piano
        p0 = s0 + int((2 + q * 3.7) * SR); pn = int(3 * SR)
        if p0 + pn < N:
            y = np.arange(pn) / SR; m = chords[k % 4][(q + k) % 4] + 12
            mus[p0:p0 + pn] += 0.06 * (np.sin(2 * np.pi * hz(m) * y) + 0.3 * np.sin(4 * np.pi * hz(m) * y)) * np.exp(-y * 1.6)
mus = np.convolve(mus, np.ones(8) / 8, "same")
for b in booms:  # impacto grave nas cartelas
    s0 = int(b * SR); n = int(3 * SR)
    if s0 + n < N:
        y = np.arange(n) / SR
        mus[s0:s0 + n] += 0.5 * np.sin(2 * np.pi * (35 + 40 * np.exp(-y * 4)) * y) * np.exp(-y * 1.3)
mus /= np.abs(mus).max() + 1e-9
duck = np.convolve(np.abs(vo) > 0.02, np.ones(int(0.4 * SR)) / int(0.4 * SR), "same")
mix = vo * 1.0 + mus * (0.22 - 0.12 * np.clip(duck * 3, 0, 1))
fo = int(2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.clip(mix / (np.abs(mix).max() + 1e-9) * 0.9, -1, 1)
w = wave.open(f"{WK}/mix.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()

# ---------- encode ----------
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", f"{WK}/mix.wav", "-vf", "noise=alls=7:allf=t,vignette=PI/5,format=yuv420p",
                      "-af", "highpass=f=40,loudnorm=I=-15:TP=-1.5", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                      "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    p.stdin.write(frame(n / FPS).tobytes())
    if n % 1200 == 0: print(f"{n/FPS/60:.1f} min", flush=True)
p.stdin.close(); p.wait()

# ---------- capa (thumbnail 1280x720) ----------
c = Image.open(f"{WK}/img/capa.png").convert("RGB").resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
c = ImageEnhance.Contrast(c).enhance(1.15).convert("RGBA")
g = Image.new("L", (1280, 1)); [g.putpixel((x, 0), int(200 * max(0, 1 - x / 760))) for x in range(1280)]
sh = Image.new("RGBA", (1280, 720), (0, 0, 0, 255)); sh.putalpha(g.resize((1280, 720))); c.alpha_composite(sh)
d = ImageDraw.Draw(c); y = 60
for k, line in enumerate(J["capa_texto"]):
    s = 170
    while d.textlength(line, font=F(SERIF, s)) > 640: s -= 6
    d.text((50, y), line, font=F(SERIF, s), fill=RED, stroke_width=8, stroke_fill=(0, 0, 0)); y += int(s * 1.15)
c.convert("RGB").save(OUT.replace(".mp4", "_capa.jpg"), quality=92)
print("ok", OUT)
