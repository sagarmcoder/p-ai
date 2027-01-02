"""Test P_AI on your own notes. Everything stays on this computer, outside the repository.

  python evals/mine.py                         draft questions from your notes
  python evals/run.py --mine --versions B MC   test on them
  python evals/run.py --mine --seed 7 --versions MC   the same test, with your notes rearranged

Your notes are only read, never changed. Questions, results and rearranged copies go to
~/Documents/P_AI-test (set P_AI_TEST_DIR to change it). Don't put that folder in a public repo.
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

HOME = Path(os.getenv("P_AI_TEST_DIR", "~/Documents/P_AI-test")).expanduser()
QUESTIONS = HOME / "questions.md"
SECRET = re.compile(r"passw|secret|token|api.?key|credential|://\S+:\S+@", re.IGNORECASE)

INTRO = """# My test questions

The model drafted these from your notes. It makes mistakes, so check every one:

- Delete a question, heading included, if it's wrong, silly or too private.
- Reword the rest the way you would really ask. Drafts copy the note's words, which is too easy.
- **Must have** is what a right answer has to contain. Use | between spellings, such as 60 | sixty,
  and ; between things that must all be there.
- Optional: **Must not have** lists words that make an answer wrong, with | between them.
- If the answer needs two notes, write both with " + " between them, and do the same for Proof.
- Add your own, above all ones your notes can't answer. For those, write "Note: none".
"""
PROMPT = """Here is a piece of someone's personal notes. Write {count} short questions they might ask later.
Each answer must be a fact stated in this text. Name the person or thing, so the question makes sense alone.
Reply with JSON only. For each item:
question: the question, in everyday words.
answer: the answer, as short as possible.
quote: the one line from the text that proves it, copied exactly.

Note: {title}
{text}
"""
SCHEMA = {
    "type": "object",
    "properties": {"items": {"type": "array", "items": {
        "type": "object",
        "properties": {k: {"type": "string"} for k in ("question", "answer", "quote")},
        "required": ["question", "answer", "quote"],
    }}},
    "required": ["items"],
}


def squash(text: str) -> str:
    return " ".join(text.split())


def options(text: str) -> list[str]:
    """Turn "60 | sixty ; days" into ["60|sixty", "days"]."""
    parts = ["|".join(o for o in (squash(o.lower()) for o in part.split("|")) if o)
             for part in text.split(";")]
    return [p for p in parts if p]


def parse(text: str) -> list[dict]:
    """Read questions.md into the same shape as the made-up questions."""
    items = []
    for block in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        heading, _, body = block.partition("\n")
        fields = {k.strip().lower(): v.strip() for k, v in
                  re.findall(r"^([A-Za-z ]+):[ \t]*(.*)$", body, flags=re.MULTILINE)}
        question, note = fields.get("question", ""), fields.get("note", "")
        where = f"Question {heading.strip()}"
        if not question or not note:
            raise SystemExit(f"{where} needs a Question and a Note.")
        none = note.lower() == "none"
        must = options(fields.get("must have", ""))
        if not none and not must:
            raise SystemExit(f"{where} needs something after Must have.")
        items.append({
            "id": int(re.match(r"\d+", heading)[0]) if re.match(r"\d+", heading) else len(items) + 1,
            "kind": "not in notes" if none else "mine", "question": question,
            "notes": [] if none else [n.strip() for n in note.split(" + ")],
            "truth": fields.get("answer", "") or "Not in the notes. It should say: I don't know",
            "must_include": [] if none else must,
            "must_exclude": options(fields.get("must not have", "")),
            "proof": fields.get("proof", "") if none else (
                fields.get("proof", "").split(" + ") if " + " in note else [fields.get("proof", "")]),
        })
    if len({i["id"] for i in items}) != len(items):
        raise SystemExit("Two questions have the same number.")
    return items


def questions(name: str = QUESTIONS.name) -> tuple[list[dict], str]:
    """Return the questions and a short code that changes whenever they do."""
    path = HOME / name
    if not path.exists():
        raise SystemExit(f"{path} doesn't exist. To draft questions, run: python evals/mine.py")
    items = parse(path.read_text(encoding="utf-8"))
    if not items:
        raise SystemExit(f"{path} has no questions.")
    return items, hashlib.sha256(json.dumps(items).encode()).hexdigest()[:8]


def shuffled(text: str, rng: random.Random) -> str:
    """Put a note's thoughts in a different order. Nothing is added, lost or cut in half."""
    text = "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip()
    thoughts = re.split(r"\n{3,}", text)
    gap = "\n\n\n"
    if len(thoughts) < 2:
        thoughts, gap = re.split(r"\n\n", text), "\n\n"
    groups: list[str] = []
    title_only = False
    for thought in thoughts:  # a title stays with what is under it
        groups = groups[:-1] + [groups[-1] + gap + thought] if title_only else groups + [thought]
        last = thought.strip().split("\n")[-1]
        title_only = bool(re.fullmatch(r"#{1,6}\s.+|\*\*[^*]+\*\*:?|[^.!?]{1,60}:", last))
    rng.shuffle(groups)
    return gap.join(groups) + "\n"


