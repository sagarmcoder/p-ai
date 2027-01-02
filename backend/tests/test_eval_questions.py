"""Check the evaluation's ground truth against the made-up notes. Needs no database or models."""
from pathlib import Path

import pytest

from evals.mixed import MIXED
from evals.questions import LOCKED, PRACTICE

NOTES = {p.stem: p.read_text(encoding="utf-8")
         for folder in ("notes", "notes_mixed")
         for p in (Path(__file__).parent.parent / "evals" / folder).glob("*.md")}
ALL = PRACTICE + LOCKED + MIXED


@pytest.mark.parametrize("item", [i for i in ALL if i["notes"]], ids=lambda i: str(i["id"]))
def test_every_answer_is_quoted_from_its_note(item):
    assert len(item["proof"]) == len(item["notes"])
    for note, quote in zip(item["notes"], item["proof"]):
        assert quote in NOTES[note]


def test_ids_are_unique():
    assert len({i["id"] for i in ALL}) == len(ALL)


def test_locked_questions_use_different_notes():
    used = lambda items: {n for i in items for n in i["notes"]}  # noqa: E731
    assert not used(PRACTICE) & used(LOCKED)
