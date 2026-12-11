"""3 thumbnails p/ Test & Compare: HOW OLD IS YOUR BRAIN?  uso: python3 thumb_brainage01.py <pasta_saida>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brgfx import *
W, H = 1280, 720
OUT = sys.argv[1]

def base(seed, cy=200):
    im = starfield(W, H, seed).copy()
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - cy) / H) ** 2)
    g = Image.new("RGBA", (W, H), (255, 180, 50, 0)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
    return im

def hb(e, sz, x, y, im):
    paste_c(im, halo(emoji(e, sz), sz // 9, (255, 120, 180), 0.6), x, y); paste_c(im, emoji(e, sz), x, y)

def frame(im): ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10); return im.convert("RGB")

# A — pergunta + cérebro + "AGE: ??"
im = base(41)
paste_c(im, gold_text("HOW OLD IS", F("anton", 120), stroke=3), 420, 140)
paste_c(im, text_img("YOUR BRAIN?", F("anton", 150), fill=WHITE, stroke=6), 440, 300)
hb("brain", 380, 1030, 330, im)
tag = rrect((520, 150), 75, (215, 30, 40, 255), (255, 255, 255, 255), 5)
paste_c(tag, text_img("AGE: ??", F("anton", 110), fill=WHITE, shadow=False), 260, 75); paste_c(im, tag, 420, 520)
paste_c(im, text_img("48 BRAIN TESTS", F("anton", 56), fill=GOLD_L, stroke=4), 420, 650)
frame(im).save(f"{OUT}/thumb_A.jpg", quality=95)

# B — exemplo de Stroop
im = base(43, 300)
paste_c(im, gold_text("WHAT COLOR IS IT?", F("anton", 104), stroke=3), W / 2, 90)
card = rrect((700, 330), 34, (16, 14, 20, 255), GOLD_L + (255,), 6)
paste_c(card, text_img("BLUE", F("anton", 250), fill=(235, 45, 55), shadow=False), 350, 165); paste_c(im, card, 450, 400)
hb("brain", 260, 1060, 300, im)
paste_c(im, text_img("BRAIN AGE TEST", F("anton", 64), fill=WHITE, stroke=5), 1060, 540)
paste_c(im, text_img("90% FAIL", F("anton", 64), fill=(255, 70, 70), stroke=5), 1060, 630)
frame(im).save(f"{OUT}/thumb_B.jpg", quality=95)

# C — desafio "ONLY GENIUSES"
im = base(47)
paste_c(im, gold_text("ONLY GENIUSES", F("anton", 140), stroke=3), W / 2, 120)
paste_c(im, text_img("GET 48/48", F("anton", 170), fill=WHITE, stroke=7), 460, 330)
hb("brain", 300, 1050, 330, im)
for k, (a, lab, on) in enumerate([("18", "GENIUS", True), ("50", "NEEDS COFFEE", False), ("90", "GRANDPA", False)]):
    b = rrect((380, 96), 48, GOLD_L + (255,) if on else (40, 36, 30, 255), GOLD + (255,), 4)
    ImageDraw.Draw(b).text((190, 48), f"AGE {a} • {lab}", font=F("anton", 38), anchor="mm", fill=(20, 12, 2) if on else WHITE)
    paste_c(im, b, 230 + k * 410, 600)
frame(im).save(f"{OUT}/thumb_C.jpg", quality=95)
print("ok")
