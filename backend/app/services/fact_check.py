"""Check, with plain code, that an answer's facts belong to who or what the question is about.

The model that makes a mistake tends to approve it too, so it shouldn't check itself. Two rules:
1. A date or number in the answer must be in the notes, not only in a note's title.
2. The fact must come from text about the person or thing in the question. A line that starts
   with someone else's name ("Mom - ...") is about that person.
"""
import re

DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
MONTHS = ("january february march april may june july august september october november "
          "december").split()
NOT_NAMES = {w for w in DAYS + MONTHS} | {
    "i", "i'm", "what", "when", "where", "which", "who", "whose", "why", "how", "do", "does",
    "did", "is", "are", "was", "were", "can", "should", "my", "the", "a", "an", "if", "in", "on"}
COMMON = set("""about according also and are based been before both but can context does document
documents each for from has have into its more need needs not note notes of only provided should
state stated states than that the their then there they this to was were which will with would
you your""".split())

# "Mom - blue scarf", "Hana: try the bakery", "Ines → knows a framer"
LINE_OWNER = re.compile(r"^[\s*\-•]*\**([A-Z][\w']+)\**\s*(?:-|–|:|→|->)\s")


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9][\w,.']*[\w]|[a-z0-9]", text.lower().replace("’", "'"))


def _clean(word: str) -> str:
    """Make different spellings match: 1,350 and 1350, Feb and February, Leo's and Leo."""
    word = re.sub(r"'s$", "", word).replace(",", "")
    word = re.sub(r"^(\d+)(st|nd|rd|th|kg|km|g)$", r"\1", word)
    for name in DAYS + MONTHS:
        if len(word) >= 3 and name.startswith(word):
            return name
    return word


def _set(text: str) -> set[str]:
    return {_clean(w) for w in _words(text)}


def _is_hard_fact(word: str) -> bool:
    return word.isdigit() or word in DAYS or word in MONTHS


def subjects(question: str) -> list[set[str]]:
    """Who or what the question is about. Each group needs one of its words in the source."""
    question = question.replace("’", "'")
    found = []
    for i, word in enumerate(re.findall(r"[\w']+", question)):
        if i and word[0].isupper() and _clean(word.lower()) not in NOT_NAMES:
            found.append({_clean(word.lower())})
    for match in re.finditer(r"\bmy ((?:[\w']+ ?){1,3})", question, re.IGNORECASE):
        group = {_clean(w) for w in match[1].lower().split()} - COMMON - NOT_NAMES
        if group:
            found.append(group)
    return found


def _mentions(words: set[str], group: set[str]) -> bool:
    # Compare word starts, so "speech" matches "speeches".
    return any(w == g or (len(g) >= 4 and len(w) >= 4 and (w.startswith(g) or g.startswith(w)))
               for g in group for w in words)


def problem(question: str, answer: str, passages: list[tuple[str, str, int]],
            worked_out: bool = False) -> str | None:
    """Say what is wrong with the answer, or return None if nothing was found.

    Set worked_out when the question needs math, because a total isn't written in the notes.
    """
    answer = re.sub(r"\[[^\]]*\]", " ", answer)
    answer = re.sub(r"(^|\s)\d{1,2}\. ", " ", answer)  # list numbers aren't facts
    new = _set(answer) - _set(question) - COMMON
    hard = {w for w in new if _is_hard_fact(w)}
    facts = hard or {w for w in new if len(w) >= 4}
    groups = subjects(question)

    sources = []
    for title, text, _ in passages:
        lines = text.split("\n")
        if lines and lines[0].startswith(title.strip()):
            lines = lines[1:]  # the label that the layout reader puts on top
        sources.append((_set(title) | _set(text), [(line, _set(line)) for line in lines]))

    for fact in sorted(hard):
        if not worked_out and not any(fact in words for _, lines in sources for _, words in lines):
            return f"'{fact}' isn't in the notes"

    if not facts or not groups:
        return None
    # The lines that hold the most of the answer's facts are where it came from.
    scored = [(len(facts & words), line, whole) for whole, lines in sources for line, words in lines]
    best = max((s for s, _, _ in scored), default=0)
    if best == 0:
        return None

    reason = None
    for score, line, whole in scored:
        if score < best:
            continue
        missing = [g for g in groups if not _mentions(whole, g)]
        if len(missing) == len(groups) or (len(groups) == 1 and missing):
            reason = f"the source doesn't mention {' or '.join(sorted(groups[0]))}"
            continue
        owner = LINE_OWNER.match(line)
        names = {w for g in groups for w in g}
        line_words = _set(line)
        if owner and _clean(owner[1].lower()) not in names and not any(
                _mentions(line_words, g) for g in groups):
            reason = f"that line is about {owner[1]}"
            continue
        return None  # at least one good source
    return reason
