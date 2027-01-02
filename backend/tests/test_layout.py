"""Made-up notes that only check how notes are cut, never an answer or a score."""
from pathlib import Path

import pytest

from app.services.layout import basic, full, is_divider

NOTES = sorted(Path(__file__).parent.parent.glob("evals/notes*/*.md"))


def read(pieces):
    return [p.for_model for p in pieces]


@pytest.mark.parametrize("line, divider", [
    ("==========", True), ("-----", True), ("- - - -", True), ("~~~~", True), ("\\=\\=\\=\\=", True),
    ("••••••", True), ("———", True), ("--", False), ("| --- | --- |", False), ("-> call", False),
    ("1111", False), ("...and then", False), ("```", False),
])
def test_dividers_are_any_repeated_symbol(line, divider):
    assert is_divider(line) is divider


@pytest.mark.parametrize("cut", [basic, full])
def test_dividers_and_gaps_separate_topics(cut):
    text = "gym monday\n=====\nrent is due\n\n\ncall mom\n\nbuy milk"
    assert read(cut("random", text)) == [
        "random\ngym monday", "random\nrent is due", "random\ncall mom\n\nbuy milk"]


def test_basic_without_dividers_is_todays_cutting():
    from app.services import note_layout
    for path in NOTES:
        text = path.read_text(encoding="utf-8")
        if not any(is_divider(line) for line in text.split("\n")):
            assert read(basic(path.stem, text)) == note_layout.chunks(path.stem, text)


def test_a_heading_is_a_hint_until_the_next_heading_or_divider():
    text = "# Kitchen\npaint it\n\n\nnew tap\n# Garden\nweeds\n----\ncall mom"
    pieces = full("todo", text)
    assert read(pieces) == [
        "todo (found under this heading: Kitchen)\npaint it",
        "todo (found under this heading: Kitchen)\nnew tap",
        "todo (found under this heading: Garden)\nweeds",
        "todo\ncall mom"]
    assert pieces[0].for_search == "todo > Kitchen\npaint it"


def test_a_bold_line_is_a_title_only_when_it_stands_alone():
    text = "milk\n\n**Trip**\npack bags\n**not a title**\n\n**Call** Ana"
    assert read(full("random", text)) == [
        "random\nmilk",
        "random (found under this heading: Trip)\npack bags\n**not a title**\n\n**Call** Ana"]


def test_titles_with_nothing_under_them_are_kept():
    assert read(full("art", "**No phones**\n\n**Grading**\n1 essay\n\n**Ends May 3**")) == [
        "art (found under this heading: No phones > Grading)\n1 essay", "art\nEnds May 3"]


def test_code_is_not_cut_at_its_comments():
    assert len(full("readme", "```\n# install\n----\n\n\nrun\n```")) == 1


def test_a_long_topic_is_cut_at_the_gap_first():
    text = "\n".join(["first topic words"] * 4) + "\n\n" + "\n".join(["second topic words"] * 3)
    bodies = [p.body for p in full("log", text, limit=100)]
    assert bodies == ["\n".join(["first topic words"] * 4), "\n".join(["second topic words"] * 3)]


def test_without_a_gap_it_is_cut_at_the_end_of_a_line():
    lines = [f"line number {i}" for i in range(40)]
    pieces = full("log", "\n".join(lines), limit=100)
    assert all(len(p.body) <= 100 for p in pieces)
    assert [line for p in pieces for line in p.body.split("\n")] == lines


def test_one_long_line_is_cut_after_a_sentence():
    text = " ".join(f"This is sentence {i}." for i in range(20))
    pieces = full("talk", text, limit=100)
    assert all(p.body.endswith(".") and len(p.body) <= 100 for p in pieces)
    assert " ".join(p.body for p in pieces) == text


@pytest.mark.parametrize("cut", [basic, full])
def test_no_words_are_lost_in_any_test_note(cut):
    def words(text):
        return set("".join(c if c.isalnum() else " " for c in text).split())
    for path in NOTES:
        text = path.read_text(encoding="utf-8")
        assert words(text) <= words("\n".join(read(cut(path.stem, text))))


def test_each_line_is_searched_with_its_label():
    piece = full("art class", "# Rules\n1 essay - 40%\n\n| --- |\nno phones")[0]
    assert piece.lines_for_search == ["art class > Rules\n1 essay - 40%", "art class > Rules\nno phones"]


def test_a_piece_knows_if_it_carries_on_a_long_topic():
    pieces = full("log", "\n".join(["some words here"] * 12) + "\n\n\nnew topic", limit=100)
    assert [p.starts_topic for p in pieces] == [True] + [False] * (len(pieces) - 2) + [True]
    assert len(pieces) > 2
