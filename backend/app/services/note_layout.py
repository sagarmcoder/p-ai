"""Read a note by its layout, so separate thoughts don't get mixed together.

Code handles what it can see for certain: blank lines and titles. The chat model gets the
rest as LEGEND.
"""
import re

from . import chunker

HEADING = re.compile(r"#{1,6}\s+(.+)")
BOLD_LINE = re.compile(r"\*\*([^*]+)\*\*:?")

LEGEND = """How to read these notes:
- They are loose thoughts that may connect. Get the sense of a note first, then answer.
- Things on the same line are about the same person or thing. The next line may be about someone else.
- Bullets and numbers belong with the line above them.
- An arrow means "related somehow". Do not say that one thing causes or leads to the other.
- A title is only a hint about what is under it.
- Bold stood out to the writer. Italics are only tone.
- A full, clear sentence means what it says.
Only state a fact if a note says it about the exact person or thing in the question. You may say
that two things seem related.
"""

SHORT_LEGEND = """These are someone's messy notes to themselves. Get the sense of them, then answer like a helpful friend, in a sentence or two.
Lines next to each other can be about different people or things.
Give the answer or say you don't know, never both.
"""


def chunks(title: str, text: str) -> list[str]:
    """Split a note where two or more blank lines start a new thought.

    Every chunk begins with the note's title and the nearest subtitle, so it still makes sense
    on its own.
    """
    # Exported notes can have spaces inside blank lines, which would hide the break.
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    title, result, titles = title.strip(), [], []

    for thought in re.split(r"\n{3,}", "\n".join(lines).strip()):
        body = thought.strip().split("\n")
        # Titles become a label on the chunk instead of a chunk of their own.
        while body and (not body[0] or HEADING.fullmatch(body[0]) or BOLD_LINE.fullmatch(body[0])):
            line = body.pop(0)
            match = HEADING.fullmatch(line) or BOLD_LINE.fullmatch(line)
            if match and match[1].strip(" :*") != title:
                titles.append(match[1].strip(" :*"))
        if not body:
            continue  # only titles, so they belong to the next thought
        # Only the nearest title is the label. Lines above it may be bold facts, so they stay as text.
        label = f"{title} > {titles[-1]}" if titles else title
        content = "\n".join(titles[:-1] + body)
        result += [f"{label}\n{part}" for part in chunker.safe_chunks(content)]
        titles = []
    if titles:  # bold lines at the very end, with nothing under them
        result.append("\n".join([title] + titles))
    return result
