"""Questions on notes that look very different from the first set: tables, a transcript, lecture
notes, an error log, a journal, an email, a policy, a checklist, and a note full of typos.

They were written after the code and rules they test, and before any model answered them, to see
if P_AI only does well on the kind of note it was built with. The first set of notes is loaded
too, so search has to find the right one among all of them.
"""
from evals.questions import NOT_IN_NOTES, q


def m(id, kind, question, note, truth, proof, must_include=(), must_exclude=()):
    item = q(id, kind, question, [note] if note else [], truth, must_include, must_exclude)
    return {**item, "proof": [proof] if note else proof}


MONEY, FUNDS, STANDUP = "Money review", "Investments log", "Standup Tuesday"
LECTURE, BUG, JOURNAL = "Databases lecture 4", "Fixing the login bug", "January journal"
EMAIL, SHOP = "Email from the building", "reciept bike shop + stuff to rmember"
POLICY, WEEKEND = "Renters insurance", "Weekend list"

MIXED = [
    m(201, "table", "How much did I spend on food in October?", MONEY, "610",
      "| October | 4,350 | 1,350 | 610 | 220 | 700 |", ["610"]),
    m(202, "table", "In which month did I put away the most money?", MONEY, "September, 900",
      "| September | 4,350 | 1,350 | 455 | 180 | 900 |", ["september"]),
    m(203, "finance", "How much is left on my student loan?", MONEY, "11,400",
      "The student loan is at 11,400, down from 13,900", ["11,400|11400"]),
    m(204, "finance", "Which video service should I drop, the 17 one or the 14 one?", MONEY, "The 14 one",
      "Two video services, 17 and 14, drop the cheaper one", ["14"],
      ["drop the 17|drop the $17|the 17 one should"]),
    m(205, "finance", "Who does my taxes and how much does she charge?", MONEY, "Yelena, 120",
      "her name is Yelena and she charges 120", ["yelena", "120"]),
    m(206, "table", "How many bond fund units did I buy?", FUNDS, "40",
      "| May 6 | Bond fund | 40 | 12.25 | 5 |", ["40|forty"]),
    m(207, "table", "How many units of the world index fund do I have in total?", FUNDS, "45 (20 + 15 + 10)",
      "| Oct 1 | World index fund | 10 | 36.00 | 0 |", ["45"]),
    m(208, "finance", "What should I do if my investments drop 20 percent?", FUNDS, "Nothing for a week",
      "if it drops 20 percent, do nothing for a week", ["nothing|wait", "week"]),
    m(209, "not in notes", "How much did I make from selling my funds?", None, NOT_IN_NOTES,
      "The log says nothing was sold", [], ["31.50|33|36|12.25"]),
    m(210, "transcript", "Who is doing the weekly report while Farah is away?", STANDUP, "Rita",
      "Rita: I'll take it.", ["rita"]),
    m(211, "transcript", "What is Jonas working on?", STANDUP, "The login bug",
      "Jonas: still on the login bug", ["login"]),
    m(212, "transcript", "When is the release now?", STANDUP, "Monday",
      "release moves from Thursday to Monday", ["monday"]),
    m(213, "not in notes", "When is Rita going on leave?", None, NOT_IN_NOTES,
      "Farah goes on leave from the 19th, not Rita", [], ["19th|19"]),
    m(214, "lecture", "What does durable mean in ACID?", LECTURE, "Saved data survives a power cut",
      "durable: once it says saved, a power cut can't lose it", ["saved|lose|lost", "power"]),
    m(215, "lecture", "What's the default isolation level in Postgres?", LECTURE, "Read committed",
      "read committed: you only see finished work. Default in Postgres", ["read committed"]),
    m(216, "lecture", "What is worth more, the exam or the project?", LECTURE, "The exam, 40 against 25",
      "Exam is worth 40, assignments 35, project 25", ["exam"],
      ["project is worth more|project is more"]),
    m(217, "lecture", "What won't be on the exam?", LECTURE, "Sharding",
      "exam will NOT cover sharding", ["sharding"]),
    m(218, "log", "How did we fix the white login page?", BUG, "A polyfill in main.js",
      "added a polyfill in `main.js`", ["polyfill"]),
    m(219, "log", "What was the cause of the login bug?", BUG, "The date library, on old browsers",
      "the date library uses a function that old browsers don't have", ["date library"]),
    m(220, "journal", "Why was I sleeping badly in January?", JOURNAL, "The new pillow",
      "Slept 8 hours!! It was the pillow.", ["pillow"]),
    m(221, "journal", "Are we staying at a cabin or a hotel with Omar?", JOURNAL, "The cabin",
      "We're going with the cabin, not the hotel.", ["cabin"], ["not the cabin"]),
    m(222, "journal", "Who wants to move to Lisbon?", JOURNAL, "Noor",
      "She is thinking of moving to Lisbon.", ["noor"]),
    m(223, "email", "When do I have to move my car out of the garage?", EMAIL, "February 20, by 8 am",
      "All vehicles must be out by 8 am.", ["20|20th", "8"]),
    m(224, "email", "How long will the water be off?", EMAIL, "9 am to 2 pm on February 18, 5 hours",
      "February 18 from 9 am to 2 pm", ["2 pm|2pm|5 hours|five hours"]),
    m(225, "typos", "How much did the brake pads cost?", SHOP, "28", "new brake pads 28 + labor 36",
      ["28"], ["cost 64|cost $64"]),
    m(226, "typos", "Where's my umbrella?", SHOP, "At the bike shop", "umbrela left there!!", ["bike shop"]),
    m(227, "policy", "How much do I pay first if there's water damage?", POLICY, "1,000",
      "For water damage you pay the first 1,000.", ["1,000|1000"]),
    m(228, "policy", "Is damage from a pet covered by my insurance?", POLICY, "No",
      "Not covered. Earthquakes, damage from pets", ["not covered|isn't covered|no|not"],
      ["yes|is covered"]),
    m(229, "checklist", "What's still left to do on my weekend list?", WEEKEND,
      "Drill, kitchen tap, bank, forms", "- [ ] return the drill to Kofi", ["drill", "tap", "bank", "forms"],
      ["haircut", "laundry"]),
    m(230, "checklist", "When is my haircut?", WEEKEND, "Sunday 1:30",
      "haircut moved from Saturday 11 to Sunday 1:30", ["sunday", "1:30"]),
]
