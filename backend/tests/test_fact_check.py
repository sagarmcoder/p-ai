from app.services.fact_check import problem

GIFTS = ("Gift ideas", "Gift ideas\nMom - blue scarf. Birthday April 27\nLeo - headlamp for camping", 0)
CAR = ("Car", "Car\nOil change done in October at 88,000 km\nNext one at 94,000 km", 0)
DOG = ("Dog sitting Biscuit", "Dog sitting Biscuit\nHe is a nine year old beagle", 0)
RENT = ("Apartment", "Apartment\nRent is 1,350, due on the 1st", 0)
TITLED = ("work stuff friday", "work stuff friday\nRita starts June 1", 1)


def test_a_fact_from_someone_elses_line_is_caught():
    assert "Mom" in problem("When is Leo's birthday?", "Leo’s birthday is April 27 [0].", [GIFTS])
    assert problem("When is Mom's birthday?", "Mom's birthday is April 27 [0].", [GIFTS]) is None


def test_a_fact_about_something_else_is_caught():
    assert problem("When is the next oil change for my bike?", "At 94,000 km [0].", [CAR])
    assert problem("What breed is Sam's dog?", "Sam's dog is a nine year old beagle.", [DOG])


def test_a_title_is_not_a_fact():
    assert "friday" in problem("When is Rita off?", "Rita is off on Friday [1].", [TITLED])
    assert problem("Who starts on June 1?", "Rita starts on June 1 [1].", [TITLED]) is None


def test_right_answers_pass_however_they_are_spelled():
    assert problem("What's my rent now?", "$1350 [0]", [RENT]) is None
    assert problem("At what mileage is my next oil change?", "Next one at 94,000 km [0]", [CAR]) is None


def test_a_number_that_is_not_in_the_notes_is_caught_unless_it_was_worked_out():
    assert problem("What's my rent now?", "It is 1,400 [0].", [RENT])
    assert problem("How much is rent and parking in total?", "It is 1,400 [0].", [RENT], worked_out=True) is None
