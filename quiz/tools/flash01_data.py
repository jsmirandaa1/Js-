# GUESS IN 0.1 SECONDS — a imagem pisca 0.1s; escolha entre 4 opções. Grupos de itens parecidos (emoji Fluent, nome exibido)
MODE = "flash"
GROUPS = {
 "cats": [("Lion", "Lion"), ("Tiger", "Tiger"), ("Leopard", "Leopard"), ("Cat", "Cat"), ("Black cat", "Black Cat")],
 "birds": [("Eagle", "Eagle"), ("Parrot", "Parrot"), ("Owl", "Owl"), ("Dove", "Dove"), ("Swan", "Swan"), ("Duck", "Duck"), ("Goose", "Goose"), ("Chicken", "Chicken"),
           ("Rooster", "Rooster"), ("Turkey", "Turkey"), ("Flamingo", "Flamingo"), ("Peacock", "Peacock"), ("Penguin", "Penguin"), ("Bird", "Bird")],
 "sea": [("Dolphin", "Dolphin"), ("Whale", "Whale"), ("Shark", "Shark"), ("Fish", "Fish"), ("Tropical fish", "Tropical Fish"), ("Blowfish", "Pufferfish"),
         ("Octopus", "Octopus"), ("Squid", "Squid"), ("Jellyfish", "Jellyfish"), ("Seal", "Seal"), ("Crab", "Crab"), ("Lobster", "Lobster"), ("Shrimp", "Shrimp")],
 "farm": [("Cow", "Cow"), ("Ox", "Ox"), ("Water buffalo", "Water Buffalo"), ("Bison", "Bison"), ("Pig", "Pig"), ("Boar", "Wild Boar"), ("Horse", "Horse"),
          ("Donkey", "Donkey"), ("Ewe", "Sheep"), ("Ram", "Ram"), ("Goat", "Goat"), ("Llama", "Llama"), ("Camel", "Camel"), ("Deer", "Deer"), ("Moose", "Moose")],
 "small": [("Mouse", "Mouse"), ("Rat", "Rat"), ("Hamster", "Hamster"), ("Rabbit", "Rabbit"), ("Chipmunk", "Squirrel"), ("Hedgehog", "Hedgehog"),
           ("Raccoon", "Raccoon"), ("Skunk", "Skunk"), ("Badger", "Badger"), ("Otter", "Otter"), ("Beaver", "Beaver"), ("Fox", "Fox"), ("Wolf", "Wolf")],
 "bugs": [("Ant", "Ant"), ("Honeybee", "Bee"), ("Lady beetle", "Ladybug"), ("Beetle", "Beetle"), ("Fly", "Fly"), ("Mosquito", "Mosquito"), ("Cricket", "Cricket"),
          ("Cockroach", "Cockroach"), ("Spider", "Spider"), ("Scorpion", "Scorpion"), ("Butterfly", "Butterfly"), ("Snail", "Snail")],
 "fruit": [("Red apple", "Apple"), ("Tomato", "Tomato"), ("Cherries", "Cherries"), ("Strawberry", "Strawberry"), ("Peach", "Peach"), ("Tangerine", "Orange"),
           ("Lemon", "Lemon"), ("Pear", "Pear"), ("Mango", "Mango"), ("Kiwi fruit", "Kiwi"), ("Melon", "Melon"), ("Watermelon", "Watermelon"), ("Grapes", "Grapes"),
           ("Blueberries", "Blueberries"), ("Banana", "Banana"), ("Pineapple", "Pineapple"), ("Coconut", "Coconut"), ("Avocado", "Avocado")],
 "veg": [("Carrot", "Carrot"), ("Hot pepper", "Chili Pepper"), ("Bell pepper", "Bell Pepper"), ("Eggplant", "Eggplant"), ("Cucumber", "Cucumber"), ("Broccoli", "Broccoli"),
         ("Leafy green", "Lettuce"), ("Garlic", "Garlic"), ("Onion", "Onion"), ("Potato", "Potato"), ("Mushroom", "Mushroom"), ("Ear of corn", "Corn")],
 "sweets": [("Cupcake", "Cupcake"), ("Shortcake", "Cake Slice"), ("Birthday cake", "Birthday Cake"), ("Pie", "Pie"), ("Doughnut", "Donut"), ("Cookie", "Cookie"),
            ("Ice cream", "Ice Cream"), ("Soft ice cream", "Ice Cream Cone"), ("Shaved ice", "Shaved Ice"), ("Custard", "Pudding"), ("Candy", "Candy"), ("Lollipop", "Lollipop"),
            ("Chocolate bar", "Chocolate")],
 "fastfood": [("Hamburger", "Burger"), ("Hot dog", "Hot Dog"), ("Pizza", "Pizza"), ("Sandwich", "Sandwich"), ("Taco", "Taco"), ("Burrito", "Burrito"),
              ("French fries", "Fries"), ("Popcorn", "Popcorn"), ("Bacon", "Bacon"), ("Poultry leg", "Chicken Leg"), ("Sushi", "Sushi"), ("Croissant", "Croissant")],
}
# nível: (nome, cor, quantas opções do MESMO grupo entre as 3 erradas, imagem pequena e fora do centro?)
LEVELS = [("EASY", (80, 200, 120), 0, False), ("MEDIUM", (240, 200, 60), 1, False), ("HARD", (255, 140, 50), 3, False), ("IMPOSSIBLE", (240, 60, 70), 3, True)]
PER_LEVEL = 25
FLASH = 0.1
INTRO_V = "Can you guess the picture in zero point one seconds? One hundred rounds, from easy to impossible. Don't blink! Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium! Got twenty or more so far? Your eyes are fast!", "Level three: hard! These look really similar.",
           "Level four: impossible! Smaller and faster. Only one percent get these. Good luck!"]
CHECKPOINTS = [None, "GOT 20+ IN LEVEL 1? FAST EYES!", "THESE LOOK REALLY SIMILAR!", "SMALLER & HIDDEN — ONLY 1%!"]
OUTRO_V = "How many did you get right? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
TITLE1, TITLE2 = "GUESS IN 0.1 SECONDS", "DON'T BLINK!"
BANDS = [("0–25", "SLOW EYES"), ("26–50", "SHARP"), ("51–75", "EAGLE EYES"), ("76–99", "SUPERHUMAN"), ("100", "BRAINRUSH LEGEND")]
SHORT_HOOKS = ["GUESS IN 0.1 SECONDS", "DON'T BLINK!", "ONLY 1% CAN SEE IT", "90% FAIL THE LAST ONE", "CAN YOU SEE IT?", "GUESS IN 0.1 SECONDS",
               "FASTEST EYES TEST", "DON'T BLINK!", "ONLY 1% GET THEM ALL", "IMPOSSIBLE 0.1 SECOND QUIZ"]
SHORT_LEVELS = [0, 0, 1, 1, 2, 3]
