"""Gera legendas SEO (sem hashtags) de uma série do build_guess. Uso: python3 make_legendas.py <lote>"""
import sys
lote = sys.argv[1]; sys.argv = [sys.argv[0], lote]
import build_guess as G
CFG = {
 "math01": dict(nome="Emoji Math", titulo="Emoji Math Puzzles | Only Geniuses Can Solve These | 40 Puzzles from Easy to Impossible",
   desc="Can you solve these emoji math puzzles? Each fruit or emoji has a secret value — find it and solve the final equation in 10 seconds. Watch out for the order of operations: multiply before you add! 40 brain teasers from easy to impossible. A fun math riddle and IQ test for kids and adults.\n\nComment how many you solved!",
   titles=["Only Geniuses Can Solve This Emoji Math", "95% Get This Emoji Math Wrong", "Can You Solve These Emoji Puzzles?", "90% Fail the Last Emoji Math Puzzle",
           "Emoji Math: Easy to Impossible", "Solve This in 10 Seconds | Emoji Math", "Only 1% Solve Every Emoji Puzzle", "Emoji Math Challenge", "Smarter Than 98%? Emoji Math", "Impossible Emoji Math"],
   leg="Emoji math puzzle: find the value of each emoji and solve the final equation in 10 seconds. Don't forget — multiply before you add! Comment your answer!"),
 "phrases01": dict(nome="Emoji Phrases", titulo="Guess the Phrase by Emojis | 60 Famous Sayings from Easy to Impossible",
   desc="Can you guess the phrase from the emojis? Time + money = time is money… but what about rain + cat + dog? This emoji quiz has 60 famous English sayings and idioms, from easy to impossible, with 6 seconds each. A fun emoji word game for kids and adults.\n\nComment how many phrases you guessed!",
   titles=["Guess the Phrase by Emojis in 6 Seconds", "Emoji Phrases: Only 1% Get Them All", "Can You Guess These Phrases by Emojis?", "90% Fail the Last Emoji Phrase",
           "Emoji Quiz: Guess the Saying", "Guess the Idiom by Emojis", "Only Geniuses Get Every Emoji Phrase", "Emoji Phrase Challenge", "Smarter Than 98%? Emoji Phrases", "Impossible Emoji Phrases"],
   leg="Emoji phrase quiz: {a} is easy… but can you guess the last one? Famous sayings and idioms in emojis — 6 seconds each. Comment your score!"),
 "movies01": dict(nome="Guess the Movie by Emojis", titulo="Guess the Movie by Emojis | 60 Movies from Easy to Impossible",
   desc="Can you guess the movie from the emojis? From The Lion King and Frozen to Twister and Sharknado — 60 famous movies in emojis, from easy to impossible, with 5 seconds each. A fun emoji movie quiz for kids, families and movie fans.\n\nComment how many movies you guessed!",
   titles=["Guess the Movie by Emojis in 5 Seconds", "Emoji Movie Quiz: Only 1% Get Them All", "Can You Guess These Movies by Emojis?", "90% Fail the Last Movie",
           "Movie Quiz: Easy to Impossible", "Guess the Movie in 5 Seconds", "Only Movie Buffs Get Them All", "Emoji Movie Challenge", "Smarter Than 98%? Movie Emoji Quiz", "Impossible Emoji Movie Quiz"],
   leg="Guess the movie by emojis: {a} is easy… but can you get the last one? Famous movies in emojis, 5 seconds each. Comment your score!"),
}[lote]
TL, total = G.timeline_long(); ch = ["0:00 Intro"]
for s in TL:
    m, sec = divmod(int(s["start"]), 60)
    if s["kind"] == "level": ch.append(f"{m}:{sec:02d} Level {s['li']+1} – {G.GD.LEVELS[s['li']][0].title()}")
    if s["kind"] == "outro": ch.append(f"{m}:{sec:02d} Your Score")
md = f"""# BrainRush Quiz — {CFG['nome']} ({lote}) — SEO, sem hashtags

**Longo:** `quiz/videos/{lote}.mp4` · **Thumb:** `quiz/videos/{lote}_thumb.jpg` · **Legenda:** `quiz/videos/{lote}.srt`
**Shorts:** YouTube `quiz/videos/shorts/{lote}_shortN_yt.mp4` · TikTok/Instagram `quiz/videos/social/{lote}_shortN_soc.mp4`

## VÍDEO LONGO
**Título:** {CFG['titulo']}

**Descrição:**
🔔 Subscribe for a new brain game every day: https://www.youtube.com/@brainrushquiz07?sub_confirmation=1

{CFG['desc']}

{chr(10).join(ch)}

## SHORTS
Última linha — YouTube: `🔔 Subscribe for the next part: https://www.youtube.com/@brainrushquiz07?sub_confirmation=1` · TikTok/Instagram: `👉 Follow for the next part — new brain game every day!`
Comentário fixado — YouTube: `Comment your score 👇 and SUBSCRIBE for the next part! 🔔` · TikTok/IG: `Comment your score 👇 Follow for the next part! 👉`
"""
for k in range(10):
    its = G.short_items(k); ans = [x[3] for x in its]
    md += f"\n**PART {k+1}** (respostas: {', '.join(ans)})\nTítulo: {CFG['titles'][k]} | Part {k+1}\nLegenda: {CFG['leg'].format(a=ans[0])}\n"
open(f"../roteiros/{lote}_legendas.md", "w").write(md); print(lote, "ok")
