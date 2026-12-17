# WHAT'S YOUR MENTAL AGE? — mesmo motor do Brain Age, 48 desafios inéditos, rodadas em outra ordem, busca "mental age test".
from brainage01_data import GROUPS, COLORS, MEM_POOL, MEM_NAMES, ODD_PAIRS, COUNT_SETS, PER_ROUND
MODE = "brainage"
SEED = 9000
ROUNDS = [
    ("stroop", "COLOR TRAP", "artist_palette", "Round one: the color trap! Don't read the word. Pick the COLOR it's written in!"),
    ("flash", "SPEED VISION", "eyes", "Round two: speed vision! Each picture flashes for a split second. Which one was it?"),
    ("math", "QUICK MATH", "abacus", "Round three: quick math! No calculator. Solve it before time runs out!"),
    ("memory", "MEMORY", "brain", "Round four: memory! Memorize the emojis, then find the missing one!"),
    ("count", "COUNT FAST", "stopwatch", "Round five: count fast! You only get a couple of seconds!"),
    ("odd", "SPOT THE ODD ONE", "magnifying_glass_tilted_left", "Round six: spot the odd one! Which box has something different?"),
    ("pattern", "PATTERNS", "puzzle_piece", "Round seven: patterns! Find the rule. What comes next?"),
    ("boss", "FINAL BOSS", "crown", "Final round: the final boss! Everything mixed, and harder. Good luck!"),
]
COLD_T = ("WHAT'S YOUR", "MENTAL AGE?")
RESULT_T = "YOUR MENTAL AGE"
OUTRO_T = "WHAT'S YOUR MENTAL AGE?"
COLD_V = "Mental age test! Forty-eight challenges. Keep count. Go!"
HALF_V = "Halftime! Twenty-four points or more? Your mind is younger than you think!"
RESULT_V = ("Time for your mental age! Count your points. Forty-four or more: your mental age is eighteen. Genius! "
            "Thirty-six to forty-three: twenty-five. Sharp! Twenty-seven to thirty-five: thirty-five. Solid! "
            "Eighteen to twenty-six: fifty. You need coffee! Nine to seventeen: sixty-five. "
            "And eight or less: ninety! Grandpa mode!")
OUTRO_V = "What's your mental age? Comment below, and subscribe to BrainRush Quiz for more brain tests!"
AGES = [("44–48", "18", "GENIUS MIND"), ("36–43", "25", "SHARP AS A TACK"), ("27–35", "35", "SOLID MIND"),
        ("18–26", "50", "NEEDS COFFEE"), ("9–17", "65", "SLEEPY MIND"), ("0–8", "90", "GRANDPA MODE")]
SHORT_HOOKS = {"flash": "DON'T BLINK!", "stroop": "COLOR, NOT THE WORD!", "memory": "MEMORY TEST", "math": "SOLVE IT FAST!",
               "odd": "FIND THE ODD ONE!", "pattern": "WHAT COMES NEXT?", "count": "COUNT FAST!", "boss": "ONLY 1% PASS THIS"}
