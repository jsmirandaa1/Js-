# GUESS THE WORD BY EMOJIS — 60 puzzles em 4 níveis. Chave = emojis separados por "+".
MODE = "emoji"
def _p(*xs): return [(k, w, w) for k, w in xs]
LEVELS = [
    ("EASY", (80, 200, 120), _p(("Sun+Blossom", "Sunflower"), ("Star+Fish", "Starfish"), ("Butter+Fly", "Butterfly"), ("Fire+Dog", "Hot Dog"),
        ("Party popper+Ear of corn", "Popcorn"), ("Teacup without handle+Shortcake", "Cupcake"), ("Snowflake+Man", "Snowman"), ("Cooking+Shortcake", "Pancake"),
        ("Evergreen tree+Red apple", "Pineapple"), ("Droplet+Melon", "Watermelon"), ("Cloud with rain+Bow and arrow", "Rainbow"), ("Foot+Soccer ball", "Football"),
        ("Basket+Soccer ball", "Basketball"), ("Dog+House", "Doghouse"), ("Cat+Fish", "Catfish"))),
    ("MEDIUM", (240, 200, 60), _p(("Light bulb+House", "Lighthouse"), ("Crescent moon+Light bulb", "Moonlight"), ("Honey pot+Crescent moon", "Honeymoon"),
        ("Water wave+Horse", "Seahorse"), ("Dragon+Fly", "Dragonfly"), ("Snowflake+Soccer ball", "Snowball"), ("Cloud with rain+Droplet", "Raindrop"),
        ("Cloud with rain+Coat", "Raincoat"), ("Sun+Glasses", "Sunglasses"), ("Tooth+Paintbrush", "Toothbrush"), ("Fish+Bowl with spoon", "Fishbowl"),
        ("Ear+Ring", "Earring"), ("Envelope+Package", "Mailbox"), ("Teacup without handle+Pot of food", "Teapot"), ("Horse+Running shoe", "Horseshoe"))),
    ("HARD", (255, 140, 50), _p(("Books+Worm", "Bookworm"), ("Hourglass done+Castle", "Sandcastle"), ("Bow and arrow+Necktie", "Bow Tie"), ("Cow+Boy", "Cowboy"),
        ("Globe showing americas+Worm", "Earthworm"), ("Coin+Fish", "Goldfish"), ("Cheese wedge+Shortcake", "Cheesecake"), ("Glass of milk+Handshake", "Milkshake"),
        ("Eye+Soccer ball", "Eyeball"), ("Rock+Star", "Rock Star"), ("Old key+Hole", "Keyhole"), ("Fire+Fly", "Firefly"), ("Wheel+Chair", "Wheelchair"),
        ("Fire+Man", "Fireman"), ("Dagger+Fish", "Swordfish"))),
    ("IMPOSSIBLE", (240, 60, 70), _p(("Bat+Deciduous tree", "Battery"), ("Eye+Red heart+Ewe", "I Love You"), ("Desert+Mage", "Sandwich"), ("Droplet+Fallen leaf", "Waterfall"),
        ("Horse+High voltage", "Horsepower"), ("Brain+Cloud with lightning and rain", "Brainstorm"), ("Butter+Teacup without handle", "Buttercup"),
        ("Automobile+Paw prints", "Carpet"), ("Ox+Dog", "Bulldog"), ("Milky way+Ship", "Spaceship"), ("Teacup without handle+Wood", "Cupboard"),
        ("Pea pod+Chestnut", "Peanut"), ("Crescent moon+Horse", "Nightmare"), ("Sun+Spiral calendar", "Sunday"), ("Old key+Wood", "Keyboard"))),
]
TITLE1, TITLE2 = "GUESS THE WORD", "BY EMOJIS"
LABEL, UNIT = "GUESS THE WORD", "PUZZLES"
INTRO_V = "Can you guess the word from the emojis? Sixty emoji puzzles, from easy to impossible. Five seconds each. Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium! Got ten or more so far? You're doing great!", "Level three: hard! Only a few people make it this far.",
           "Level four: impossible! These are tricky. Good luck!"]
CHECKPOINTS = [None, "GOT 10+ IN LEVEL 1? GREAT!", "ONLY A FEW MAKE IT THIS FAR", "THESE ARE TRICKY!"]
OUTRO_V = "How many emoji puzzles did you get right? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
SHORT_END_V = "How many did you get? Comment your score!"
GUESS_T, REVEAL_T = 5.0, 2.6
BANDS = [("0–15", "ROOKIE"), ("16–30", "EMOJI FAN"), ("31–45", "WORD MASTER"), ("46–59", "GENIUS"), ("60", "BRAINRUSH LEGEND")]
SHORT_HOOKS = ["GUESS THE WORD BY EMOJIS", "ONLY 1% GET THEM ALL", "CAN YOU GUESS THEM ALL?", "90% FAIL THE LAST ONE", "EMOJI QUIZ: EASY TO IMPOSSIBLE",
               "GUESS THE WORD IN 5 SECONDS", "ONLY GENIUSES GET THEM ALL", "EMOJI CHALLENGE", "SMARTER THAN 98%?", "IMPOSSIBLE EMOJI QUIZ"]
CLIFF_FROM = 99
