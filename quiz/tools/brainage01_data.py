# HOW OLD IS YOUR BRAIN? — 8 rodadas × 6 desafios (48 pontos) → idade do cérebro.
from flash01_data import GROUPS
MODE = "brainage"
ROUNDS = [
    ("flash", "SPEED VISION", "eyes", "Round one: speed vision! Each picture flashes for a split second. Which one was it?"),
    ("stroop", "COLOR TRAP", "artist_palette", "Round two: the color trap! Don't read the word. Pick the COLOR it's written in!"),
    ("memory", "MEMORY", "brain", "Round three: memory! Memorize the emojis, then find the missing one!"),
    ("math", "QUICK MATH", "abacus", "Round four: quick math! Solve it before time runs out!"),
    ("odd", "SPOT THE ODD ONE", "magnifying_glass_tilted_left", "Round five: spot the odd one! Which box has something different?"),
    ("pattern", "PATTERNS", "puzzle_piece", "Round six: patterns! What comes next?"),
    ("count", "COUNT FAST", "stopwatch", "Round seven: count fast! How many did you see?"),
    ("boss", "FINAL BOSS", "crown", "Final round: the final boss! Everything you've learned, but harder. Good luck!"),
]
PER_ROUND = 6
COLD_V = "Your brain age test starts now. Don't blink!"
HALF_V = "Halfway there! Twenty-four points or more? Your brain is in great shape!"
RESULT_V = ("Time to find out your brain age! Count your points. Forty-four or more: your brain is eighteen. Genius! "
            "Thirty-six to forty-three: twenty-five. Sharp! Twenty-seven to thirty-five: thirty-five. Solid! "
            "Eighteen to twenty-six: fifty. You need coffee! Nine to seventeen: sixty-five. "
            "And eight or less: ninety! Grandpa mode!")
OUTRO_V = "What's your brain age? Comment below, and subscribe to BrainRush Quiz for more brain tests!"
AGES = [("44–48", "18", "GENIUS BRAIN"), ("36–43", "25", "SHARP AS A TACK"), ("27–35", "35", "SOLID BRAIN"),
        ("18–26", "50", "NEEDS COFFEE"), ("9–17", "65", "SLEEPY BRAIN"), ("0–8", "90", "GRANDPA MODE")]
COLORS = [("RED", (235, 45, 55)), ("BLUE", (55, 115, 245)), ("GREEN", (40, 195, 85)), ("YELLOW", (250, 215, 40)),
          ("PURPLE", (160, 80, 225)), ("ORANGE", (250, 140, 30)), ("PINK", (245, 110, 180))]
MEM_POOL = ["Red apple", "Banana", "Grapes", "Watermelon", "Strawberry", "Pineapple", "Carrot", "Pizza", "Hamburger", "Doughnut", "Cupcake",
            "Dog", "Cat", "Lion", "Panda", "Frog", "Penguin", "Octopus", "Butterfly", "Rocket", "Soccer ball", "Guitar", "Crown", "Gem stone",
            "Balloon", "Teddy bear", "Sun", "Snowman", "Ghost", "Rainbow" if False else "Cherries"]
MEM_NAMES = {"Red apple": "Apple", "Soccer ball": "Ball", "Teddy bear": "Teddy Bear", "Gem stone": "Gem"}
ODD_PAIRS = [[("Banana", "Lemon"), ("Dog", "Cat"), ("Red apple", "Strawberry")],
             [("Lion", "Tiger"), ("Panda", "Polar bear"), ("Cherries", "Grapes")],
             [("Red apple", "Tomato"), ("Lemon", "Tangerine"), ("Honeybee", "Lady beetle")]]
COUNT_SETS = [("Cat", ["Dog", "Rabbit", "Mouse"]), ("Red apple", ["Tomato", "Cherries", "Strawberry"]), ("Star", ["Sun", "Crescent moon", "Glowing star"]),
              ("Fish", ["Tropical fish", "Dolphin", "Whale"]), ("Lemon", ["Banana", "Tangerine", "Pear"]), ("Penguin", ["Owl", "Duck", "Chicken"])]
SHORT_HOOKS = {"flash": "DON'T BLINK!", "stroop": "COLOR, NOT THE WORD!", "memory": "MEMORY TEST", "math": "SOLVE IT FAST!",
               "odd": "FIND THE ODD ONE!", "pattern": "WHAT COMES NEXT?", "count": "COUNT FAST!", "boss": "ONLY 1% PASS THIS"}
