"""Thumbnail: GUESS THE WORD BY EMOJIS"""
import sys, os
out = sys.argv[1]; sys.argv = [sys.argv[0], "emoji01"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_guess as G
from brgfx import *
W, H = 1280, 720
im = starfield(W, H, 23).copy()
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - 200) / H) ** 2)
g = Image.new("RGBA", (W, H), (255, 180, 50, 0)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
paste_c(im, gold_text("GUESS THE WORD", F("anton", 130), stroke=3), W / 2, 100)
paste_c(im, text_img("BY EMOJIS", F("anton", 74), fill=WHITE, stroke=5), W / 2, 210)
for k, (key, col, txt) in enumerate([("Sun+Blossom", (80, 200, 120), "SUNFLOWER"), ("Bat+Deciduous tree", (240, 60, 70), "???")]):
    card = rrect((560, 330), 34, col + (255,), (255, 255, 255, 255), 6); c = G.emoji_combo(key, 380)
    card.alpha_composite(c, ((560 - c.width) // 2, 40)); ImageDraw.Draw(card).text((280, 285), txt, font=F("anton", 64), anchor="mm", fill=WHITE, stroke_width=5, stroke_fill=(0, 0, 0))
    paste_c(im, card.rotate((-3, 3)[k], resample=Image.BICUBIC, expand=True), 330 + k * 620, 505)
ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10)
im.convert("RGB").save(out, quality=95)
