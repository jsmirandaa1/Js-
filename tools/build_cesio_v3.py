# Césio-137 v2 – documentário 16:9 com narração ElevenLabs, fotos reais (IAEA/Commons, licença livre),
# imagens IA (SD-Turbo), infográficos animados, cartelas de data, sound design e capa nova.
# Uso: WORK=work/cesio2 python3 tools/build_cesio_v2.py   (PREVIEW=12,40 para quadros de teste)
# WORK: voz.mp3 + voz_words.json (narração já sem cabeçalhos), img/NNN_k.png (IA), real/c_XX.jpg (fotos reais)
import os, re, sys, json, math, wave, subprocess, difflib, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WK = os.environ.get("WORK", f"{ROOT}/work/cesio2")
OUT = os.environ.get("OUT", f"{ROOT}/videos/cesio137_v3.mp4")
J = json.load(open(f"{ROOT}/roteiros/longo-cesio137.json")); SEGS = J["segmentos"]
W, H, FPS = 1920, 1080, 24
ANTON = f"{ROOT}/work/Anton.ttf"; SERIF = f"{ROOT}/work/Playfair-Black.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"; SANSR = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CYAN = (70, 200, 255); YEL = (255, 196, 0); WHT = (240, 242, 245); GRY = (160, 168, 180); RED = (230, 60, 50)
def F(fn, s): return ImageFont.truetype(fn, s)

# ---------------- plano visual (segmento -> lista de planos) ----------------
IAEA = "Foto: IAEA Imagebank (CC BY 2.0)"
R = lambda f, cap, cred=IAEA: ("real", f, cap, cred)
A = lambda i, k=0: ("ai", f"{WK}/img/{i:03d}_{k}.png")
G = lambda kind, *a: ("gfx", kind) + a
PLAN = {
 0: [A(0), G("date", "GOIÂNIA · SETEMBRO DE 1987", f"{WK}/img/000_0.png")], 1: [A(1)], 2: [A(2)],
 3: [A(3), R("c_00.jpg", "A cápsula de césio-137 envolvida no acidente")],
 4: [A(4), R("c_07.jpg", "Depósito de rejeitos radioativos em Abadia de Goiás")],
 5: [G("map_go"), A(5)], 6: [A(6), R("c_17.png", "Esquema do aparelho de radioterapia abandonado", "Ilustração: Anynobody / Wikimedia (CC BY-SA 4.0)")],
 7: [A(7, 0), A(7, 1)], 8: [A(8)], 9: [A(9)], 10: [A(10)], 11: [A(11)],
 12: [G("date", "13 DE SETEMBRO DE 1987", f"{WK}/img/012_0.png"), A(12)], 13: [A(13)], 14: [A(14)],
 15: [R("c_16.jpg", "Rua onde ficava a casa de Roberto dos Santos (imagem atual)", "Foto: marciosampaio / Mapillary (CC BY-SA 4.0)"), A(15)],
 16: [R("c_05.jpg", "Ferro-velho em Goiânia para onde parte da peça foi vendida"), A(16)],
 17: [R("c_15.jpg", "Local do antigo ferro-velho de Devair (imagem atual)", "Foto: kaart_4 / Mapillary (CC BY-SA 4.0)"), A(17)],
 18: [A(18)], 19: [A(19)], 20: [A(20)], 21: [A(21)], 22: [A(22, 0), A(22, 1)], 23: [A(23)],
 24: [A(24)], 25: [A(25)], 26: [A(26)], 27: [A(27)],
 28: [A(28)], 29: [G("date", "28 DE SETEMBRO DE 1987", f"{WK}/img/029_0.png"), A(29, 0), A(29, 1)], 30: [G("date", "29 DE SETEMBRO DE 1987", f"{WK}/img/030_0.png"), A(30)], 31: [A(31)],
 32: [R("c_22.jpg", "Terreno onde ficava o Estádio Olímpico de Goiânia (imagem atual)", "Foto: Adelano Lázaro / Wikimedia (domínio público)"), A(32)],
 33: [G("counter")], 34: [A(33), A(34)], 35: [A(35)],
 36: [G("map_rio"), A(36)], 37: [A(37)], 38: [A(38)], 39: [A(39)],
 40: [G("memorial")], 41: [A(41, 0), A(41, 1)], 42: [A(42), G("date", "1994", f"{WK}/img/042_0.png")],
 43: [A(43, 0), A(43, 1)], 44: [R("c_18.jpg", "Onde ficava a casa dos catadores: hoje, só concreto", "Foto: Ycaro Gouveia Ribeiro / Wikimedia (domínio público)"), R("c_09.jpg", "Terreno descontaminado em Goiânia")],
 45: [A(45)], 46: [A(46)],
 47: [G("map_abadia"), R("c_07.jpg", "O depósito definitivo em Abadia de Goiás"), R("c_19.jpg", "Parque Estadual Telma Ortegal, Abadia de Goiás", "Foto: Wusel007 / Wikimedia (CC0)")],
 48: [G("halflife")], 49: [A(49)], 50: [G("ines")], 51: [A(51)],
 52: [A(52)], 53: [R("c_14.jpg", "Anúncio oficial da prefeitura, 1987: “Goiânia respira aliviada”", "Imagem: Prefeitura de Goiânia / Wikimedia (domínio público)"), A(53)],
 54: [A(54)], 55: [A(55)], 56: [A(56)], 57: [A(57)],
 58: [R("c_21.jpg", "Rua 57, Goiânia (imagem atual)", "Foto: Adelano Lázaro / Wikimedia (domínio público)"), R("c_20.jpg", "Rua 26A, Goiânia (imagem atual)", "Foto: Adelano Lázaro / Wikimedia (domínio público)"),
      R("c_08.jpg", "“Flores azuis crescem no meu jardim”: mural no local do acidente")],
 59: [R("c_02.jpg", "Muro pintado em memória das vítimas, em Goiânia"), A(59)], 60: [A(60), G("end")],
}
GEIGER_SEGS = {18, 27, 30, 33, 45}

