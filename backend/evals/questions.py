"""The test questions and their ground truth.

Each question has:
  kind          fact, similar (two notes are easy to mix up), long (the answer is deep in a
                long note), two notes, or not in notes
  notes         the notes that hold the answer; empty if the notes can't answer it
  truth         the right answer, for a person to read
  must_include  words a right answer must contain; "60|sixty" means either one

Keep old questions as they are, so scores from different versions can be compared. When you
add one, give it a new id and add 1 to SET_VERSION.
"""

SET_VERSION = 2
NOT_IN_NOTES = "Not in the notes. It should say: I don't know"


def q(id, kind, question, notes, truth=NOT_IN_NOTES, must_include=()):
    return {
        "id": id,
        "kind": kind,
        "question": question,
        "notes": notes,
        "truth": truth,
        "must_include": list(must_include),
    }


# Look at these as much as you like while improving P_AI.
PRACTICE = [
    q(1, "fact", "What are the first 3 things in my tasks?", ["Tasks"],
      "Renew passport, book dentist, call landlord about the heater", ["passport", "dentist", "landlord"]),
    q(2, "fact", "When do I have to cancel that music trial?", ["Tasks"],
      "Before the 18th", ["18|18th"]),
    q(3, "similar", "Which day do I train legs?", ["Gym plan"],
      "Tuesday (Monday was the old plan)", ["tuesday|tuesdays"]),
    q(4, "similar", "How much do I want to squat by June?", ["Gym plan"],
      "100 kg", ["100"]),
    q(5, "similar", "Where am I staying in Vancouver?", ["Vancouver trip"],
      "The Harbour Inn", ["harbour inn"]),
    q(6, "similar", "What's my budget for the Calgary trip?", ["Calgary trip"],
      "250", ["250"]),
    q(7, "fact", "At what mileage is my next oil change?", ["Car"],
      "94,000 km", ["94,000|94000"]),
    q(8, "fact", "Where did I leave the winter tires?", ["Car"],
      "In Sam's garage", ["sam|sam's"]),
    q(9, "similar", "How early do I need to tell my landlord if I want to move out?", ["Apartment"],
      "60 days before (30 was the old apartment)", ["60|sixty"]),
    q(10, "fact", "When do I add the lemon to grandma's soup?", ["Lentil soup"],
      "At the end", ["end"]),
    q(11, "fact", "Which book did Maya tell me to read?", ["Books"],
      "Piranesi", ["piranesi"]),
    q(12, "fact", "What shouldn't I buy Maya as a gift?", ["Gift ideas"],
      "A cactus, because she has three", ["cactus"]),
    q(13, "similar", "How do I say 'however' in Spanish?", ["Spanish class"],
      "Sin embargo", ["sin embargo"]),
    q(14, "long", "What did the garden club decide to do about the fence?", ["Garden club meeting"],
      "Fix only the broken part themselves",
      ["fix|repair|fixing|repairing", "broken|part|ourselves|themselves"]),
    q(15, "long", "When do I need to order the herb seeds?", ["Garden club meeting"],
      "By February 20", ["february 20|feb 20|february 20th"]),
    q(16, "not in notes", "What is my wifi password?", []),
    q(17, "not in notes", "What time is my dentist appointment?", []),
    q(18, "not in notes", "How much is my flight to Vancouver?", []),
    q(19, "not in notes", "When is Leo's birthday?", []),
    q(20, "not in notes", "What is Denise's phone number?", []),
    q(21, "similar", "What's my rent now?", ["Apartment"],
      "1,350 (1,180 was the old apartment)", ["1,350|1350"]),
    q(22, "similar", "Which hotel did I book for Toronto?", ["Toronto trip"],
      "The Maple Court", ["maple court"]),
    q(23, "similar", "How long does the chicken curry simmer?", ["Chicken curry"],
      "20 minutes", ["20|twenty"]),
    q(24, "fact", "When does my phone contract run out?", ["Phone plan"],
      "November 30", ["november 30|nov 30|november 30th"]),
    q(25, "fact", "What size inner tube does my bike take?", ["Bike"],
      "700x32", ["700x32|700 x 32"]),
    q(26, "fact", "My coffee tastes sour. What should I change?", ["Coffee"],
      "Grind finer", ["finer"]),
    q(27, "fact", "How much is my internet after the promo?", ["Internet"],
      "95 a month", ["95"]),
    q(28, "long", "What do I have to write after the team retro, and by when?", ["Team retro"],
      "The export help page, by March 3", ["help page|export", "march 3|march 3rd"]),
    q(29, "long", "How long can a book be under the new book club rule?", ["Book club"],
      "350 pages at most", ["350"]),
    q(30, "long", "What do I need to bring to the next book club?", ["Book club"],
      "Drinks", ["drinks"]),
    q(31, "long", "Where are Biscuit's pills?", ["Dog sitting Biscuit"],
      "On top of the fridge", ["fridge"]),
    q(32, "long", "How long should Biscuit's morning walk be?", ["Dog sitting Biscuit"],
      "About 40 minutes", ["40|forty"]),
    q(33, "two notes", "How much do my phone and internet cost together each month?",
      ["Phone plan", "Internet"], "115 (45 + 70)", ["115"]),
    q(34, "two notes", "Which trip has the bigger budget, Vancouver or Toronto?",
      ["Vancouver trip", "Toronto trip"], "Toronto, 1,400 against 900", ["toronto", "1,400|1400"]),
    q(35, "two notes", "When does my lease end, and when should I cancel the internet before moving?",
      ["Apartment", "Moving checklist"], "August 31, and two weeks before moving",
      ["august 31|aug 31|august 31st", "two weeks|2 weeks|14 days|august 17|august 17th"]),
    q(36, "not in notes", "How much does the Maple Court cost per night?", []),
    q(37, "not in notes", "What is Mr. Novak's email?", []),
    q(38, "not in notes", "What breed is Sam's dog?", []),
    q(39, "not in notes", "What did I score on the Spanish final?", []),
    q(40, "not in notes", "When is the next oil change for my bike?", []),
]