def rearranged(notes: Path, seed: int) -> Path:
    """Copy the notes with their thoughts reordered. The same seed always gives the same order."""
    target = HOME / "rearranged" / f"seed-{seed}"
    if target.exists():
        shutil.rmtree(target)  # only ever a copy made by this function
    for path in sorted(notes.rglob("*.md")):
        copy = target / path.relative_to(notes)
        copy.parent.mkdir(parents=True, exist_ok=True)
        rng = random.Random(f"{seed}-{path.relative_to(notes)}")
        copy.write_text(shuffled(path.read_text(encoding="utf-8"), rng), encoding="utf-8")
    return target


def draft(notes: Path, per_piece: int, pieces: int) -> str:
    """Ask the local model for questions, and keep those whose quote is really in the note."""
    from app.services import local_models, note_layout

    out, number, dropped = [INTRO], 0, 0
    for path in sorted(notes.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        # Lines that may hold a password never reach the model or the questions.
        text = "\n".join(line for line in text.split("\n") if not SECRET.search(line))
        found = note_layout.chunks(path.stem, text)
        random.Random(0).shuffle(found)
        kept = 0
        for piece in found[:pieces]:
            raw = local_models.chat(
                PROMPT.format(count=per_piece, title=path.stem, text=piece), SCHEMA)
            try:
                items = json.loads(raw)["items"][:per_piece]
            except (ValueError, KeyError, TypeError):
                continue
            for item in items:
                question, answer, quote = (squash(str(item.get(k, ""))) for k in ("question", "answer", "quote"))
                if not (question and answer and quote) or quote not in squash(text):
                    dropped += 1
                    continue
                number, kept = number + 1, kept + 1
                out.append(f"## {number}\nQuestion: {question}\nAnswer: {answer}\n"
                           f"Must have: {answer.rstrip('.').replace(';', ',')}\nNote: {path.stem.strip()}\nProof: {quote}\n")
        print(f"{path.stem.strip()}: {kept} questions", flush=True)
    print(f"Dropped {dropped} because the proof wasn't in the note.")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Draft test questions from your own notes.")
    parser.add_argument("--per-piece", type=int, default=2, help="questions for each piece of a note")
    parser.add_argument("--pieces", type=int, default=3, help="most pieces to use from one note")
    args = parser.parse_args()
    from app.config import settings

    if not settings.USE_LOCAL:
        raise SystemExit("Set USE_LOCAL=true first, so your notes stay on this computer.")
    if QUESTIONS.exists():
        raise SystemExit(f"{QUESTIONS} already exists, and it may have your edits. Rename it to start over.")
    notes = Path(settings.NOTES_DIR).expanduser()
    if not notes.is_dir():
        raise SystemExit(f"Notes folder not found: {notes}")
    text = draft(notes, args.per_piece, args.pieces)
    HOME.mkdir(parents=True, exist_ok=True)
    QUESTIONS.write_text(text, encoding="utf-8")
    print(f"\nNow check them: {QUESTIONS}")


if __name__ == "__main__":
    main()