# ---------------- alinhamento fala x roteiro ----------------
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)
words = json.load(open(f"{WK}/voz_words.json"))
wt = [w for w in words if norm(w[2])]
dtoks, dseg = [], []
for i, s in enumerate(SEGS):
    for t in s["t"].split(): dtoks.append(norm(t)); dseg.append(i)
sm = difflib.SequenceMatcher(None, [norm(w[2]) for w in wt], dtoks, autojunk=False)
dt_time = [None] * len(dtoks)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for k in range(j2 - j1): dt_time[j1 + k] = wt[i1 + k][0]
    elif op == "replace" and i2 > i1:
        for k in range(j2 - j1): dt_time[j1 + k] = wt[i1][0] + (wt[i2 - 1][1] - wt[i1][0]) * k / max(1, j2 - j1)
last = 0
for k in range(len(dt_time)):
    if dt_time[k] is None: dt_time[k] = last
    last = dt_time[k]
seg_start = []
for i in range(len(SEGS)):
    seg_start.append(dt_time[dseg.index(i)])
for i in range(1, len(seg_start)):  # monotônico
    seg_start[i] = max(seg_start[i], seg_start[i - 1] + 0.5)
VDUR = words[-1][1] + 0.6

# ---------------- linha do tempo com cartelas (abre espaço no áudio) ----------------
CARD = 3.0; TITLE = 4.5
shift = []; acc = 0.6; cards = []
for i, s in enumerate(SEGS):
    if i == 5: cards.append(("title", seg_start[i] + acc - 0.3, TITLE)); acc += TITLE
    if s.get("cap"): cards.append(("cap", seg_start[i] + acc - 0.3, CARD, s["cap"], s["nome"])); acc += CARD
    elif "cap" in s: acc += 1.0
    shift.append(acc)
def tmap(t):  # tempo na narração -> tempo no vídeo
    i = max(0, np.searchsorted(seg_start, t + 1e-6) - 1); return t + shift[i]
seg_v = [tmap(t) for t in seg_start]
DUR = tmap(VDUR) + 3.0
seg_end = [ (seg_v[i + 1] - (shift[i + 1] - shift[i]) - 0.3 if i + 1 < len(SEGS) else DUR) for i in range(len(SEGS))]
print(f"vídeo: {DUR/60:.2f} min")

shots = []  # (ini, fim, plano, idx)
for i in range(len(SEGS)):
    a = seg_v[i] - 0.3 if i else 0; b = seg_end[i] + 0.3
    if i + 1 < len(SEGS) and shift[i + 1] > shift[i]: b = seg_v[i + 1] - (shift[i + 1] - shift[i]) - 0.3 + 0.3
    pl = PLAN[i]; n = len(pl)
    for k, p in enumerate(pl): shots.append([a + (b - a) * k / n, a + (b - a) * (k + 1) / n, p, len(shots)])
