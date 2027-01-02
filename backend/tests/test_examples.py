import re
from pathlib import Path

from app.services.examples import EXAMPLES

NOTES = Path(__file__).parent.parent / "evals" / "notes"


def test_the_examples_do_not_give_away_the_test():
    words = {w for note in NOTES.glob("*.md") for w in re.findall(r"\w+", note.read_text().lower())}
    for name in ("nadia", "emil", "kayak", "sailboat", "candles", "oslo"):
        assert name in EXAMPLES.lower()
        assert name not in words
