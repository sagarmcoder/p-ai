import pytest

from app.config import settings
from app.services import answering, generator

NOTES = [("garden", "garden\nwater the beans every 3 days", 0)]
QUESTION = "how often do i water the beans?"


@pytest.fixture
def replies(monkeypatch):
    """Answer with these replies in order, and keep the prompts."""
    queue, prompts = [], []
    monkeypatch.setattr(settings, "SECOND_LOOK", True)
    monkeypatch.setattr(generator, "complete", lambda p, schema=None: prompts.append(p) or queue.pop(0))
    return queue, prompts


def test_a_good_answer_is_asked_once(replies):
    queue, prompts = replies
    queue += ["Every 3 days."]
    assert answering.answer(QUESTION, NOTES) == (None, "Every 3 days.")
    assert len(prompts) == 1


def test_a_plain_i_dont_know_is_asked_once(replies):
    queue, prompts = replies
    queue += ["I don’t know based on the provided documents."]
    answering.answer(QUESTION, NOTES)
    assert len(prompts) == 1


@pytest.mark.parametrize("first", [
    "Every 3 days. I don’t know based on the provided documents.",  # says both
    "Every 3 days, or 258.",  # a number that isn't in the notes
])
def test_the_model_looks_again_and_its_second_answer_stands(replies, first):
    queue, prompts = replies
    queue += [first, "Every 3 days."]
    steps, answer = answering.answer(QUESTION, NOTES)
    assert answer == "Every 3 days."
    assert first in prompts[1] and first in steps
