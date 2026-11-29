"""Thumbnail: SPOT THE DIFFERENCE"""
import sys, os
out = sys.argv[1]; sys.argv = [sys.argv[0], "spot01"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_spot as P
from brgfx import *
W, H = 1280, 720
im = starfield(W, H, 19).copy()
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - 150) / H) ** 2)
g = Image.new("RGBA", (W, H), (255, 180, 50, 0)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
paste_c(im, gold_text("SPOT THE DIFFERENCE", F("anton", 118), stroke=3), W / 2, 95)
P.PZ["T"] = P.make_puzzle(7, 0)
a = P.scene("T", 0, 580, 400); b = P.scene("T", 1, 580, 400)
paste_c(im, a, 320, 440); paste_c(im, b, 960, 440)
P.circles(im, "T", 960, 440, 580, 400, 1, 5)
paste_c(im, text_img("ONLY 1% FIND THEM ALL!", F("anton", 64), fill=WHITE, stroke=5), W / 2, 680)
ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10)
im.convert("RGB").save(out, quality=95)
