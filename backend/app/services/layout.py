"""Cut a note where its writer separated things.

Nothing here knows about a certain person, note or question. Each step has its own switch:
- basic: today's cutting, plus divider lines. Any line of one repeated symbol is a divider.
- full: also bold titles, headings as hints, and long topics cut where there is a real gap.
"""
import re
from dataclasses import dataclass

from . import chunker, note_layout
from .note_layout import BOLD_LINE, HEADING

FENCE = re.compile(r"\s*(```|~~~)")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def lines_with_words(text: str) -> list[str]:
    return [line for line in text.split("\n") if re.search(r"\w", line)]


@dataclass
class Piece:
    label: str  # the note's title, and a heading if there is one. Search uses this
    body: str  # the writer's own words, unchanged
    intro: str = ""  # what the model reads above the body, when it differs from the label
    starts_topic: bool = True  # False when a long topic was cut and this piece carries it on

    @property
    def for_search(self) -> str:
        return f"{self.label}\n{self.body}"

    @property
    def for_model(self) -> str:
        return f"{self.intro or self.label}\n{self.body}"

    @property
    def lines_for_search(self) -> list[str]:
        """Each line on its own, with the label, so a short fact still says what it's about."""
        return [f"{self.label}\n{line.strip()}"
                for line in lines_with_words(self.body)] or [self.for_search]


class Plain(Piece):
    """A piece without a label, from before notes were read by their layout."""

    def __init__(self, body: str):
        super().__init__("", body)

    for_search = for_model = property(lambda self: self.body)


def is_divider(line: str) -> bool:
    """True for =====, - - -, ~~~~~ and so on. Exports may put a backslash before a symbol."""
    marks = re.sub(r"[\s\\]", "", line)
    return len(marks) >= 3 and len(set(marks)) == 1 and not marks[0].isalnum() and marks[0] not in "`|"


def _marked(text: str) -> list[tuple[str, bool]]:
    """Every line, and whether it is inside a block of code, which keeps its own layout."""
    marked, in_code = [], False
    for line in text.replace("\r\n", "\n").split("\n"):
        fence = bool(FENCE.match(line)) and not (is_divider(line) and not in_code)
        marked.append((line.rstrip(), in_code or fence))
        in_code ^= fence
    return marked


def basic(title: str, text: str) -> list[Piece]:
    """Today's cutting, where a divider line counts as a gap."""
    with_gaps = "\n".join("\n\n" if is_divider(line) and not code else line
                          for line, code in _marked(text))
    return [Piece(*chunk.split("\n", 1)) for chunk in note_layout.chunks(title, with_gaps)]


def full(title: str, text: str, limit: int = chunker.TARGET) -> list[Piece]:
    title, pieces = title.strip(), []
    lines: list[str] = []
    hints: list[str] = []
    used = True  # whether any text was found under the hints yet

    def close():
        nonlocal used
        topic = "\n".join(lines).strip("\n")
        lines.clear()
        if topic.strip():
            used = True
            heading = " > ".join(hints)
            label = f"{title} > {heading}" if heading else title
            intro = f"{title} (found under this heading: {heading})" if heading else ""
            pieces.extend(Piece(label, body, intro, starts_topic=i == 0)
                          for i, body in enumerate(_fit(topic, limit)))

    def drop_hints():
        # A heading with nothing under it may be a note in itself, so it is kept as text.
        nonlocal used
        if hints and not used:
            pieces.append(Piece(title, "\n".join(hints)))
        hints.clear()
        used = True

    blanks = 2  # the start of a note is a gap too
    for line, code in _marked(text):
        if not line and not code:
            blanks += 1
            lines.append(line)
            continue
        heading = None if code else HEADING.fullmatch(line)
        bold = None if code or not blanks else BOLD_LINE.fullmatch(line)
        if not code and is_divider(line):
            close()
            drop_hints()
            blanks = 2
            continue
        if heading or bold:
            close()
            if used:
                hints.clear()
            words = (heading or bold)[1].strip(" :*#")
            if words and words != title:
                hints.append(words)
                used = False
            blanks = 2
            continue
        if blanks >= 2:
            close()
        lines.append(line)
        blanks = 0
    close()
    drop_hints()
    return pieces


def _fit(topic: str, limit: int) -> list[str]:
    """Cut a long topic at its biggest gap, or else at the end of a line, nearest the middle."""
    topic = topic.strip("\n")
    if len(topic) <= limit:
        return [topic] if topic.strip() else []
    breaks = list(re.finditer(r"\n+", topic))
    if not breaks:
        return _fit_line(topic, limit)
    biggest = max(len(b[0]) for b in breaks)
    middle = len(topic) / 2
    cut = min((b for b in breaks if len(b[0]) == biggest), key=lambda b: abs(b.start() - middle))
    return _fit(topic[:cut.start()], limit) + _fit(topic[cut.end():], limit)


def _fit_line(line: str, limit: int) -> list[str]:
    """One very long line: cut after sentences. Text without any is cut between words."""
    parts = []
    for sentence in SENTENCE_END.split(line):
        parts += [sentence] if len(sentence) <= limit else sentence.split(" ")
    pieces, current = [], ""
    for part in parts:
        if current and len(current) + 1 + len(part) > limit:
            pieces.append(current)
            current = part
        else:
            current = f"{current} {part}" if current else part
    return pieces + [current]
