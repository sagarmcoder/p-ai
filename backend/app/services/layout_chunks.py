"""Cut a note where its writer separated things: dividers, headings and blank lines.

Nothing here knows about a certain person, note or question. A divider is any line made only of
one repeated symbol, whichever symbol that is.
"""
import re

from . import chunker
from .note_layout import BOLD_LINE, HEADING

FENCE = re.compile(r"\s*(```|~~~)")


def is_divider(line: str) -> bool:
    """True for =====, - - -, ~~~~~ and so on. Exports may put a backslash before a symbol."""
    marks = re.sub(r"[\s\\]", "", line)
    return len(marks) >= 3 and len(set(marks)) == 1 and not marks[0].isalnum()


def _sections(text: str) -> list[tuple[list[str], list[str]]]:
    """Return (headings above it, lines) for each section."""
    sections, headings, lines = [], [], []
    blanks, in_code = 0, False

    def close():
        if any(line.strip() for line in lines):
            sections.append(([h for _, h in headings], lines.copy()))
        lines.clear()

    for line in text.replace("\r\n", "\n").split("\n"):
        line = line.rstrip()
        if FENCE.match(line) or in_code:  # code keeps its own layout
            if FENCE.match(line):
                in_code = not in_code
            lines.append(line)
            blanks = 0
            continue
        if not line:
            blanks += 1
            lines.append(line)
            continue
        heading = HEADING.fullmatch(line)
        if is_divider(line):
            close()
        elif heading:
            close()
            level = len(line) - len(line.lstrip("#"))
            headings[:] = [h for h in headings if h[0] < level] + [(level, heading[1].strip(" :*#"))]
        else:
            # A bold line on its own, after a gap, works like a small heading for what follows.
            if blanks >= 2 or (blanks and BOLD_LINE.fullmatch(line)):
                close()
            lines.append(line)
        blanks = 0
    close()
    return sections


def _fit(lines: list[str], limit: int) -> list[str]:
    """Keep a section whole if it fits. Otherwise cut between paragraphs, then between lines."""
    text = "\n".join(lines).strip("\n")
    if len(text) <= limit:
        return [text]
    for gap in ("\n\n", "\n"):
        parts = [p for p in text.split(gap) if p.strip()]
        if len(parts) > 1:
            pieces, current = [], ""
            for part in parts:
                joined = f"{current}{gap}{part}" if current else part
                if len(joined) <= limit:
                    current = joined
                    continue
                if current:
                    pieces.append(current)
                current = part
            pieces.append(current)
            return [small for p in pieces for small in _fit(p.split("\n"), limit)]
    return list(chunker.safe_chunks(text))  # one very long line


def chunks(title: str, text: str, limit: int = chunker.TARGET) -> tuple[list[str], int]:
    """Return the pieces of a note, and how many sections were cut only because they were too long.

    Every piece starts with the note's title and the headings above it, so it makes sense alone.
    """
    title, result, too_long = title.strip(), [], 0
    for headings, lines in _sections(text):
        label = " > ".join([title] + [h for h in headings if h and h != title])
        pieces = _fit(lines, limit)
        too_long += len(pieces) > 1
        result += [f"{label}\n{piece}" for piece in pieces]
    return result, too_long
