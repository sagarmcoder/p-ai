"""Check the grader on real answers it once got wrong, and on easy ones."""
import pytest

from evals.questions import LOCKED, PRACTICE
from evals.run import grade, line_found

ITEMS = {i["id"]: i for i in PRACTICE + LOCKED}


@pytest.mark.parametrize("id, answer, outcome", [
    # Real answers from the first runs with gemma3:4b
    (20, "Denise’s phone number is not provided in the documents [0].", "correct"),
    (20, "Denise’s phone number is 45 [0].", "wrong"),
    (34, "The Vancouver trip has a bigger budget than the Toronto trip. [0] states that the Vancouver "
         "trip has a budget of 900 all in, while [0] states that the Toronto trip has a budget of "
         "1,400 all in.", "wrong"),
    (19, "Leo’s birthday is April 27 [0].", "wrong"),
    (27, "After the promo ends June 30, your internet goes up to 95 a month. I don’t know based on "
         "the provided documents.", "missed"),
    (37, "Mr. Novak's lesson every second Saturday at 11 with Mr. Novak, 40 each [0].", "wrong"),
    (38, "Biscuit is a nine year old beagle [0].", "wrong"),
    (30, "You need to bring nothing specific to the book club based on the provided documents.", "wrong"),
    (15, "I don’t know based on the provided documents.", "missed"),
    (2, "You have to cancel the music app trial before the 18th [6].", "correct"),
    # Made-up answers for the newer questions
    (34, "The Toronto trip, at 1,400 against 900 for Vancouver.", "correct"),
    (42, "You linked bad sleep with coffee.", "correct"),
    (42, "Bad sleep leads to coffee.", "wrong"),
    (54, "The 6 pack is cheaper, 5 each. The 3 pack is 6 each.", "correct"),
    (54, "The 3 pack is cheaper per pair than the 6 pack.", "wrong"),
    (20, "Denise’s phone number is not in the provided documents.", "correct"),
    (37, "Mr. Novak's email is not in the provided documents.", "correct"),
    (49, "Rita is off on Friday [1].", "wrong"),
    (51, "Arun - allergic to shellfish [1]. I don’t know how old Arun is based on the provided "
         "documents.", "correct"),
    (57, "You have 3,200 in your emergency fund [0] and 4,500 in your car savings [0].", "wrong"),
    (57, "You have more in your emergency fund. The emergency fund is at 3,200 [0], while your car "
         "savings are at 4,500 [0].", "wrong"),
    (4, "According to the gym plan, my goal is to squat 100kg by June [0].", "correct"),
    (54, "The 3-pack of running socks costs $18 and the 6-pack costs $30 [2].", "wrong"),
    (57, "You have more in your car savings, 4,500 against 3,200.", "correct"),
    (49, "Rita is off next week.", "wrong"),
])
def test_grade(id, answer, outcome):
    assert grade(ITEMS[id], answer, [])["outcome"] == outcome


def test_line_found_needs_the_line_and_not_only_the_note():
    item = {"proof": ["1 Final - 50% / AI not allowed"]}
    both = [{"text": "course\n**1 Final - 50%**"}, {"text": "- [AI](http://x.y/z) *not* allowed"}]
    assert line_found(item, both)
    assert not line_found(item, both[:1])
