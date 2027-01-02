"""Make the model work through fixed steps, then keep only its answer.

The model writes its evidence before its conclusion, so it can't commit to an answer first.
"""
import re

I_DONT_KNOW = "I don’t know based on the provided documents."

INSTRUCTIONS = """Work through these steps in order. Write each one on its own line, starting with its label.
About: who or what the question is about, and what it asks for.
Lines: copy the lines from the context that are about that exact person or thing.
Enough: yes if those lines answer the question, otherwise no.
Work: compare, add or combine if the question needs it, otherwise none.
Answer: one or two full sentences with the [index] of the source. If Enough is no, say: “I don’t know based on the provided documents.”
"""


def _label(name: str) -> re.Pattern:
    # Models often decorate labels, for example "**Answer:**" or "5. Answer:".
    return re.compile(rf"^[\s*#\d.\-]*{name}\s*\**\s*:\**\s*", re.IGNORECASE | re.MULTILINE)


def split(raw: str) -> tuple[str, str]:
    """Return (steps, answer). If the model skipped the labels, all of it is the answer."""
    found = list(_label("Answer").finditer(raw))
    if not found:
        return "", raw.strip()
    steps, answer = raw[:found[-1].start()].strip(), raw[found[-1].end():].strip()

    enough = _label("Enough").search(steps)
    if enough and re.match(r"no\b", steps[enough.end():], re.IGNORECASE):
        return steps, I_DONT_KNOW  # the check failed, so don't trust an answer written anyway
    return steps, answer or I_DONT_KNOW
