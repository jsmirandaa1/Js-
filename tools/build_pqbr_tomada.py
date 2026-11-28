# "Por Que o Brasil?" – EP01: Por que a tomada brasileira é diferente?
# Motion graphics 100% originais (desenhados em PIL), voz Piper pt_BR "faber", trilha sintetizada.
# Uso:  WORK=/pasta/de/trabalho python3 tools/build_pqbr_tomada.py
#   WORK precisa ter: voz.mp3, voz_words.json (tools/asr.py) e Anton.ttf
import os, re, sys, json, math, wave, subprocess, difflib, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
WK = os.environ.get("WORK", f"{D}/../work/pqbr")
OUT = os.environ.get("OUT", f"{D}/../videos/pqbr_ep01_tomada.mp4")
ANTON = f"{WK}/Anton.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_X = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H, FPS = 1080, 1920, 30
DUR = 70.4

# ---------- identidade visual ----------
NAVY = (11, 23, 48); NAVY2 = (20, 40, 82); YEL = (255, 210, 63); GRN = (25, 195, 125)
WHT = (255, 255, 255); RED = (255, 77, 77); GRY = (150, 165, 190)

def F(s): return ImageFont.truetype(ANTON, s)
def I(s, x=False): return ImageFont.truetype(INTER_X if x and os.path.exists(INTER_X) else INTER, s)

