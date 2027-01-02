"""Let code do the comparing and adding. The model only finds the numbers.

Small models read numbers well but work with them badly. So the model copies each amount out of
the notes, and this code checks the copy, does the math and writes the answer.
"""
import json
import re

from .fact_check import COMMON, MONTHS, NOT_NAMES, _clean, _mentions, _set

LOWEST = r"cheaper|cheapest|less|lower|lowest|smaller|smallest|shorter|shortest|sooner|soonest|earlier|earliest"
HIGHEST = (r"more expensive|costs? more|have more|higher|highest|bigger|biggest|larger|largest|greater|"
           r"longer|longest|later|latest|pricier|heavier")
TOTAL = r"in total|altogether|combined|add up|sum of|how much .*\btogether"
# A comparison needs two things: "which ...", "... or ..." or "... than ...".
TWO_THINGS = r"\bwhich\b|\bor\b|\bthan\b"

SCHEMA = {
    "type": "object",
    "properties": {"items": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "line": {"type": "string"},
            "value": {"type": "string"},
            "count": {"type": "integer"},
        },
        "required": ["name", "line", "value", "count"],
    }}},
    "required": ["items"],
}

PROMPT = """Find the amounts or dates needed to answer the question. Do not answer it and do not do any math.
Reply with JSON only: {{"items": [{{"name": "...", "line": "...", "value": "...", "count": 1}}]}}
Give one item for each thing the question is about.
name: a short name for the thing, in the words of the notes.
line: the line from the notes that has the amount or date, copied exactly.
value: the amount or date itself, copied exactly.
count: how many pieces that amount pays for, for example 12 for a box of 12. Otherwise 1.
Leave out a thing if the notes don't give its amount or date.

Question:
{question}

Notes:
{context}
"""


def operation(question: str) -> str | None:
    """Which math the question needs: "lowest", "highest", "total" or none."""
    q = question.lower()
    if re.search(rf"\b({TOTAL})\b", q):
        return "total"
    if re.search(TWO_THINGS, q):
        if re.search(rf"\b({LOWEST})\b", q):
            return "lowest"
        if re.search(rf"\b({HIGHEST})\b", q):
            return "highest"
    return None


def prompt(question: str, context: str) -> str:
    return PROMPT.format(question=question, context=context)


def _value(text: str) -> tuple[str, tuple] | None:
    """Read "Feb 12 to Feb 16" as a date (its first day) and "1,350" as a number."""
    date = re.search(r"\b([A-Za-z]{3,9})\.? (\d{1,2})\b", text)
    if date and _clean(date[1].lower()) in MONTHS:
        return "date", (MONTHS.index(_clean(date[1].lower())) + 1, int(date[2]))
    number = re.search(r"\d[\d,]*(?:\.\d+)?", text)
    return ("number", (float(number[0].replace(",", "")),)) if number else None


def _show(number: float) -> str:
    return f"{number:,.2f}".rstrip("0").rstrip(".")


def _source(item: dict, passages: list[tuple[str, str, int]]) -> tuple[str, int] | None:
    """Find the piece of the notes this amount came from, and check that it's about this thing."""
    wanted = _set(item["value"])
    name = _set(item["name"]) - COMMON - NOT_NAMES
    for title, text, seq in passages:
        for line in text.split("\n"):
            same_line = " ".join(item["line"].split()).lower() in " ".join(line.split()).lower()
            if same_line and wanted <= _set(line) and _mentions(_set(title) | _set(text), name):
                return title.strip(), seq
    return None


def solve(question: str, raw: str, passages: list[tuple[str, str, int]]) -> tuple[str | None, str]:
    """Return (answer, how it got there). The answer is None if the amounts can't be trusted."""
    kind = operation(question)
    try:
        items = json.loads(re.search(r"\{.*\}", raw, re.DOTALL)[0])["items"]
        items = [{**i, "count": int(i["count"])} for i in items if i["line"].strip() and i["name"].strip()]
    except (TypeError, ValueError, KeyError, AttributeError):
        return None, "Math: the model didn't return a usable list"

    rows, notes, seen = [], [], []
    per_piece = re.search(r"\b(per|each|apiece)\b", question.lower())
    for item in items:
        value, source = _value(item["value"]), _source(item, passages)
        if not value or not source:
            notes.append(f"Math: left out {item['name']} ({item['value']}), not found in the notes")
            continue
        type_, size = value
        # The same bill can be in two notes. Count it once.
        words = _set(item["name"]) - COMMON - NOT_NAMES
        if kind == "total" and any(size == s and words & w for s, w in seen):
            notes.append(f"Math: {item['name']} ({item['value']}) is already counted")
            continue
        seen.append((size, words))
        each = f"{item['name']}: {item['value']}"
        # Only divide by a count that the line really gives, such as the 3 in "3 pack 18".
        if per_piece and type_ == "number" and item["count"] > 1:
            if str(item["count"]) not in _set(item["line"]):
                notes.append(f"Math: {item['name']} has a count that isn't in its line")
                continue
            size = (size[0] / item["count"],)
            each += f", so {_show(size[0])} each"
        rows.append({"name": item["name"], "type": type_, "size": size, "each": each,
                     "label": f"{source[0]} [{source[1]}]"})
    skipped = sum(n.endswith("already counted") for n in notes)
    notes += [f"Math: {r['each']}, from {r['label']}" for r in rows]
    how = "\n".join(notes)
    if len(rows) < 2 or len(rows) + skipped < len(items) or len({r["type"] for r in rows}) > 1:
        return None, how + "\nMath: not enough to work with"

    facts = "; ".join(f"{r['each']} ({r['label']})" for r in rows)
    if kind == "total":
        if rows[0]["type"] == "date":
            return None, how + "\nMath: dates can't be added"
        return f"The total is {_show(sum(r['size'][0] for r in rows))}. {facts}.", how

    rows.sort(key=lambda r: r["size"], reverse=kind == "highest")
    word = re.search(rf"\b({LOWEST if kind == 'lowest' else HIGHEST})\b", question.lower())[1]
    word = {"have more": "more", "cost more": "more expensive", "costs more": "more expensive"}.get(word, word)
    if rows[0]["size"] == rows[1]["size"]:
        return f"They are the same. {facts}.", how
    return f"{rows[0]['name']} is {word}. {facts}.", how
