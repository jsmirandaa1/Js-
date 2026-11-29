# SPOT THE DIFFERENCE — cenas temáticas com emojis 3D (Fluent, MIT)
# tema: (nome, cor de fundo topo, cor base, lista de emojis)
THEMES = [
    ("PARK", (120, 200, 255), (110, 190, 90), ["Deciduous tree", "Evergreen tree", "Sunflower", "Tulip", "Dog", "Cat", "Bicycle", "Kite", "Butterfly", "Bird", "House", "Rabbit", "Honeybee", "Lady beetle", "Soccer ball", "Balloon", "Snail", "Duck"]),
    ("BEACH", (110, 200, 255), (245, 215, 140), ["Palm tree", "Umbrella on ground", "Spiral shell", "Crab", "Sailboat", "Dolphin", "Soft ice cream", "Watermelon", "Tropical fish", "Bucket", "Sun", "Anchor", "Seal", "Turtle", "Kite", "Cloud"]),
    ("SPACE", (20, 20, 60), (60, 30, 90), ["Ringed planet", "Crescent moon", "Glowing star", "Rocket", "Flying saucer", "Comet", "Satellite", "Telescope", "Sun", "Milky way", "Shooting star", "Gem stone", "Light bulb"]),
    ("FARM", (140, 210, 255), (170, 210, 100), ["Cow", "Pig", "Chicken", "Horse", "Ewe", "Duck", "Tractor", "Ear of corn", "Carrot", "Sunflower", "House", "Evergreen tree", "Red apple", "Dog", "Cat", "Bucket"]),
    ("PARTY", (255, 170, 200), (180, 120, 230), ["Balloon", "Wrapped gift", "Birthday cake", "Party popper", "Confetti ball", "Crown", "Lollipop", "Candy", "Cupcake", "Teddy bear", "Ribbon", "Doughnut", "Strawberry", "Yo-yo", "Guitar", "Drum"]),
    ("OCEAN", (40, 140, 200), (10, 50, 110), ["Fish", "Tropical fish", "Octopus", "Whale", "Dolphin", "Crab", "Coral", "Jellyfish", "Shrimp", "Spiral shell", "Turtle", "Anchor", "Seal", "Gem stone"]),
    ("WINTER", (180, 220, 255), (240, 245, 255), ["Snowman", "Christmas tree", "Snowflake", "Wrapped gift", "Penguin", "Polar bear", "Evergreen tree", "Candle", "Bell", "Teddy bear", "Fox", "Owl", "House", "Crescent moon"]),
    ("JUNGLE", (120, 210, 160), (40, 120, 60), ["Lion", "Monkey", "Elephant", "Giraffe", "Parrot", "Palm tree", "Snake", "Tiger", "Zebra", "Crocodile", "Frog", "Banana", "Butterfly", "Hibiscus", "Turtle"]),
    ("KITCHEN", (255, 230, 190), (220, 170, 120), ["Hamburger", "Pizza", "Doughnut", "Cupcake", "Teapot", "Red apple", "Banana", "Cheese wedge", "Egg", "Croissant", "Hot dog", "Ice cream", "Cherries", "Grapes", "Strawberry"]),
    ("SCHOOL", (200, 230, 255), (150, 170, 200), ["Books", "Pencil", "Backpack", "Alarm clock", "Red apple", "Light bulb", "Abacus", "Microscope", "Trophy", "Basketball", "Globe showing americas", "Magnifying glass tilted left", "Ruler" if False else "Old key"]),
]
# nível: (nome, cor, nº de objetos, nº de diferenças, tipos permitidos, segundos (longo), segundos (short))
LEVELS = [
    ("EASY", (80, 200, 120), 12, 3, ["remove", "swap", "hue"], 10, 8),
    ("MEDIUM", (240, 200, 60), 15, 3, ["remove", "swap", "hue", "flip"], 12, 10),
    ("HARD", (255, 140, 50), 18, 4, ["remove", "swap", "hue", "flip", "scale"], 14, 12),
    ("IMPOSSIBLE", (240, 60, 70), 21, 5, ["hue", "flip", "scale", "remove", "swap"], 15, 13),
]
PER_LEVEL = 7            # puzzles por nível no vídeo longo (28 no total)
INTRO_V = "Can you spot all the differences? Twenty-eight puzzles, from easy to impossible. Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium!", "Level three: hard!", "Level four: impossible! Only one percent find them all."]
FIND_V = {3: "Find three differences!", 4: "Find four differences!", 5: "Find five differences!"}
REVEAL_V = "Here they are!"
OUTRO_V = "How many puzzles did you solve? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
SHORT_HOOKS = ["SPOT THE DIFFERENCE", "ONLY 1% FIND THEM ALL", "CAN YOU FIND THEM ALL?", "90% FAIL THE LAST ONE", "FIND THE DIFFERENCES",
               "EASY TO IMPOSSIBLE", "ONLY GENIUSES FIND ALL", "TEST YOUR EYES", "SMARTER THAN 98%?", "IMPOSSIBLE DIFFERENCES"]