for k in range(len(shots) - 1): shots[k][1] = shots[k + 1][0]
shots[-1][1] = DUR
# preenche buracos das cartelas: a cartela fica por cima do plano seguinte
for c in cards:
    for s in shots:
        if s[0] <= c[1] + c[2] and s[0] > c[1] - 0.01: s[0] = c[1]
shots.sort(key=lambda s: s[0])
for k in range(len(shots) - 1): shots[k][1] = shots[k + 1][0]
# planos longos de IA viram aberto + detalhe (troca de enquadramento a cada ~5-6s)
sp = []
for s in shots:
    d = s[1] - s[0]
    if s[2][0] == "ai" and d > 8.5:
        n = int(math.ceil(d / 6))
        for q in range(n): sp.append([s[0] + d * q / n, s[0] + d * (q + 1) / n, s[2] + (q,), 0])
    else: sp.append(s)
shots = sp
for k, s in enumerate(shots): s[3] = k

# ---------------- carregamento de imagens ----------------
SW, SH = int(W * 1.16), int(H * 1.16)
cache = {}
def grade(im):  # look cinema: dessaturado, sombras puxando pro azul-esverdeado
    im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(0.78)
    a = np.asarray(im).astype(np.float32); lum = a.mean(2, keepdims=True) / 255
    a = a + (1 - lum) * np.array([-10, 4, 12]) + lum * np.array([8, 3, -6])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
ARCH = set(range(5, 17)) | set(range(23, 32)) | {12, 13, 14}
GLOW = {0, 1, 17, 18, 19, 20, 21, 22, 56, 60}
def load_ai(fn):
    im = Image.open(fn).convert("RGB").resize((SW, SH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    seg = int(os.path.basename(fn)[:3])
    if seg in ARCH and seg not in GLOW:  # look de arquivo: dessatura + tom quente + contraste
        g = ImageEnhance.Color(im).enhance(0.35)
        r, gg, b = g.split(); g = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.06 + 6))), gg, b.point(lambda v: int(v * 0.9))))
        return ImageEnhance.Contrast(g).enhance(1.12)
    return grade(im)
def load_real(fn):
    im = Image.open(f"{WK}/real/{fn}").convert("RGB")
    bg = im.resize((SW, SH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    s = min(SW * 0.94 / im.width, SH * 0.94 / im.height) if im.width / im.height < 1.5 else max(SW / im.width, SH / im.height)
    fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    if fn.endswith(".png"): # diagrama em fundo branco: cartão
        card = Image.new("RGB", (fg.width + 60, fg.height + 60), (235, 236, 238)); card.paste(fg, (30, 30)); fg = card
    bg.paste(fg, ((SW - fg.width) // 2, (SH - fg.height) // 2))
    return grade(bg)
def get(key, loader, arg):
    if key not in cache:
        if len(cache) > 8: cache.pop(next(iter(cache)))
        cache[key] = loader(arg)
    return cache[key]

def ease(x): return x * x * (3 - 2 * x)
def kb(img, idx, p, sub=0):
    p = ease(min(1, max(0, p))) * 0.7 + min(1, max(0, p)) * 0.3
    z0, z1 = (1.0, 1.13) if idx % 2 == 0 else (1.13, 1.0)
    if sub % 2 == 1: z0, z1 = z0 + 0.35, z1 + 0.35  # plano detalhe
    z = z0 + (z1 - z0) * p; cw, ch = SW / z, SH / z
    d = [(0.25, 0.75), (0.75, 0.25), (0.5, 0.5), (0.35, 0.6)][idx % 4]
    cx = (SW - cw) * (d[0] + (d[1] - d[0]) * p); cy = (SH - ch) * 0.5
    return img.resize((W, H), Image.BILINEAR, box=(cx, cy, cx + cw, cy + ch))

# ---------------- gráficos ----------------
GBG = Image.new("RGB", (W, H), (8, 12, 20)); gd = ImageDraw.Draw(GBG)
for x in range(0, W, 60): gd.line([(x, 0), (x, H)], fill=(16, 24, 38))
for y in range(0, H, 60): gd.line([(0, y), (W, y)], fill=(16, 24, 38))
GBG = GBG.filter(ImageFilter.GaussianBlur(0.6))
def glow_text(d, im, xy, t, font, fill, anchor="mm", glow=CYAN, r=14):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text(xy, t, font=font, fill=glow + (255,), anchor=anchor)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r))); ImageDraw.Draw(im).text(xy, t, font=font, fill=fill, anchor=anchor)

def radsym(d, cx, cy, r, col):
    d.ellipse([cx - r * .18, cy - r * .18, cx + r * .18, cy + r * .18], fill=col)
    for a in (90, 210, 330):
        d.pieslice([cx - r, cy - r, cx + r, cy + r], -a - 30, -a + 30, fill=col)
    d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=(8, 12, 20)); d.ellipse([cx - r * .18, cy - r * .18, cx + r * .18, cy + r * .18], fill=col)

