# EMOJI MATH — "only geniuses can solve". Gerado com valores verificados. Chave: "math|e1,e2,e3|v1,v2,v3|tipo"
import random
MODE = "math"
_FR = [("Red apple", "Banana", "Cherries"), ("Strawberry", "Lemon", "Grapes"), ("Doughnut", "Hamburger", "Taco"), ("Pear", "Watermelon", "Coconut"),
       ("Lollipop", "Ice cream", "Cookie"), ("Soccer ball", "Basketball", "Volleyball"), ("Tangerine", "Peach", "Avocado"), ("Star", "Red heart", "Gem stone"),
       ("Butterfly", "Lady beetle", "Honeybee"), ("Pineapple", "Cherries", "Red apple"), ("Rocket", "Crown", "Fish"), ("Pizza", "Cupcake", "Candy")]
QT = {0: "a+b+c", 1: "a+b*c", 2: "a*b-c", 3: "a+a*b-c"}
def _gen(seed, li):
    r = random.Random(seed); e = _FR[seed % len(_FR)]
    while True:
        lo, hi = [(1, 10), (2, 10), (2, 12), (2, 15)][li]
        a, b, c = r.randint(lo, hi), r.randint(lo, hi), r.randint(lo, hi)
        if len({a, b, c}) < 3: continue
        q = eval(QT[li], {}, dict(a=a, b=b, c=c))
        if q > 0: return (f"math|{','.join(e)}|{a},{b},{c}|{li}", f"Answer: {q}", f"The answer is {q}!")
LEVELS = [(n, col, [_gen(100 + li * 37 + k, li) for k in range(10)]) for li, (n, col) in enumerate(
    [("EASY", (80, 200, 120)), ("MEDIUM", (240, 200, 60)), ("HARD", (255, 140, 50)), ("IMPOSSIBLE", (240, 60, 70))])]
TITLE1, TITLE2 = "EMOJI MATH", "ONLY GENIUSES CAN SOLVE"
LABEL, UNIT = "SOLVE IT!", "PUZZLES"
INTRO_V = "Only geniuses can solve these emoji math puzzles! Forty puzzles, from easy to impossible. Ten seconds each. Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium! Watch out for the order of operations!", "Level three: hard! Only a few people make it this far.",
           "Level four: impossible! Only one percent solve these. Good luck!"]
CHECKPOINTS = [None, "MULTIPLY BEFORE YOU ADD!", "ONLY A FEW MAKE IT THIS FAR", "ONLY 1% SOLVE THESE!"]
OUTRO_V = "How many did you solve? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
SHORT_END_V = "How many did you solve? Comment your answer!"
GUESS_T, REVEAL_T = 10.0, 3.2
BANDS = [("0–10", "ROOKIE"), ("11–20", "SMART"), ("21–30", "MATH WHIZ"), ("31–39", "GENIUS"), ("40", "BRAINRUSH LEGEND")]
SHORT_HOOKS = ["ONLY GENIUSES CAN SOLVE THIS", "95% GET THIS WRONG", "CAN YOU SOLVE THEM ALL?", "90% FAIL THE LAST ONE", "EMOJI MATH: EASY TO IMPOSSIBLE",
               "SOLVE IT IN 10 SECONDS", "ONLY 1% SOLVE THEM ALL", "EMOJI MATH CHALLENGE", "SMARTER THAN 98%?", "IMPOSSIBLE EMOJI MATH"]
CLIFF_FROM = 99
