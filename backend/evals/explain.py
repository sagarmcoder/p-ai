"""Find out why P_AI gave an answer.

Run from the backend folder, when no other test is running (they share a database):
  python evals/explain.py 49 --version B

It shows what the model was given. Then it asks again with one piece removed each time. If the
answer changes, that piece mattered. This is called leave-one-out testing.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from evals.mixed import MIXED  # noqa: E402
from evals.questions import LOCKED, PRACTICE  # noqa: E402
from evals.run import HERE, MARK, SWITCHES_OFF, VERSIONS, judge, load_notes, start_app  # noqa: E402


def without_title(passage: tuple) -> tuple:
    """Hide the note's title, both as a label and where the legend adds it to the text."""
    title, text, seq = passage
    return "note", text.replace(title.strip(), "note"), seq


def main() -> None:
    parser = argparse.ArgumentParser(description="Show why P_AI gave an answer.")
    parser.add_argument("id", type=int, help="the question number")
    parser.add_argument("--version", choices=VERSIONS, default="B")
    args = parser.parse_args()
    item = next((i for i in PRACTICE + LOCKED + MIXED if i["id"] == args.id), None)
    if item is None:
        raise SystemExit(f"There is no question {args.id}.")

    client, engine = start_app()
    from app.config import settings
    from app.services import answering

    for key, value in {**SWITCHES_OFF, **VERSIONS[args.version]["settings"]}.items():
        setattr(settings, key, value)
    load_notes(client, engine, (HERE / "notes", HERE / "notes_mixed") if item in MIXED else (HERE / "notes",))

    found = client.post("/query/search", json={"query": item["question"]}).json()
    passages = [(s["title"], s["text"], s["seq"]) for s in found]

    def ask(what: str, given: list[tuple]) -> None:
        steps, answer = answering.answer(item["question"], given)
        print(f"{what}\n  {MARK[judge(item, answer)]}: {' '.join(answer.split())}", flush=True)
        if steps:
            print("    " + steps.replace("\n", "\n    "))
        print()

    print(f"Question {item['id']}: {item['question']}")
    print(f"Truth: {item['truth']}\n\nWhat the model was given (version {args.version}):")
    for number, (title, text, seq) in enumerate(passages, 1):
        print(f"\n  Piece {number}: {title}, label [{seq}]")
        print("    " + text.replace("\n", "\n    "))
    print("\nWhat it answers:\n")
    ask("With everything", passages)
    for number, (title, _, _) in enumerate(passages, 1):
        ask(f"Without piece {number} ({title})", passages[:number - 1] + passages[number:])
    ask("With the titles hidden", [without_title(p) for p in passages])


if __name__ == "__main__":
    main()