def gfx(kind, args, p, T):
    """p = progresso 0..1, T = segundos desde o início do plano"""
    im = GBG.copy().convert("RGBA"); d = ImageDraw.Draw(im)
    if kind == "counter":
        v1 = int(112800 * ease(min(1, T / 2.5))); v2 = int(249 * ease(min(1, max(0, T - 3.5) / 2)))
        glow_text(d, im, (W / 2, 330), f"{v1:,}".replace(",", "."), F(ANTON, 230), WHT)
        d.text((W / 2, 480), "PESSOAS MONITORADAS NO ESTÁDIO OLÍMPICO", font=F(SANS, 42), fill=GRY, anchor="mm")
        if T > 3.3:
            glow_text(d, im, (W / 2, 690), str(v2), F(ANTON, 200), YEL, glow=YEL)
            d.text((W / 2, 830), "COM CONTAMINAÇÃO SIGNIFICATIVA", font=F(SANS, 42), fill=GRY, anchor="mm")
    elif kind == "memorial":
        d.text((W / 2, 230), "OUTUBRO DE 1987", font=F(MONO, 44), fill=GRY, anchor="mm")
        names = ["Leide das Neves Ferreira", "Maria Gabriela Ferreira", "Israel Baptista dos Santos", "Admilson Alves de Souza"]
        for k, n in enumerate(names):
            a = min(1, max(0, (T - 0.8 - k * 1.4) / 0.8))
            if a > 0: d.text((W / 2, 400 + k * 120), n, font=F(SERIF, 70), fill=tuple(int(c * a) for c in WHT) + (255,), anchor="mm")
        d.line([(W / 2 - 160, 905), (W / 2 + 160, 905)], fill=(90, 95, 105), width=2)
    elif kind == "halflife":
        x0, x1, y0, y1 = 260, 1700, 280, 850
        d.text((W / 2, 185), "MEIA-VIDA DO CÉSIO-137: ~30 ANOS", font=F(ANTON, 72), fill=WHT, anchor="mm")
        d.line([(x0, y1), (x1, y1)], fill=GRY, width=3); d.line([(x0, y0), (x0, y1)], fill=GRY, width=3)
        yrs = list(range(1987, 2288, 30))
        for k, yv in enumerate(yrs):
            x = x0 + (x1 - x0) * k / (len(yrs) - 1)
            d.line([(x, y1), (x, y1 + 12)], fill=GRY, width=2)
            if k % 2 == 0 or k == len(yrs) - 1: d.text((x, y1 + 40), str(yv), font=F(SANS, 30), fill=GRY, anchor="mm")
        for pc in (100, 50, 25):
            y = y1 - (y1 - y0) * pc / 100; d.text((x0 - 20, y), f"{pc}%", font=F(SANS, 30), fill=GRY, anchor="rm")
            d.line([(x0, y), (x1, y)], fill=(30, 40, 58), width=1)
        prog = ease(min(1, T / 7)); n = int(400 * prog)
        pts = [(x0 + (x1 - x0) * j / 400, y1 - (y1 - y0) * 0.5 ** (10 * j / 400)) for j in range(n + 1)]
        if len(pts) > 1:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(pts, fill=CYAN + (255,), width=10)
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(im).line(pts, fill=CYAN, width=5)
            yr = 1987 + 300 * n / 400; pct = 100 * 0.5 ** (10 * n / 400)
            xe, ye = pts[-1]; d = ImageDraw.Draw(im); d.ellipse([xe - 10, ye - 10, xe + 10, ye + 10], fill=YEL)
            d.text((xe + 20, ye - 40), f"{int(yr)} · {pct:.1f}%", font=F(SANS, 36), fill=YEL, anchor="lm" if xe < 1400 else "rm")
        if T > 4: d.text((W / 2, 945), "HOJE (2026): AINDA RESTA CERCA DE 40% DA RADIOATIVIDADE ORIGINAL", font=F(SANS, 34), fill=WHT, anchor="mm")
    elif kind == "ines":
        d.text((W / 2, 200), "ESCALA INTERNACIONAL DE EVENTOS NUCLEARES (INES)", font=F(ANTON, 60), fill=WHT, anchor="mm")
        cols = [(60, 140, 90), (90, 170, 80), (150, 190, 60), (220, 200, 40), (250, 160, 30), (250, 110, 30), (235, 70, 40), (210, 30, 40)]
        for k in range(8):
            a = min(1, max(0, (T - k * 0.35) / 0.4)); x = 300 + k * 170; hh = 80 + k * 70
            if a > 0:
                d.rectangle([x, 900 - hh * a, x + 130, 900], fill=cols[k]); d.text((x + 65, 940), str(k), font=F(ANTON, 50), fill=WHT, anchor="mm")
        if T > 3.2:
            x = 300 + 5 * 170 + 65; glow_text(d, im, (x, 900 - 430 - 70), "GOIÂNIA 1987", F(ANTON, 54), YEL, glow=YEL, r=10)
            d.polygon([(x - 18, 900 - 430 - 30), (x + 18, 900 - 430 - 30), (x, 900 - 430 - 6)], fill=YEL)
        if T > 4.6:
            x = 300 + 7 * 170 + 65; d.text((x, 900 - 570 + 50), "CHERNOBYL", font=F(ANTON, 26), fill=WHT, anchor="mm")
            d.text((x, 900 - 570 + 85), "FUKUSHIMA", font=F(ANTON, 26), fill=WHT, anchor="mm")
    elif kind in ("map_go", "map_rio", "map_abadia"):
        return mapa(kind, T)
    elif kind == "end":
        radsym(d, W / 2, 400, 110, YEL)
        d.text((W / 2, 640), "INSCREVA-SE", font=F(ANTON, 110), fill=WHT, anchor="mm")
        d.text((W / 2, 750), "toda semana, uma história real que parece mentira", font=F(SANSR, 40), fill=GRY, anchor="mm")
    return im.convert("RGB")

