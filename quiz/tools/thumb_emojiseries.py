"""Thumbnails das séries de emoji: math01 / phrases01 / movies01. Uso: python3 thumb_emojiseries.py <lote> <saida>"""
import sys, os
lote, out = sys.argv[1], sys.argv[2]; sys.argv = [sys.argv[0], lote]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_guess as G
from brgfx import *
W, H = 1280, 720
im = starfield(W, H, 29).copy()
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 640) / W) ** 2 + ((yy - 200) / H) ** 2)
g = Image.new("RGBA", (W, H), (255, 180, 50, 0)); g.putalpha(Image.fromarray((np.clip(1 - r * 1.7, 0, 1) ** 2 * 110).astype(np.uint8))); im.alpha_composite(g)
if lote == "math01":
    paste_c(im, gold_text("ONLY GENIUSES", F("anton", 120), stroke=3), W / 2, 90)
    paste_c(im, text_img("CAN SOLVE THIS!", F("anton", 76), fill=WHITE, stroke=5), W / 2, 195)
    key = G.GD.LEVELS[1][2][0][0]; m = G.math_img(key, 330, False)
    card = rrect((m.width + 80, m.height + 60), 34, (30, 26, 18, 245), GOLD_L + (255,), 6); card.alpha_composite(m, (40, 30))
    paste_c(im, card, W / 2 - 170, 470); paste_c(im, text_img("95% GET", F("anton", 74), fill=(255, 90, 90), stroke=4), 1030, 420); paste_c(im, text_img("IT WRONG!", F("anton", 74), fill=(255, 90, 90), stroke=4), 1030, 510)
else:
    t1, t2 = ("GUESS THE PHRASE", "BY EMOJIS") if lote == "phrases01" else ("GUESS THE MOVIE", "BY EMOJIS")
    cards = [("Puzzle piece+Shortcake", (80, 200, 120), "PIECE OF CAKE"), ("Cloud with rain+Cat+Dog", (240, 60, 70), "???")] if lote == "phrases01" else \
            [("Lion+Crown", (80, 200, 120), "THE LION KING"), ("Shark+Tornado", (240, 60, 70), "???")]
    paste_c(im, gold_text(t1, F("anton", 128), stroke=3), W / 2, 100)
    paste_c(im, text_img(t2, F("anton", 74), fill=WHITE, stroke=5), W / 2, 210)
    for k, (key, col, txt) in enumerate(cards):
        card = rrect((560, 330), 34, col + (255,), (255, 255, 255, 255), 6); c = G.emoji_combo(key, 380 if key.count("+") == 1 else 290)
        card.alpha_composite(c, ((560 - c.width) // 2, 40 + (200 - c.height) // 2))
        ImageDraw.Draw(card).text((280, 285), txt, font=F("anton", 60), anchor="mm", fill=WHITE, stroke_width=5, stroke_fill=(0, 0, 0))
        paste_c(im, card.rotate((-3, 3)[k], resample=Image.BICUBIC, expand=True), 330 + k * 620, 505)
ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=10)
im.convert("RGB").save(out, quality=95)
