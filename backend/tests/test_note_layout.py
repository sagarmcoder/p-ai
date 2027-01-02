from app.services import note_layout


def test_two_blank_lines_start_a_new_chunk_and_one_does_not():
    text = "leg day tuesday\n\nbring water\n\n\ncall the bank"
    assert note_layout.chunks("random", text) == [
        "random\nleg day tuesday\n\nbring water",
        "random\ncall the bank",
    ]


def test_blank_lines_that_hold_spaces_still_count():
    assert len(note_layout.chunks("random", "one  \n  \n  \ntwo  ")) == 2


def test_titles_label_the_chunk_below_them():
    text = "# work\n\n\n**dashboard**\ncolour → blue\n\n\nFarah is off"
    assert note_layout.chunks("work", text) == [
        "work > dashboard\ncolour → blue",
        "work\nFarah is off",
    ]


def test_bold_inside_a_sentence_is_kept_as_text():
    assert note_layout.chunks("random", "**call Priya** about seeds") == [
        "random\n**call Priya** about seeds"
    ]


def test_empty_note_has_no_chunks():
    assert note_layout.chunks("empty", "# empty\n\n") == []


def test_bold_lines_in_a_row_are_all_kept():
    text = "**No phones in class**\n**Grading**\n1 essay - 40%\n\n\n**Ends May 3**"
    assert note_layout.chunks("art", text) == [
        "art > Grading\nNo phones in class\n1 essay - 40%",
        "art\nEnds May 3",
    ]