GEO = json.load(open(f"{ROOT}/work/brasil.json"))
CITIES = {"GOIÂNIA": (-49.264, -16.686), "RIO DE JANEIRO": (-43.173, -22.907), "ABADIA DE GOIÁS": (-49.437, -16.757), "BRASÍLIA": (-47.88, -15.79)}
def polys(geom):
    cs = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [p[0] for p in cs]
BR = polys(GEO["br"]); NB = [q for g in GEO["nb"] for q in polys(g)]
def proj(view, lon, lat):
    cx, cy, sc = view; k = math.cos(math.radians(-15))
    return (W / 2 + (lon - cx) * k * sc, H / 2 - (lat - cy) * sc)
def pin(d, im, xy, label, t, col=YEL, right=True):
    x, y = xy; r = 14 + 10 * (0.5 + 0.5 * math.sin(t * 5))
    d.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], outline=col + (90,), width=3)
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col)
    glow_text(d, im, (x + (30 if right else -30), y), label, F(ANTON, 52), WHT, anchor="lm" if right else "rm", glow=(0, 0, 0), r=8)
def mapa(kind, T):
    im = GBG.copy().convert("RGBA")
    if kind in ("map_go", "map_rio"): T = max(0, T - 3.0)  # começa depois da cartela do capítulo
    if kind == "map_go":
        z = ease(min(1, max(0, (T - 0.6) / 2.6))); view = (-53 + (-49.26 + 53) * z, -14.5 + (-16.69 + 14.5) * z, 24 + (70 - 24) * z)
    elif kind == "map_rio":
        view = (-46.3, -19.8, 70)
    else:
        view = (-49.35, -16.72, 2600)
    d = ImageDraw.Draw(im)
    for q in NB: d.polygon([proj(view, *p) for p in q], fill=(18, 26, 40), outline=(40, 52, 72))
    a = min(1, T / 0.8)
    for q in BR: d.polygon([proj(view, *p) for p in q], fill=(int(28 * a), int(44 * a), int(70 * a)), outline=(int(90 * a), int(160 * a), int(220 * a)))
    if kind == "map_go":
        if T > 0.4: pin(d, im, proj(view, *CITIES["GOIÂNIA"]), "GOIÂNIA · GO", T)
        if T < 1.2: d.text((W / 2, 190), "BRASIL", font=F(ANTON, 70), fill=(150, 170, 200), anchor="mm")
    elif kind == "map_rio":
        g = proj(view, *CITIES["GOIÂNIA"]); r = proj(view, *CITIES["RIO DE JANEIRO"])
        pin(d, im, g, "GOIÂNIA", T, right=False)
        prog = ease(min(1, max(0, (T - 0.3) / 1.6)))
        pts = []
        for j in range(int(60 * prog) + 1):
            u = j / 60; mx = g[0] + (r[0] - g[0]) * u; my = g[1] + (r[1] - g[1]) * u - math.sin(math.pi * u) * 140
            pts.append((mx, my))
        for j in range(0, len(pts) - 1, 2): d.line([pts[j], pts[j + 1]], fill=CYAN, width=6)
        if prog >= 1: pin(d, im, r, "RIO DE JANEIRO", T, col=CYAN)
        if T > 2.0: d.text((W / 2, 920), "Hospital Naval Marcílio Dias", font=F(SANSR, 44), fill=WHT, anchor="mm")
    else:
        g = proj(view, *CITIES["GOIÂNIA"]); ab = proj(view, *CITIES["ABADIA DE GOIÁS"])
        d.ellipse([g[0] - 230, g[1] - 170, g[0] + 230, g[1] + 170], fill=(30, 46, 72), outline=(70, 110, 160), width=3)
        pin(d, im, g, "GOIÂNIA", T)
        prog = ease(min(1, max(0, (T - 0.8) / 1.8)))
        e = (g[0] + (ab[0] - g[0]) * prog, g[1] + (ab[1] - g[1]) * prog)
        d.line([g, e], fill=YEL, width=5)
        if prog >= 1:
            pin(d, im, ab, "ABADIA DE GOIÁS", T, col=(255, 120, 60), right=False)
            mx, my = (g[0] + ab[0]) / 2, (g[1] + ab[1]) / 2
            d.text((mx, my + 50), "CERCA DE 20 KM", font=F(ANTON, 48), fill=YEL, anchor="mm")
            radsym(d, ab[0], ab[1] - 120, 40, YEL)
    return im.convert("RGB")

