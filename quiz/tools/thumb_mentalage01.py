"""3 thumbnails p/ Test & Compare: WHAT'S YOUR MENTAL AGE?  uso: python3 thumb_mentalage01.py <pasta_saida>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brgfx import *
W, H = 1280, 720
OUT = sys.argv[1]

def base(seed, cy=200, col=(255, 180, 50)):
    im = starfield(W, H, seed).copy()
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - cy) / H) ** 2)
    g = Image.new("RGBA", (W, H), col + (0,)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
    return im

def hb(e, sz, x, y, im, col=(255, 120, 180)):
    paste_c(im, halo(emoji(e, sz), sz // 9, col, 0.6), x, y); paste_c(im, emoji(e, sz), x, y)

def frame(im): ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10); return im.convert("RGB")

def tag(txt, w, h, fs, fill, tc=WHITE):
    t = rrect((w, h), h // 2, fill + (255,), (255, 255, 255, 255), 5)
    paste_c(t, text_img(txt, F("anton", fs), fill=tc, shadow=False), w / 2, h / 2); return t

# A — "WHAT'S YOUR MENTAL AGE?" bebê vs vovô
im = base(51)
paste_c(im, gold_text("WHAT'S YOUR", F("anton", 110), stroke=3), W / 2, 95)
paste_c(im, text_img("MENTAL AGE?", F("anton", 160), fill=WHITE, stroke=7), W / 2, 245)
hb("baby", 250, 240, 520, im, (120, 200, 255)); hb("old_man", 250, 1040, 520, im, (255, 200, 80))
paste_c(im, tag("18 OR 90?", 420, 130, 96, (215, 30, 40)), W / 2, 540)
frame(im).save(f"{OUT}/thumb_A.jpg", quality=95)

# B — idade com "??"
im = base(53, 360)
paste_c(im, gold_text("MENTAL AGE TEST", F("anton", 112), stroke=3), W / 2, 90)
hb("brain", 330, 330, 420, im)
paste_c(im, text_img("YOU ARE", F("anton", 80), fill=WHITE, stroke=5), 900, 300)
paste_c(im, tag("?? YEARS", 470, 160, 116, (215, 30, 40)), 900, 450)
paste_c(im, text_img("48 CHALLENGES", F("anton", 58), fill=GOLD_L, stroke=4), 900, 600)
frame(im).save(f"{OUT}/thumb_B.jpg", quality=95)

# C — "90% FAIL" + stroop
im = base(57, 300)
paste_c(im, gold_text("YOUR REAL MENTAL AGE", F("anton", 100), stroke=3), W / 2, 90)
card = rrect((620, 300), 34, (16, 14, 20, 255), GOLD_L + (255,), 6)
paste_c(card, text_img("GREEN", F("anton", 210), fill=(160, 80, 225), shadow=False), 310, 150); paste_c(im, card, 400, 400)
paste_c(im, text_img("WHAT COLOR?", F("anton", 64), fill=WHITE, stroke=5), 400, 620)
hb("exploding_head", 260, 1010, 330, im, (255, 160, 60))
paste_c(im, text_img("90% FAIL", F("anton", 84), fill=(255, 70, 70), stroke=6), 1010, 560)
frame(im).save(f"{OUT}/thumb_C.jpg", quality=95)
print("ok")
