import random

import pytest

from evals.mine import parse, rearranged, shuffled
import evals.mine as mine

TEXT = """# My test questions
## 1
Question: How much was lunch?
Answer: 12
Must have: 12 | twelve ; soup
Note: Money
Proof: lunch 12, soup

## 2
Question: What's my shoe size?
Note: none
"""
NOTE = "# Title\n\nfirst thought\nstill first\n\n\n**Food**\n\n\nsoup 12\n\n\nlast thought\n"


def test_questions_are_read_from_the_file():
    first, second = parse(TEXT)
    assert first["must_include"] == ["12|twelve", "soup"] and first["notes"] == ["Money"]
    assert second["notes"] == [] and second["kind"] == "not in notes"


def test_an_answer_can_need_two_notes():
    item = parse("## 1\nQuestion: Which?\nMust have: 5\nMust not have: b is | 3 is\nNote: A + B\nProof: a 5 + b 3\n")[0]
    assert item["must_exclude"] == ["b is|3 is"]
    assert item["notes"] == ["A", "B"] and item["proof"] == ["a 5", "b 3"]


def test_a_question_without_something_to_check_is_refused():
    with pytest.raises(SystemExit):
        parse("## 1\nQuestion: Hm?\nNote: Money\n")


def test_shuffling_keeps_every_line_and_repeats_with_the_same_seed():
    lines = lambda t: sorted(line for line in t.split("\n") if line)  # noqa: E731
    versions = {shuffled(NOTE, random.Random(seed)) for seed in range(20)}
    assert len(versions) > 1
    for version in versions:
        assert lines(version) == lines(NOTE)
        assert "**Food**\n\n\nsoup 12" in version and "first thought\nstill first" in version
    assert shuffled(NOTE, random.Random(7)) == shuffled(NOTE, random.Random(7))


def test_the_original_notes_are_never_changed(tmp_path, monkeypatch):
    monkeypatch.setattr(mine, "HOME", tmp_path / "test")
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "a.md").write_text(NOTE)
    copy = rearranged(notes, 1)
    assert (notes / "a.md").read_text() == NOTE
    assert copy != notes and (copy / "a.md").exists()