def emoji(e, size):
    im = Image.new("RGBA", (300, 200), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((150, 100), e, font=ImageFont.truetype(EMOJI, 109), embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox()); s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def canvas(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def text_img(t, font, fill, stroke=0, sc=(0, 0, 0), maxw=None):
    if maxw:
        while font.getlength(t) > maxw: font = font.font_variant(size=font.size - 4)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t0, r, b = d0.textbbox((0, 0), t, font=font, stroke_width=stroke)
    im = canvas(r - l + 8, b - t0 + 8)
    ImageDraw.Draw(im).text((4 - l, 4 - t0), t, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return im

def shadow(im, r=18, op=140, off=(0, 14)):
    pad = r * 3; c = canvas(im.width + pad * 2, im.height + pad * 2)
    a = im.split()[3].point(lambda v: v * op // 255)
    s = Image.new("RGBA", im.size, (0, 0, 0, 255)); s.putalpha(a)
    c.alpha_composite(s, (pad + off[0], pad + off[1])); c = c.filter(ImageFilter.GaussianBlur(r))
    c.alpha_composite(im, (pad, pad)); return c

def pill(t, bg, fg=NAVY, size=64, padx=40, pady=22, em=None):
    ti = text_img(t, F(size), fg)
    e = emoji(em, int(size * 1.05)) if em else None
    w = ti.width + padx * 2 + (e.width + 18 if e else 0); h = ti.height + pady * 2
    im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg)
    x = padx
    if e: im.alpha_composite(e, (x, (h - e.height) // 2)); x += e.width + 18
    im.alpha_composite(ti, (x, (h - ti.height) // 2)); return im

def stack(items, gap=20):
    w = max(i.width for i in items); h = sum(i.height for i in items) + gap * (len(items) - 1)
    im = canvas(w, h); y = 0
    for i in items: im.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return im

def row(items, gap=30):
    h = max(i.height for i in items); w = sum(i.width for i in items) + gap * (len(items) - 1)
    im = canvas(w, h); x = 0
    for i in items: im.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return im

def big(t, col=WHT, size=150, maxw=960): return text_img(t, F(size), col, 10, NAVY, maxw)

# ---------- desenhos de tomadas ----------
def plate(S=460, kind="br", hl=None, label=None):
    """Espelho de tomada visto de frente. kind: br, us, eu, us3. hl: 'rebaixo' | 'terra'."""
    im = canvas(S, S); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], int(S * .16), fill=(244, 246, 250), outline=(200, 206, 218), width=6)
    c = S / 2
    if kind == "br":
        r = S * .34  # hexágono arredondado (rebaixo)
        pts = [(c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)) * .92) for a in range(0, 360, 60)]
        d.polygon(pts, fill=(205, 211, 222))
        rr = r * .86; pts2 = [(c + rr * math.cos(math.radians(a)), c + rr * math.sin(math.radians(a)) * .92) for a in range(0, 360, 60)]
        d.polygon(pts2, fill=(184, 191, 205))
        if hl == "rebaixo":
            d.line(pts + [pts[0]], fill=YEL, width=14, joint="curve")
        hr = S * .055
        for (x, y) in [(c - S * .19, c - S * .03), (c + S * .19, c - S * .03)]:
            d.ellipse([x - hr, y - hr, x + hr, y + hr], fill=(40, 44, 56))
        gx, gy = c, c + S * .13
        if hl == "terra":
            d.ellipse([gx - hr * 2.1, gy - hr * 2.1, gx + hr * 2.1, gy + hr * 2.1], outline=GRN, width=12)
        d.ellipse([gx - hr, gy - hr, gx + hr, gy + hr], fill=(40, 44, 56))
    elif kind in ("us", "us3"):
        for x in (c - S * .13, c + S * .13):
            d.rounded_rectangle([x - S * .025, c - S * .16, x + S * .025, c + S * .02], 6, fill=(40, 44, 56))
        if kind == "us3":
            d.chord([c - S * .06, c + S * .1, c + S * .06, c + S * .24], 180, 360, fill=(40, 44, 56))
            d.rectangle([c - S * .06, c + S * .17, c + S * .06, c + S * .24], fill=(40, 44, 56))
    elif kind == "eu":
        hr = S * .05
        for x in (c - S * .15, c + S * .15):
            d.ellipse([x - hr, c - hr, x + hr, c + hr], fill=(40, 44, 56))
    im = shadow(im)
    if label:
        im = stack([im, pill(label, YEL, NAVY, 44, 26, 14)], -30)
    return im

def plug(pin_w, label, sub, S=300):
    im = canvas(S, int(S * 1.25)); d = ImageDraw.Draw(im)
    c = S / 2
    for x in (c - S * .2, c + S * .2):
        d.rounded_rectangle([x - pin_w / 2, 0, x + pin_w / 2, S * .42], int(pin_w / 2), fill=(205, 210, 220), outline=(150, 156, 170), width=3)
    d.rounded_rectangle([c - pin_w / 2, S * .1, c + pin_w / 2, S * .42], int(pin_w / 2), fill=(205, 210, 220), outline=(150, 156, 170), width=3)
    d.rounded_rectangle([S * .08, S * .38, S * .92, S * 1.0], 40, fill=(245, 247, 250), outline=(200, 206, 218), width=5)
    d.rounded_rectangle([c - S * .12, S * .98, c + S * .12, S * 1.25], 20, fill=(60, 64, 78))
    return stack([shadow(im), big(label, YEL, 120), text_img(sub, I(46), WHT, maxw=480)], 10)

def stamp(t, sub, col=RED, rot=-9):
    ti = text_img(t, F(190), col, maxw=820); si = text_img(sub, F(80), WHT, 6, NAVY)
    w = max(ti.width, si.width) + 120; h = ti.height + si.height + 110
    im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], 34, outline=col, width=18)
    im.alpha_composite(ti, ((w - ti.width) // 2, 40)); im.alpha_composite(si, ((w - si.width) // 2, 50 + ti.height))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)

def logo(size=1.0):
    a = text_img("POR QUE O BRASIL", F(int(70 * size)), WHT)
    q = text_img("?", F(int(92 * size)), YEL)
    return row([a, q], 6)

def doc_card():
    w, h = 560, 660; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=(248, 249, 252))
    d.rectangle([0, 0, w, 120], fill=GRN); d.rounded_rectangle([0, 0, w - 1, 140], 30, fill=GRN); d.rectangle([0, 110, w, 140], fill=(248, 249, 252))
    d.text((w / 2, 64), "NORMA INTERNACIONAL", font=F(50), fill=WHT, anchor="mm")
    d.text((w / 2, 220), "IEC 60906-1", font=F(96), fill=NAVY, anchor="mm")
    d.text((w / 2, 300), "1986", font=I(54, True), fill=(90, 100, 120), anchor="mm")
    for k in range(5):
        y = 380 + k * 46; d.rounded_rectangle([60, y, w - 60 - (k % 2) * 120, y + 18], 9, fill=(214, 220, 232))
    pi = plate(150, "br"); im.alpha_composite(pi, (w - pi.width + 30, h - pi.height + 40))
    return shadow(im)

def bagunca():
    im = canvas(1000, 760)
    for kind, x, y, r in [("us", 40, 40, -14), ("eu", 520, 10, 10), ("us3", 300, 330, 7), ("eu", 640, 380, -18), ("us", -10, 420, 16)]:
        p = plate(300, kind).rotate(r, expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (x, y))
    return im

# ---------- legenda: alinha a fala (Whisper) com o texto exato do roteiro ----------
DISP = """Por que a tomada brasileira é diferente de todas as outras do mundo? A resposta é mais estranha do que você imagina.
Até o começo dos anos 2000, o Brasil era uma bagunça. Tinha pino chato americano, pino redondo europeu, tomada de dois furos, de três furos… E o adaptador virou item de sobrevivência.
Aí, em 2002, a ABNT resolveu arrumar a casa. E em vez de inventar um padrão do zero, pegou um modelo internacional, criado nos anos 80 pra ser a tomada do mundo inteiro.
O detalhe é que o mundo nunca adotou. A Europa ignorou. Os Estados Unidos ignoraram. E o Brasil foi praticamente o único país a levar isso a sério.
Mas o formato tem motivo. O rebaixo em volta impede que o seu dedo encoste no pino com energia. O terceiro pino é o fio terra, que protege contra choque. E existem dois tamanhos de pino: o fino, pra até 10 ampères, e o grosso, pra aparelho mais potente, tipo micro-ondas e ar-condicionado.
Em 2011, o padrão virou obrigatório nas lojas. E foi assim que o brasileiro ganhou uma das tomadas mais seguras… e a mais xingada do planeta.
Segue o canal, porque aqui eu explico por que o Brasil é assim. E comenta qual pergunta você quer que eu responda no próximo vídeo."""

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)

def align(words, disp):
    wt = [w for w in words if norm(w[2])]; dt = disp.split()
    sm = difflib.SequenceMatcher(None, [norm(w[2]) for w in wt], [norm(t) for t in dt], autojunk=False)
    out = [None] * len(dt)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(j2 - j1): out[j1 + k] = (wt[i1 + k][0], wt[i1 + k][1])
        elif op == "replace":
            a, b = wt[i1][0], wt[i2 - 1][1]; L = [len(norm(t)) + 1 for t in dt[j1:j2]]; tot = sum(L); acc = 0
            for k, l in enumerate(L):
                out[j1 + k] = (a + (b - a) * acc / tot, a + (b - a) * (acc + l) / tot); acc += l
    for j in range(len(dt)):  # inseridos sem fala correspondente
        if out[j] is None:
            p = out[j - 1][1] if j else 0; out[j] = (p, p + 0.15)
    return [(a, b, t) for (a, b), t in zip(out, dt)]

def chunks(tok):
    ev, cur = [], []
    for x in tok:
        cur.append(x); txt = " ".join(y[2] for y in cur)
        if len(txt) >= 12 or len(cur) >= 3 or re.search(r"[,.?!:…]$", x[2]):
            ev.append([cur[0][0], cur[-1][1], txt]); cur = []
    if cur: ev.append([cur[0][0], cur[-1][1], " ".join(y[2] for y in cur)])
    for j in range(len(ev)):
        nxt = ev[j + 1][0] if j + 1 < len(ev) else DUR
        ev[j][1] = min(ev[j][1] + 0.35, nxt)
        if nxt - ev[j][1] < 0.3: ev[j][1] = nxt
    return ev

HL = {"TOMADA", "BRASILEIRA", "DIFERENTE", "MUNDO", "ESTRANHA", "2000", "BAGUNÇA", "ADAPTADOR", "SOBREVIVÊNCIA", "2002", "ABNT",
      "INTERNACIONAL", "80", "NUNCA", "EUROPA", "UNIDOS", "ÚNICO", "MOTIVO", "REBAIXO", "DEDO", "TERRA", "CHOQUE", "DOIS", "FINO",
      "10", "AMPÈRES", "GROSSO", "2011", "OBRIGATÓRIO", "SEGURAS", "XINGADA", "SEGUE", "BRASIL", "COMENTA", "PERGUNTA"}

def at(t): return f"0:{int(t // 60):02d}:{t % 60:05.2f}"
def fmt(x):
    o = []
    for w in x.upper().split():
        core = re.sub(r"[,.?!:…]", "", w)
        o.append("{\\c&H3FD2FF&}" + w + "{\\c&HFFFFFF&}" if core in HL else w)
    return " ".join(o)

words = json.load(open(f"{WK}/voz_words.json"))
TOK = align(words, DISP)
def T(word, n=1):
    """tempo de início da n-ésima ocorrência de uma palavra do roteiro"""
    c = 0
    for a, b, t in TOK:
        if norm(t) == norm(word):
            c += 1
            if c == n: return a
    raise KeyError(word)

ev = chunks(TOK)
lines = [f"Dialogue: 0,{at(a)},{at(b)},Cap,,0,0,0,,{{\\pos(540,1560)\\fscx72\\fscy72\\t(0,80,\\fscx104\\fscy104)\\t(80,140,\\fscx100\\fscy100)}}{fmt(x)}" for a, b, x in ev]
open(f"{WK}/caps.ass", "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,108,&H00FFFFFF,&H00FFFFFF,&H00301709,&HA0000000,0,0,0,0,100,100,1,0,1,9,5,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n")

# ---------- cenas: (imagem, x_centro, y_centro, entra, sai, pop_sfx) ----------
t_ate, t_bag, t_tinha = T("Até"), T("bagunça."), T("Tinha")
t_us, t_eu, t_2f, t_3f, t_ad = T("pino"), T("pino", 2), T("dois"), T("três"), T("adaptador")
t_ai, t_2002, t_abnt, t_casa = T("Aí,"), T("2002,"), T("ABNT"), T("casa.")
t_vez, t_intl, t_80, t_mundo3 = T("vez"), T("internacional,"), T("80"), T("mundo", 2)
t_det, t_eur, t_eua, t_br = T("detalhe"), T("Europa"), T("Estados"), T("Brasil", 2)
t_mas, t_reb, t_dedo = T("Mas"), T("rebaixo"), T("dedo")
t_terc, t_terra, t_choq = T("terceiro"), T("terra,"), T("choque.")
t_exis, t_fino, t_gros, t_tipo = T("existem"), T("fino,"), T("grosso,"), T("tipo")
t_2011, t_foi, t_seg, t_xing = T("2011,"), T("foi", 2), T("seguras…"), T("xingada")
t_cta, t_com = T("Segue"), T("comenta")
END = DUR

E = []
def add(im, x, y, a, b, pop=True): E.append((im, x, y, a, b, pop))

# 1. gancho
add(stack([big("POR QUE A TOMADA", WHT, 120), big("BRASILEIRA", YEL, 160), big("É ASSIM?", WHT, 140)], 0), 540, 360, 0.0, t_ate)
add(plate(520, "br"), 540, 900, 0.15, t_ate)
for k, (x, y, r) in enumerate([(220, 700, -15), (870, 760, 12), (230, 1150, 8), (860, 1180, -10)]):
    add(text_img("?", F(170), YEL if k % 2 == 0 else GRN, 8, NAVY).rotate(r, expand=True), x, y, 3.8 + k * 0.18, t_ate)
# 2. anos 2000 / bagunça
add(stack([pill("ANOS 2000", YEL, NAVY, 80), big("BAGUNÇA", RED, 190)], 30), 540, 420, t_ate, t_tinha)
add(bagunca(), 540, 1000, t_bag - 0.4, t_tinha)
# 3. tipos de tomada
add(big("TINHA DE TUDO", WHT, 110), 540, 260, t_tinha, t_ai)
add(plate(330, "us", label="PINO CHATO"), 290, 640, t_us, t_ai)
add(plate(330, "eu", label="PINO REDONDO"), 790, 640, t_eu, t_ai)
add(plate(330, "eu", label="2 FUROS"), 290, 1100, t_2f, t_ai)
add(plate(330, "us3", label="3 FUROS"), 790, 1100, t_3f, t_ai)
add(stack([emoji("🔌", 120), pill("ADAPTADOR = SOBREVIVÊNCIA", GRN, WHT, 54)], 10), 540, 1340, t_ad, t_ai)
# 4. 2002 ABNT
add(big("2002", YEL, 300), 540, 520, t_2002 - 0.1, t_vez)
add(pill("ABNT", WHT, NAVY, 110, 60, 30), 540, 860, t_abnt, t_vez)
add(stack([emoji("🧹", 150), big("ARRUMAR A CASA", WHT, 100)], 10), 540, 1170, t_casa - 0.3, t_vez)
# 5. norma internacional
add(big("SEM INVENTAR DO ZERO", WHT, 96), 540, 260, t_vez, t_det)
add(doc_card(), 540, 820, t_intl - 0.3, t_det)
add(pill("A TOMADA DO MUNDO", YEL, NAVY, 66, em="🌍"), 540, 1260, t_mundo3 - 0.6, t_det)
# 6. ninguém adotou
add(big("O MUNDO NUNCA ADOTOU", WHT, 100), 540, 280, t_det, t_mas)
for k, (fl, nome, ok, tt) in enumerate([("🇪🇺", "EUROPA", False, t_eur), ("🇺🇸", "EUA", False, t_eua), ("🇧🇷", "BRASIL", True, t_br)]):
    y = 560 + k * 300
    add(row([emoji(fl, 170), big(nome, WHT, 120), emoji("✅" if ok else "❌", 130)], 40), 540, y, tt - 0.1, t_mas)
add(pill("PRATICAMENTE O ÚNICO", GRN, WHT, 64), 540, 1390, T("praticamente") , t_mas)
# 7. rebaixo
add(big("TEM MOTIVO", YEL, 150), 540, 290, t_mas, t_terc)
add(plate(600, "br", hl="rebaixo"), 540, 860, t_mas + 0.3, t_terc)
add(emoji("👆", 170).rotate(25, expand=True), 820, 1170, t_dedo - 0.2, t_terc)
add(pill("PROTEGE O DEDO", YEL, NAVY, 64, em="🛡️"), 540, 1340, t_reb, t_terc)
# 8. terra
add(stack([big("TERCEIRO PINO", WHT, 110), big("= FIO TERRA", GRN, 130)], 0), 540, 330, t_terc, t_exis)
add(plate(600, "br", hl="terra"), 540, 860, t_terc, t_exis, False)
add(pill("CONTRA CHOQUE", RED, WHT, 70, em="⚡"), 540, 1340, t_choq - 0.4, t_exis)
# 9. dois tamanhos
add(big("2 TAMANHOS DE PINO", WHT, 110), 540, 270, t_exis, t_2011)
add(plug(26, "10 A", "pino fino · 4 mm"), 290, 820, t_fino - 0.1, t_2011)
add(plug(42, "20 A", "pino grosso · 4,8 mm"), 790, 820, t_gros - 0.1, t_2011)
add(pill("MICRO-ONDAS · AR-CONDICIONADO", YEL, NAVY, 50, em="❄️"), 540, 1330, t_tipo, t_2011)
# 10. 2011
add(stamp("OBRIGATÓRIO", "2011"), 540, 820, t_2011, t_foi - 0.1)
# 11. segura x xingada
add(row([stack([emoji("🛡️", 200), big("MAIS SEGURA", GRN, 90, 450)], 20), stack([emoji("🤬", 200), big("MAIS XINGADA", RED, 90, 450)], 20)], 40),
    540, 820, t_foi, t_cta - 0.1)
# 12. CTA
add(logo(1.5), 540, 520, t_cta - 0.05, END)
add(pill("SEGUE O CANAL", YEL, NAVY, 90, em="🔔"), 540, 820, t_cta, END)
add(stack([emoji("👇", 150), pill("COMENTA SUA PERGUNTA", GRN, WHT, 70)], 10), 540, 1160, t_com, END)

SCENE_CUTS = [t_ate, t_tinha, t_ai, t_vez, t_det, t_mas, t_terc, t_exis, t_2011, t_foi, t_cta - 0.1]

# ---------- fundo ----------
bgW, bgH = W + 240, H + 240
bg = Image.new("RGB", (bgW, bgH), NAVY); px = np.array(bg).astype(np.float32)
yy, xx = np.mgrid[0:bgH, 0:bgW]
g = np.clip(1 - np.hypot(xx - bgW / 2, yy - bgH * .45) / (bgH * .7), 0, 1)[..., None]
px = px * (1 - g) + np.array(NAVY2, np.float32) * g
grid = ((xx % 80 < 2) | (yy % 80 < 2))[..., None]
px = np.where(grid, px * 0.82 + np.array([60, 90, 150]) * 0.18, px)
bg = Image.fromarray(px.clip(0, 255).astype(np.uint8)).convert("RGBA")
bar = canvas(W, H); bd = ImageDraw.Draw(bar)
lg = logo(0.62); bar.alpha_composite(lg, (540 - lg.width // 2, 70))
bd.rounded_rectangle([40, 1850, W - 40, 1862], 6, fill=(255, 255, 255, 40))

def ease(x): return 1 - (1 - x) ** 3
def frame(t):
    ox = int(120 + 60 * math.sin(t * 0.21)); oy = int(120 + 60 * math.cos(t * 0.17))
    f = bg.crop((ox, oy, ox + W, oy + H)).copy()
    for im, x, y, a, b, pop in E:
        if not (a <= t < b): continue
        k = min(1, (t - a) / 0.28); out = min(1, (b - t) / 0.15)
        s = (0.55 + 0.53 * ease(k) - 0.08 * max(0, (k - 0.7) / 0.3)) if k < 1 else 1.0
        s *= 1 + 0.012 * math.sin((t - a) * 2.2)  # respiração
        al = min(ease(k), out)
        if abs(s - 1) > 0.004:
            src = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        else: src = im
        if al < 0.999:
            src = src.copy(); src.putalpha(src.split()[3].point(lambda v: int(v * al)))
        dy = int((1 - ease(k)) * 40)
        f.alpha_composite(src, (int(x - src.width / 2), int(y - src.height / 2 + dy)))
    f.alpha_composite(bar)
    ImageDraw.Draw(f).rounded_rectangle([40, 1850, 40 + int((W - 80) * t / DUR), 1862], 6, fill=YEL)
    return f.convert("RGB")

if os.environ.get("PREVIEW"):
    for t in map(float, os.environ["PREVIEW"].split(",")): frame(t).save(f"{WK}/prev_{t:05.2f}.png")
    sys.exit()

frame(4.6).save(OUT.replace(".mp4", "_capa.png"))  # capa (sem legenda)
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{WK}/base.mp4"], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()

# ---------- trilha "curiosidade" (pizzicato + marimba) sintetizada, sem direitos autorais ----------
SR = 44100; N = int(SR * (DUR + 0.5))
def hz(m): return 440 * 2 ** ((m - 69) / 12)
mus = np.zeros(N); bpm = 100; beat = 60 / bpm
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]  # C Am F G
mel = [72, 76, 79, 76, 74, 72, 69, 72]
def pluck(s0, m, amp, dec=3.5, n=0.6):
    n = int(n * SR)
    if s0 + n > N: n = N - s0
    if n <= 0: return
    tt = np.arange(n) / SR; f0 = hz(m)
    x = (np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * 2 * f0 * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f0 * tt)) * np.exp(-tt * dec)
    x[:60] *= np.linspace(0, 1, 60); mus[s0:s0 + n] += amp * x
nb = int(DUR / (4 * beat)) + 1
for i in range(nb):
    ch = prog[i % 4]; s0 = int(i * 4 * beat * SR)
    for q in range(8):
        pluck(s0 + int(q * beat / 2 * SR), ch[q % 3] - 12 + (12 if q % 4 == 3 else 0), 0.16, 6)
    pluck(s0, ch[0] - 24, 0.35, 2.2, 1.6)
    for q in range(4):
        if (i + q) % 3 != 2: pluck(s0 + int(q * beat * SR), mel[(i * 4 + q) % 8], 0.10, 4.5)
    for q in range(4):  # shaker
        for e in (0, 0.5):
            h0 = s0 + int((q + e) * beat * SR); hn = int(0.04 * SR)
            if h0 + hn < N: mus[h0:h0 + hn] += np.diff(np.random.randn(hn + 1)) * np.exp(-np.arange(hn) / SR * 90) * 0.03
mus = np.convolve(mus, [0.6, 0.3, 0.1], "same"); mus /= np.abs(mus).max() + 1e-9
fo = int(1.5 * SR); mus[-fo:] *= np.linspace(1, 0, fo)

sfx = np.zeros(N)
def pop_(at_, amp=0.35):
    n = int(0.09 * SR); s0 = int(at_ * SR)
    if s0 + n > N: return
    tt = np.arange(n) / SR; sfx[s0:s0 + n] += amp * np.sin(2 * np.pi * (500 + 900 * np.exp(-tt * 60)) * tt) * np.exp(-tt * 45)
def whoosh(at_, dur=0.4, amp=0.35):
    n = int(dur * SR); s0 = max(0, int(at_ * SR) - n // 2); x = np.random.randn(n)
    x = np.convolve(x, np.ones(25) / 25, "same") * np.sin(np.pi * np.arange(n) / n) ** 2
    sfx[s0:s0 + n] += amp * x[:N - s0] / (np.abs(x).max() + 1e-9)
for _, _, _, a, _, pop in E:
    if pop: pop_(a)
for c in SCENE_CUTS: whoosh(c)
def wav(fn, x):
    x = np.clip(x, -1, 1); w = wave.open(fn, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
wav(f"{WK}/music.wav", mus * 0.9); wav(f"{WK}/sfx.wav", sfx / (np.abs(sfx).max() + 1e-9) * 0.7)

fc = (f"[0:v]ass={WK}/caps.ass:fontsdir={WK},format=yuv420p[v];"
      f"[2:a]volume=0.20[m];[1:a]asplit=2[vo][sc];[m][sc]sidechaincompress=threshold=0.05:ratio=5:attack=20:release=300[md];"
      f"[3:a]volume=0.45[fx];[vo]volume=1.1[vv];[vv][md][fx]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", f"{WK}/base.mp4", "-i", f"{WK}/voz.mp3", "-i", f"{WK}/music.wav",
                "-i", f"{WK}/sfx.wav", "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(DUR), "-r", str(FPS),
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
