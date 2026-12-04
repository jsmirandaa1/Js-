"""Thumbnail: GUESS IN 0.1 SECONDS"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brgfx import *
W, H = 1280, 720
im = starfield(W, H, 31).copy()
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - 200) / H) ** 2)
g = Image.new("RGBA", (W, H), (255, 180, 50, 0)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
paste_c(im, gold_text("GUESS IN 0.1 SECONDS", F("anton", 112), stroke=3), W / 2, 95)
paste_c(im, text_img("DON'T BLINK!", F("anton", 74), fill=WHITE, stroke=5), W / 2, 200)
card = rrect((560, 400), 34, (20, 18, 24, 255), GOLD_L + (255,), 6)
e = Image.open(A + "e_tiger_3d.png").convert("RGBA").resize((300, 300), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
card.alpha_composite(e, (130, 50)); paste_c(im, card, 360, 480)
for k, t in enumerate(["A  LION", "B  TIGER", "C  LEOPARD", "D  CAT"]):
    b = rrect((420, 78), 39, (40, 36, 30, 255), GOLD + (255,), 4); ImageDraw.Draw(b).text((30, 39), t, font=F("anton", 46), anchor="lm", fill=WHITE)
    paste_c(im, b, 940, 330 + k * 98)
paste_c(im, emoji("eyes", 150), 1180, 220)
ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10)
im.convert("RGB").save(sys.argv[1], quality=95)