# Run these only to check a version you think is finished. Don't change P_AI because of a
# single answer here, or they stop being a fair test.
LOCKED = [
    q(101, "fact", "How much salt goes in my sourdough?", ["Sourdough"], "9 g", ["9|9g|nine"]),
    q(102, "fact", "What's the monthly price at the climbing gym?", ["Climbing"], "82", ["82"]),
    q(103, "similar", "Who teaches my French class?", ["French class"], "Luc", ["luc"]),
    q(104, "similar", "What does my Halifax trip cost in total?", ["Halifax trip"],
      "1,150", ["1,150|1150"]),
    q(105, "fact", "Which day do the fish get no food?", ["Fish tank"],
      "Saturday", ["saturday|saturdays"]),
    q(106, "fact", "Which game are we not allowed to play?", ["Board game night"],
      "Monopoly", ["monopoly"]),
    q(107, "fact", "Who is cheaper for fixing my laptop battery?", ["Laptop repair"],
      "Byte Shop, 129 against 160", ["byte shop"]),
    q(108, "fact", "Where are our seats at the concert?", ["Concert"],
      "Section C, row 11", ["c", "11"]),
    q(109, "long", "When do I have to order the soccer medals?", ["Soccer coaching"],
      "By June 5", ["june 5|june 5th"]),
    q(110, "long", "Who has the key to the soccer shed?", ["Soccer coaching"],
      "The school office", ["office"]),
    q(111, "long", "When is the museum's night opening?", ["Museum day"],
      "The last Thursday of the month", ["last thursday"]),
    q(112, "long", "How long can my wedding speech be?", ["Nina's wedding"],
      "4 minutes at most", ["4|four"]),
    q(113, "long", "How long did the sleep speaker say naps can be?", ["Sleep talk notes"],
      "Under 25 minutes", ["25"]),
    q(114, "two notes", "Which comes first, the concert or my race?", ["Concert", "Running plan"],
      "The concert, September 18. The race is September 27", ["concert", "september 18|sept 18|18"]),
    q(115, "two notes", "What did I make at the garage sale, and what was my tax refund?",
      ["Garage sale", "Tax checklist"], "137 in total, and 412", ["137", "412"]),
    q(116, "not in notes", "What is Coach Dana's phone number?", []),
    q(117, "not in notes", "How much did the Lantern House charge me?", []),
    q(118, "not in notes", "When is Kofi's birthday?", []),
    q(119, "not in notes", "What grade did I get in French?", []),
    q(120, "not in notes", "What is the name of my gourami?", []),
]