def date_overlay(f, text, T):
    """máquina de escrever no canto inferior esquerdo"""
    n = min(len(text), int(T / 0.07)); t = text[:n] + ("▌" if int(T * 2) % 2 == 0 else " ")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([0, H - 230, W, H], fill=(0, 0, 0, 0))
    font = F(MONO, 64 if len(text) > 6 else 110)
    d.text((110, H - 210), t, font=font, fill=WHT + (255,), anchor="ls")
    d.rectangle([110, H - 185, 110 + min(560, 18 * n + 40), H - 179], fill=YEL + (255,))
    f = f.convert("RGBA"); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([0, H - 300, W, H], fill=(0, 0, 0, 120)); f.alpha_composite(sh.filter(ImageFilter.GaussianBlur(60)))
    f.alpha_composite(lay); return f.convert("RGB")

def lower_third(cap, cred, a):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f1, f2 = F(SANS, 36), F(SANSR, 24); w = max(d.textlength(cap, font=f1), d.textlength(cred, font=f2)) + 230
    x, y = 80, H - 300
    d.rectangle([x, y, x + w, y + 112], fill=(8, 12, 20, int(215 * a)))
    d.rectangle([x, y, x + 8, y + 112], fill=YEL + (int(255 * a),))
    d.rectangle([x + 34, y + 22, x + 160, y + 54], fill=YEL + (int(255 * a),))
    d.text((x + 97, y + 38), "FOTO REAL", font=F(SANS, 20), fill=(10, 10, 10, int(255 * a)), anchor="mm")
    d.text((x + 178, y + 38), cap, font=f1, fill=WHT + (int(255 * a),), anchor="lm")
    d.text((x + 36, y + 84), cred, font=f2, fill=GRY + (int(255 * a),), anchor="lm")
    return lay

def card_img(c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 165)))
    if c[0] == "title":
        radsym(d, W / 2, 300, 70, YEL)
        glow_text(d, im, (W / 2, 500), "O BRILHO AZUL", F(ANTON, 170), WHT, r=22)
        d = ImageDraw.Draw(im); d.text((W / 2, 640), "o acidente com o césio-137 em Goiânia", font=F(SANSR, 50), fill=GRY, anchor="mm")
    else:
        d.text((W / 2, 430), c[3], font=F(MONO, 40), fill=YEL, anchor="mm")
        d.rectangle([W / 2 - 70, 470, W / 2 + 70, 476], fill=YEL)
        s = 130
        while d.textlength(c[4], font=F(ANTON, s)) > 1600: s -= 6
        glow_text(d, im, (W / 2, 590), c[4], F(ANTON, s), WHT, r=16)
    return im
CARDS = [(c, card_img(c)) for c in cards]

