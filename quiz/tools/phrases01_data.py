# EMOJI PHRASES — idioms/expressões americanas em emojis (Fluent 3D). (emojis "+", frase)
MODE = "emoji"
def _p(*xs): return [(k, w, w) for k, w in xs]
LEVELS = [
    ("EASY", (80, 200, 120), _p(("Mantelpiece clock+Money bag", "Time Is Money"), ("Puzzle piece+Shortcake", "Piece of Cake"), ("Red heart+Bird", "Love Birds"),
        ("Cloud with rain+Check mark button", "Rain Check"), ("Couch and lamp+Potato", "Couch Potato"), ("Cold face+Foot", "Cold Feet"), ("Crescent moon+Owl", "Night Owl"),
        ("Sunrise+Bird", "Early Bird"), ("Top arrow+Dog", "Top Dog"), ("Dollar banknote+Cow", "Cash Cow"), ("Fire+Potato", "Hot Potato"), ("Snail+Envelope", "Snail Mail"),
        ("Brain+Cookie", "Smart Cookie"), ("Brain+Ice", "Brain Freeze"), ("Bear+People hugging", "Bear Hug"))),
    ("MEDIUM", (240, 200, 60), _p(("Mantelpiece clock+Fly", "Time Flies"), ("Oncoming fist+Books", "Hit the Books"), ("Crying face+Glass of milk", "Cry Over Spilled Milk"),
        ("Cold face+Turkey", "Cold Turkey"), ("Red apple+Eye", "Apple of My Eye"), ("Hammer+Ice", "Break the Ice"), ("Money bag+Speech balloon", "Money Talks"),
        ("Cherries+Top arrow", "Cherry on Top"), ("Monkey+Briefcase", "Monkey Business"), ("Rocket+Microscope", "Rocket Science"), ("Thumbs down+Red apple", "Bad Apple"),
        ("Fish+Desert", "Fish Out of Water"), ("2nd place medal+Herb", "Second Nature"), ("New moon+Horse", "Dark Horse"), ("Smiling face with sunglasses+Cucumber", "Cool as a Cucumber"))),
    ("HARD", (255, 140, 50), _p(("Pig+Wing", "When Pigs Fly"), ("Cat+Face with tongue", "Cat Got Your Tongue"), ("Down arrow+Cloud with rain", "Under the Weather"),
        ("Oncoming fist+Motorway", "Hit the Road"), ("Face in clouds+Cloud", "Head in the Clouds"), ("Chicken+Outbox tray", "Chicken Out"), ("Lipstick+Sleeping face", "Beauty Sleep"),
        ("Up arrow+Full moon", "Over the Moon"), ("Droplet+Water wave", "A Drop in the Ocean"), ("Person walking+Egg", "Walking on Eggshells"), ("Red heart+Hammer", "Heartbreaker"),
        ("Hammer+Leg", "Break a Leg"), ("Teacup without handle+Droplet", "Spill the Tea"), ("Top arrow+Shushing face", "Top Secret"), ("Candy+Sleeping face", "Sweet Dreams"))),
    ("IMPOSSIBLE", (240, 60, 70), _p(("Blue heart+Full moon", "Once in a Blue Moon"), ("Cloud with rain+Cat+Dog", "Raining Cats and Dogs"), ("Elephant+Couch and lamp", "Elephant in the Room"),
        ("Cat+Shopping bags", "Let the Cat Out of the Bag"), ("Sunrise+Bird+Worm", "The Early Bird Gets the Worm"), ("Crescent moon+Fire+Oil drum", "Burn the Midnight Oil"),
        ("Money bag+Flexed biceps+Leg", "Cost an Arm and a Leg"), ("Crying face+Wolf", "Cry Wolf"), ("Person running+Banana", "Go Bananas"), ("Raised hand+Horse+Horse", "Hold Your Horses"),
        ("Pig+Outbox tray", "Pig Out"), ("Candy+Tooth", "Sweet Tooth"), ("Red heart+Coin", "Heart of Gold"), ("Pie+Cloud", "Pie in the Sky"), ("Smiling face with sunglasses+Ice", "Stone Cold" if False else "Chill Out"))),
]
TITLE1, TITLE2 = "GUESS THE PHRASE", "BY EMOJIS"
LABEL, UNIT = "GUESS THE PHRASE", "PHRASES"
INTRO_V = "Can you guess the phrase from the emojis? Sixty famous sayings, from easy to impossible. Six seconds each. Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium! Got ten or more so far? You're doing great!", "Level three: hard! Only a few people make it this far.",
           "Level four: impossible! These are tricky. Good luck!"]
CHECKPOINTS = [None, "GOT 10+ IN LEVEL 1? GREAT!", "ONLY A FEW MAKE IT THIS FAR", "THESE ARE TRICKY!"]
OUTRO_V = "How many phrases did you get right? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
SHORT_END_V = "How many did you get? Comment your score!"
GUESS_T, REVEAL_T = 6.0, 2.8
BANDS = [("0–15", "ROOKIE"), ("16–30", "EMOJI FAN"), ("31–45", "PHRASE MASTER"), ("46–59", "GENIUS"), ("60", "BRAINRUSH LEGEND")]
SHORT_HOOKS = ["GUESS THE PHRASE BY EMOJIS", "ONLY 1% GET THEM ALL", "CAN YOU GUESS THEM ALL?", "90% FAIL THE LAST ONE", "EMOJI PHRASES: EASY TO IMPOSSIBLE",
               "GUESS THE SAYING", "ONLY GENIUSES GET THEM ALL", "EMOJI CHALLENGE", "SMARTER THAN 98%?", "IMPOSSIBLE EMOJI PHRASES"]
CLIFF_FROM = 99
