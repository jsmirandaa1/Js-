# GUESS THE MOVIE BY EMOJIS — só o título em texto (sem imagens dos filmes). (emojis "+", título)
MODE = "emoji"
def _p(*xs): return [(k, w, w) for k, w in xs]
LEVELS = [
    ("EASY", (80, 200, 120), _p(("Lion+Crown", "The Lion King"), ("Ice+Snowflake+Princess", "Frozen"), ("Magnifying glass tilted left+Tropical fish", "Finding Nemo"),
        ("Teddy bear+Open book", "Toy Story"), ("Sauropod+Deciduous tree", "Jurassic Park"), ("Ogre+Onion", "Shrek"), ("Automobile+Racing car", "Cars"),
        ("Spider+Man", "Spider-Man"), ("Bat+Man", "Batman"), ("Ship+Ice+Broken heart", "Titanic"), ("Mage+High voltage+Glasses", "Harry Potter"),
        ("Star+Crossed swords", "Star Wars"), ("House+Balloon", "Up"), ("Ice+Mammoth", "Ice Age"), ("Panda+Martial arts uniform", "Kung Fu Panda"))),
    ("MEDIUM", (240, 200, 60), _p(("Shark+Water wave", "Jaws"), ("Ghost+No entry", "Ghostbusters"), ("Princess+Rose+Bear", "Beauty and the Beast"), ("Genie+Diya lamp", "Aladdin"),
        ("Princess+Fish+Crab", "The Little Mermaid"), ("Princess+High-heeled shoe+Mantelpiece clock", "Cinderella"), ("Alien monster+Office building", "Monsters, Inc."),
        ("House+Boy+Christmas tree", "Home Alone"), ("Ringed planet+Gorilla", "Planet of the Apes"), ("Fox+Rabbit+Cityscape", "Zootopia"),
        ("Lion+Zebra+Giraffe+Hippopotamus", "Madagascar"), ("Left arrow+Automobile+Mantelpiece clock", "Back to the Future"), ("Man+Alien+Smiling face with sunglasses", "Men in Black"),
        ("Pirate flag+Water wave+Palm tree", "Pirates of the Caribbean"), ("Deer+Baby", "Bambi"))),
    ("HARD", (255, 140, 50), _p(("Mage+Tornado", "The Wizard of Oz"), ("Snowflake+White heart+Red apple", "Snow White"), ("Rabbit+Mantelpiece clock+Teacup without handle", "Alice in Wonderland"),
        ("Rat+Cook", "Ratatouille"), ("Guitar+Skull+Blossom", "Coco"), ("Sailboat+Desert island", "Moana"), ("Brain+Grinning face+Crying face", "Inside Out"),
        ("Crescent moon+Classical building+Sauropod", "Night at the Museum"), ("Chocolate bar+Factory", "Charlie and the Chocolate Factory"), ("Bow and arrow+Fire", "The Hunger Games"),
        ("Lizard+Cityscape", "Godzilla"), ("Crown+Gorilla", "King Kong"), ("Deciduous tree+Books+Bear", "The Jungle Book"), ("Racing car+Angry face", "Fast & Furious"),
        ("Smiling face with horns+Banana", "Despicable Me"))),
    ("IMPOSSIBLE", (240, 60, 70), _p(("Shushing face+Ewe", "The Silence of the Lambs"), ("Wind face+Dashing away", "Gone with the Wind"), ("Deciduous tree+Running shoe+Chocolate bar", "Forrest Gump"),
        ("Pill+Smiling face with sunglasses", "The Matrix"), ("Scissors+Raised hand", "Edward Scissorhands"), ("Game die+Elephant+Monkey", "Jumanji"),
        ("Desert island+Volleyball", "Cast Away"), ("Man astronaut+Potato", "The Martian"), ("Tornado+Cow", "Twister"), ("Red apple+Down arrow", "Gravity"),
        ("Elephant+Wing", "Dumbo"), ("Umbrella+Woman", "Mary Poppins"), ("Honeybee+Clapper board", "Bee Movie"), ("Shark+Tornado", "Sharknado"), ("Bird+Bird+Bird", "The Birds"))),
]
TITLE1, TITLE2 = "GUESS THE MOVIE", "BY EMOJIS"
LABEL, UNIT = "GUESS THE MOVIE", "MOVIES"
INTRO_V = "Can you guess the movie from the emojis? Sixty movies, from easy to impossible. Five seconds each. Let's go!"
LEVEL_V = ["Level one: easy!", "Level two: medium! Got ten or more so far? You're a real movie fan!", "Level three: hard! Only a few people make it this far.",
           "Level four: impossible! Only true movie buffs get these. Good luck!"]
CHECKPOINTS = [None, "GOT 10+ IN LEVEL 1? MOVIE FAN!", "ONLY A FEW MAKE IT THIS FAR", "ONLY TRUE MOVIE BUFFS!"]
OUTRO_V = "How many movies did you get right? Comment your score, and subscribe to BrainRush Quiz for more brain games!"
SHORT_END_V = "How many did you get? Comment your score!"
GUESS_T, REVEAL_T = 5.0, 2.7
BANDS = [("0–15", "POPCORN ROOKIE"), ("16–30", "MOVIE FAN"), ("31–45", "FILM BUFF"), ("46–59", "MOVIE GENIUS"), ("60", "BRAINRUSH LEGEND")]
SHORT_HOOKS = ["GUESS THE MOVIE BY EMOJIS", "ONLY 1% GET THEM ALL", "CAN YOU GUESS THEM ALL?", "90% FAIL THE LAST ONE", "MOVIE QUIZ: EASY TO IMPOSSIBLE",
               "GUESS THE MOVIE IN 5 SECONDS", "ONLY MOVIE BUFFS GET THEM ALL", "EMOJI MOVIE CHALLENGE", "SMARTER THAN 98%?", "IMPOSSIBLE MOVIE QUIZ"]
CLIFF_FROM = 99