XF = 0.6
LB = 110
def render_shot(s, t):
    a, b, pl, idx = s; T = t - a; p = (t - a) / max(0.1, b - a + XF)
    if pl[0] == "ai": return kb(get(pl[1], load_ai, pl[1]), idx, p, pl[2] if len(pl) > 2 else 0)
    if pl[0] == "real": return kb(get(pl[1], load_real, pl[1]), idx, p * 0.6)
    if pl[0] == "gfx":
        if pl[1] == "date":  # data por cima do plano anterior/próximo de IA do mesmo segmento
            f = kb(get(pl[3], load_ai, pl[3]), idx + 1, p); f = ImageEnhance.Brightness(f).enhance(0.7)
            return date_overlay(f, pl[2], T)
        return gfx(pl[1], pl[2:], p, T)

def frame(t):
    j = max(0, np.searchsorted([s[0] for s in shots], t, side="right") - 1); s = shots[j]
    f = render_shot(s, t)
    if j > 0 and t - s[0] < XF: f = Image.blend(render_shot(shots[j - 1], t), f, ease((t - s[0]) / XF))
    if s[2][0] == "real" and not any(c[1] - 0.5 <= t < c[1] + c[2] + 0.3 for c in cards):
        a = min(1, (t - s[0] - 0.6) / 0.4, (s[1] - t) / 0.4)
        if a > 0: f = f.convert("RGBA"); f.alpha_composite(lower_third(s[2][2], s[2][3], a)); f = f.convert("RGB")
    for c, im in CARDS:
        if c[1] <= t < c[1] + c[2]:
            al = min(1, (t - c[1]) / 0.5, (c[1] + c[2] - t) / 0.5)
            ov = im if al >= 1 else Image.fromarray((np.array(im) * np.array([1, 1, 1, al])).astype(np.uint8))
            f = f.convert("RGBA"); f.alpha_composite(ov); f = f.convert("RGB")
    dd = ImageDraw.Draw(f); dd.rectangle([0, 0, W, LB], fill=(0, 0, 0)); dd.rectangle([0, H - LB, W, H], fill=(0, 0, 0))  # tarjas de cinema
    if t < 1.2: f = Image.blend(Image.new("RGB", (W, H)), f, t / 1.2)
    if t > DUR - 2: f = Image.blend(Image.new("RGB", (W, H)), f, max(0, (DUR - t) / 2))
    return f

if os.environ.get("PREVIEW"):
    for x in map(float, os.environ["PREVIEW"].split(",")): frame(x).save(f"{WK}/prev_{x:06.1f}.png")
    print("CAPS", [(c[3] if c[0] == "cap" else "TITULO", f"{int(c[1]//60):02d}:{int(c[1]%60):02d}") for c in cards])
    print([(round(s[0], 1), s[2][0], s[2][1][-12:] if isinstance(s[2][1], str) else s[2][1]) for s in shots][:80]); sys.exit()

# ---------------- áudio: narração deslocada + trilha + sound design ----------------
SR = 44100
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{WK}/voz.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
vox = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
N = int((DUR + 1) * SR); vo = np.zeros(N)
bounds = [0] + seg_start[1:] + [len(vox) / SR]
for i in range(len(SEGS)):
    a0 = int((bounds[i] if i else 0) * SR); b0 = int(bounds[i + 1] * SR); d0 = int((bounds[i] + shift[i]) * SR) if i else int(shift[0] * SR)
    chunk = vox[a0:b0].copy(); fl = min(len(chunk), 300); chunk[:fl] *= np.linspace(0, 1, fl); chunk[-fl:] *= np.linspace(1, 0, fl)
    vo[d0:d0 + len(chunk)] += chunk[:N - d0]
tt = np.arange(N) / SR
if not os.path.exists(f"{WK}/trilha_full.wav"):
    subprocess.run(["python3", f"{ROOT}/tools/trilha_piano.py", f"{WK}/trilha_full.wav", str(DUR + 1)], check=True)
_m = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{WK}/trilha_full.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
MUSIC = np.frombuffer(_m, np.int16).astype(np.float32) / 32768
def hz(m): return 440 * 2 ** ((m - 69) / 12)
mus = np.zeros(N); L = 10.0
chords = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]
for k in range(int(DUR / L) + 2):
    s0 = int(k * L * SR); n = min(int((L + 4) * SR), N - s0)
    if n <= 0: break
    x = np.arange(n) / SR; env = np.minimum(1, x / 3.5) * np.minimum(1, (L + 4 - x) / 3.5)
    pad = sum(np.sin(2 * np.pi * hz(m) * x + q) + 0.4 * np.sin(2 * np.pi * hz(m) * 1.003 * x) for q, m in enumerate(chords[k % 4]))
    mus[s0:s0 + n] += 0.045 * pad * env + 0.12 * np.sin(2 * np.pi * hz(chords[k % 4][0] - 12) * x) * env
    for q in range(4):
        p0 = s0 + int((1.5 + q * 2.3) * SR); pn = int(2.5 * SR)
        if p0 + pn < N:
            y = np.arange(pn) / SR; m = chords[k % 4][(q * 3 + k) % 4] + 24
            mus[p0:p0 + pn] += 0.035 * np.sin(2 * np.pi * hz(m) * y) * np.exp(-y * 2.2)
