from app.services.answer_steps import I_DONT_KNOW, split

STEPS = "About: trips\nLines: budget 900, budget 1,400\nEnough: yes\nWork: 1,400 is more\n"


def test_only_the_answer_is_kept():
    steps, answer = split(STEPS + "Answer: Toronto [1].")
    assert answer == "Toronto [1]."
    assert steps.startswith("About: trips")


def test_decorated_labels_are_understood():
    assert split("**Enough:** yes\n**Answer:** Toronto")[1] == "Toronto"
    assert split("3. Enough: yes\n5. Answer: Toronto")[1] == "Toronto"


def test_an_answer_is_dropped_when_the_check_said_no():
    assert split("Lines: Birthday April 27\nEnough: no\nAnswer: April 27")[1] == I_DONT_KNOW
    assert split("**Enough:** No, it is about Mom\n**Answer:** April 27")[1] == I_DONT_KNOW


def test_without_labels_everything_is_the_answer():
    assert split("Toronto [1].") == ("", "Toronto [1].")
