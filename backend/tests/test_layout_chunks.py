import pytest

from app.services.layout_chunks import chunks, is_divider


@pytest.mark.parametrize("line, divider", [
    ("==========", True), ("-----", True), ("- - - -", True), ("~~~~", True), ("\\=\\=\\=\\=", True),
    ("••••••", True), ("--", False), ("| --- | --- |", False), ("-> call", False), ("1111", False),
    ("...and then", False),
])
def test_dividers_are_any_repeated_symbol(line, divider):
    assert is_divider(line) is divider


def test_dividers_and_two_blank_lines_separate_topics():
    assert chunks("random", "gym monday\n=====\nrent is due\n\n\ncall mom\n\nbuy milk")[0] == [
        "random\ngym monday", "random\nrent is due", "random\ncall mom\n\nbuy milk"]


def test_headings_label_everything_under_them():
    text = "# House\n\nintro\n## Kitchen\npaint it\n\n\nnew tap\n## Garden\nweeds\n# Car\noil"
    assert chunks("todo", text)[0] == [
        "todo > House\nintro", "todo > House > Kitchen\npaint it", "todo > House > Kitchen\nnew tap",
        "todo > House > Garden\nweeds", "todo > Car\noil"]


def test_no_words_are_lost():
    text = "# a\n**b**\n**c**\n\nd\n\n**e**\nf\n***\n\n# g\n\n| h | i |\n| --- | --- |\n| j | k |"
    joined = " ".join(chunks("t", text)[0])
    assert all(letter in joined for letter in "abcdefhijk")


def test_code_is_not_cut_at_its_comments():
    assert len(chunks("readme", "```\n# install\n----\nrun\n```")[0]) == 1


def test_long_sections_are_cut_between_lines_and_counted():
    lines = [f"line number {i}" for i in range(40)]
    pieces, too_long = chunks("log", "\n".join(lines), limit=100)
    assert too_long == 1
    assert [x for p in pieces for x in p.split("\n")[1:]] == lines