mus = np.zeros(N); mus[:min(N, len(MUSIC))] = MUSIC[:N]; mus /= np.abs(mus).max() + 1e-9
fx = np.zeros(N); rng = np.random.default_rng(3)
def add(at, x):
    s0 = int(at * SR)
    if 0 <= s0 < N: fx[s0:s0 + len(x)] += x[:N - s0]
def boom():
    y = np.arange(int(3 * SR)) / SR; return 0.9 * np.sin(2 * np.pi * (32 + 45 * np.exp(-y * 4)) * y) * np.exp(-y * 1.4)
def whoosh(d=1.2):
    n = int(d * SR); x = np.convolve(rng.standard_normal(n), np.ones(40) / 40, "same"); return 0.5 * x * np.sin(np.pi * np.arange(n) / n) ** 3 / (np.abs(x).max() + 1e-9)
def click(a=0.25):
    n = int(0.012 * SR); return a * rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 600)
for c in cards: add(c[1], boom()); add(c[1] - 0.6, whoosh())
for s in shots:
    if s[2][0] == "gfx" and s[2][1] == "date":
        for k in range(len(s[2][2])):
            if s[2][2][k] != " ": add(s[0] + k * 0.07, click(0.18))
    if s[2][0] == "real": add(s[0] - 0.3, whoosh(0.8) * 0.5)
for i in GEIGER_SEGS:  # contador Geiger: estalos aleatórios acelerando
    a0 = seg_v[i]; b0 = min(seg_end[i], a0 + 9)
    tcur = a0
    while tcur < b0:
        rate = 3 + 25 * ((tcur - a0) / (b0 - a0)) ** 2; tcur += rng.exponential(1 / rate); add(tcur, click(0.35))
fx /= np.abs(fx).max() + 1e-9
duck = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.5 * SR)) / int(0.5 * SR), "same")
intro = np.clip(1.0 - (tt - seg_v[5] + 2) / 3, 0, 1)  # trilha mais alta na apresentação do caso
lvl = 0.34 - 0.17 * np.clip(duck * 3, 0, 1) + 0.12 * intro
mix = vo * 1.0 + mus * lvl + fx * 0.18
fo = int(2.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.clip(mix / (np.abs(mix).max() + 1e-9) * 0.92, -1, 1)
w = wave.open(f"{WK}/mix.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()

# ---------------- encode ----------------
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", f"{WK}/mix.wav", "-vf", "vignette=PI/5,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.5",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                      "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    p.stdin.write(frame(n / FPS).tobytes())
    if n % 2400 == 0: print(f"{n/FPS/60:.1f} min", flush=True)
p.stdin.close(); p.wait()

# ---------------- capa nova (estilo próprio: sans pesada branca + brilho ciano + selo amarelo) ----------------
c = Image.open(f"{WK}/img/capa.png").convert("RGB").resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
c = ImageEnhance.Contrast(c).enhance(1.15).convert("RGBA")
g = Image.new("L", (1280, 1)); [g.putpixel((x, 0), int(215 * max(0, 1 - x / 820))) for x in range(1280)]
sh = Image.new("RGBA", (1280, 720), (4, 8, 16, 255)); sh.putalpha(g.resize((1280, 720))); c.alpha_composite(sh)
d = ImageDraw.Draw(c)
d.rounded_rectangle([50, 60, 440, 130], 12, fill=YEL); radsym(d, 92, 95, 26, (15, 15, 15))
d.text((130, 95), "GOIÂNIA, 1987", font=F(ANTON, 46), fill=(15, 15, 15), anchor="lm")
glow_text(d, c, (50, 290), "BRILHO", F(ANTON, 210), WHT, anchor="lm", r=18)
glow_text(d, c, (50, 500), "MORTAL", F(ANTON, 210), CYAN, anchor="lm", glow=CYAN, r=24)
c.convert("RGB").save(OUT.replace(".mp4", "_capa.jpg"), quality=93)
print("ok", OUT)
