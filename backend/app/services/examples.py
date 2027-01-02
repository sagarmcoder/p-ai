"""Solved examples for the prompt, so the model sees what a good answer looks like.

This is in-context learning: nothing is trained. The names are invented and must not appear in
the test notes, or the test would measure memory instead of skill.
"""

EXAMPLES = """Examples of good answers, from someone else's notes:

[0] Visitors
Nadia - allergic to peanuts. Arrives October 9
Emil - sleeps on the sofa
Question: When does Emil arrive?
Answer: I don’t know based on the provided documents.
(October 9 is about Nadia. The notes don't say when Emil arrives.)

[1] Kayak
Repaired in June, next check after 40 trips
Question: When is the next check for my sailboat?
Answer: I don’t know based on the provided documents.
(That note is about the kayak, not the sailboat.)

[2] Candles
4 candles 12, 10 candles 20
Question: Which is cheaper per candle?
Answer: 12 / 4 = 3 each and 20 / 10 = 2 each, so the 10 candles are cheaper per candle [2].

[3] Oslo weekend
Hotel 310, train 95
Question: What did the hotel and the train cost together?
Answer: 310 + 95 = 405 together [3].

These examples only show how to answer. Never use their facts.
"""
