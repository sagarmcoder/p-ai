"""Score P_AI on made-up notes and keep a history of every version.

Run from the backend folder:
  python evals/run.py "what changed in this version"
  python evals/run.py "what changed in this version" --locked

Each run prints the ground truth beside P_AI's answer, writes the same thing as a table in
results/latest-practice.md, and adds one line of scores to HISTORY.md. It uses its own database
(p_ai_eval), so your real notes are never touched.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import warnings
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
warnings.filterwarnings("ignore")

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.engine import make_url  # noqa: E402

from evals.questions import LOCKED, PRACTICE, SET_VERSION  # noqa: E402

EVAL_DB = "p_ai_eval"
HISTORY = HERE / "HISTORY.md"
RESULTS = HERE / "results"


# ---------- Setup ----------

def start_app():
    """Start P_AI on the test database, with the made-up notes loaded."""
    from app.config import settings

    url = make_url(settings.DB_URL)
    with create_engine(url, isolation_level="AUTOCOMMIT").connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": EVAL_DB}
        )
        if not exists:
            conn.execute(text(f"CREATE DATABASE {EVAL_DB}"))

    settings.DB_URL = url.set(database=EVAL_DB).render_as_string(hide_password=False)
    settings.NOTES_DIR = str(HERE / "notes")

    from fastapi.testclient import TestClient

    from app.db import engine
    from app.main import app

    if engine.url.database != EVAL_DB:
        raise SystemExit("Stopped: not connected to the test database.")
    with engine.begin() as conn:  # start clean, so deleted or renamed notes don't linger
        conn.execute(text("DELETE FROM documents"))

    client = TestClient(app, raise_server_exceptions=False)
    print("Loading the made-up notes...", flush=True)
    response = client.post("/notes/sync")
    if response.status_code != 200:
        raise SystemExit("Loading the notes failed. Are Ollama and the database running?")
    print(f"Loaded {response.json()['notes']} notes.\n", flush=True)
    return client


def time_answers() -> list[float]:
    """Record how long the model takes to write each answer, apart from the search."""
    from app.services import generator

    times, original = [], generator.generate_answer

    def timed(*args, **kwargs):
        start = time.perf_counter()
        try:
            return original(*args, **kwargs)
        finally:
            times.append(time.perf_counter() - start)

    generator.generate_answer = timed
    return times


def code_version() -> str:
    """The commit P_AI is on, marked when app/ has edits that aren't committed."""
    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=HERE.parent, capture_output=True, text=True
        ).stdout.strip()

    return (git("rev-parse", "--short", "HEAD") or "unknown") + (
        " + edits" if git("status", "--porcelain", "app") else ""
    )


# ---------- Grading ----------

def contains(answer: str, options: str) -> bool:
    """True if the answer has any of the options, for example "60|sixty", as whole words."""
    return any(
        re.search(rf"(?<!\w){re.escape(option)}(?!\w)", answer) for option in options.split("|")
    )


def grade(item: dict, answer: str, snippets: list[dict]) -> dict:
    """Judge the search, the answer and the source of one question."""
    notes, titles = item["notes"], [s["title"].strip() for s in snippets]
    # Drop source labels like [0], so they can't be mistaken for part of the answer.
    clean = re.sub(r"\[[\d,\s]+\]", "", answer).replace("’", "'").lower()
    refused = "i don't know" in clean

    if notes:
        correct = not refused and all(contains(clean, o) for o in item["must_include"])
    else:
        correct = refused
    outcome = "correct" if correct else "missed" if refused else "wrong"

    # A source is clear when every label in the answer points to one snippet, from a right note.
    cited = [int(n) for group in re.findall(r"\[([\d,\s]+)\]", answer)
             for n in re.findall(r"\d+", group)]
    matches = [[s["title"].strip() for s in snippets if s["seq"] == n] for n in cited]
    clear = bool(cited) and all(len(m) == 1 and m[0] in notes for m in matches)

    return {
        "outcome": outcome,
        "found": all(n in titles for n in notes) if notes else None,
        "first": titles[:1] != [] and titles[0] in notes if notes else None,
        "source": clear if notes else None,
    }


def totals(results: list[dict]) -> dict:
    count = lambda rows, key, value=True: sum(r[key] == value for r in rows)  # noqa: E731
    has = [r for r in results if r["notes"]]
    none = [r for r in results if not r["notes"]]
    right, wrong = count(results, "outcome", "correct"), count(results, "outcome", "wrong")
    return {
        "Accuracy": f"{right}/{len(results)} ({right / len(results):.0%})",
        "Points": f"{right - wrong}/{len(results)}",
        "Note found": f"{count(has, 'found')}/{len(has)}",
        "Ranked first": f"{count(has, 'first')}/{len(has)}",
        "Answered": f"{count(has, 'outcome', 'correct')}/{len(has)}",
        "Said don't know": f"{count(none, 'outcome', 'correct')}/{len(none)}",
        "Wrong answers": str(wrong),
        "Clear source": f"{count(has, 'source')}/{len(has)}",
        "Search": f"{sum(r['search_s'] for r in results) / len(results):.1f}s",
        "Writing": f"{sum(r['answer_s'] for r in results) / len(results):.1f}s",
    }


# ---------- Reports ----------

MARK = {"correct": "PASS", "missed": "MISS", "wrong": "WRONG", "error": "ERROR"}


def last_run(name: str) -> dict | None:
    """The newest saved run of the same questions, to compare with."""
    for path in sorted(RESULTS.glob(f"{name}-*.json"), reverse=True):
        run = json.loads(path.read_text(encoding="utf-8"))
        if run["set_version"] == SET_VERSION:
            return run
    return None


def changes(previous: dict | None, results: list[dict]) -> list[str]:
    if not previous:
        return []
    before = {r["id"]: r["outcome"] for r in previous["results"]}
    lines = [f"Question {r['id']}: {MARK[before[r['id']]]} to {MARK[r['outcome']]}"
             for r in results if before.get(r["id"], r["outcome"]) != r["outcome"]]
    return lines or ["No question changed."]


def proof(item: dict) -> str:
    """The line in the note that proves the ground truth, or what the notes say instead."""
    if not item["notes"]:
        return item["proof"]
    return "; ".join(f'{n}: "{" ".join(quote.split())}"'
                     for n, quote in zip(item["notes"], item["proof"]))


def cell(value: str) -> str:
    return " ".join(value.split()).replace("|", "\\|")


def write_report(path: Path, title: str, scores: dict, results: list[dict], diff: list[str]) -> None:
    yes = {True: "yes", False: "no", None: "-"}
    lines = [f"# {title}", "", "| Score | Result |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in scores.items()]
    if diff:
        lines += ["", "## Changed since the last run", ""] + [f"- {d}" for d in diff]
    lines += ["", "## Every question", "",
              "| # | Result | Question | Ground truth | P_AI's answer | Proof | Kind | Note found | Ranked first |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in results:
        lines.append(
            f"| {r['id']} | **{MARK[r['outcome']]}** | {cell(r['question'])} | {cell(r['truth'])} "
            f"| {cell(r['answer'])} | {cell(proof(r))} | {r['kind']} | {yes[r['found']]} | {yes[r['first']]} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def add_history(now: datetime, label: str, name: str, models: str, scores: dict) -> None:
    row = [f"{now:%Y-%m-%d %H:%M}", cell(label), code_version(), f"{name} v{SET_VERSION}",
           models, *scores.values()]
    with HISTORY.open("a", encoding="utf-8") as file:
        file.write("| " + " | ".join(row) + " |\n")


# ---------- Run ----------

def main() -> None:
    parser = argparse.ArgumentParser(description="Score P_AI on made-up notes.")
    parser.add_argument("label", help='what changed, for example "baseline"')
    parser.add_argument("--locked", action="store_true", help="run the locked questions instead")
    args = parser.parse_args()
    name, questions = ("locked", LOCKED) if args.locked else ("practice", PRACTICE)

    client = start_app()
    answer_times = time_answers()
    from app.config import settings

    results = []
    for item in questions:
        answer_times.clear()
        start = time.perf_counter()
        response = client.post("/query/query", json={"question": item["question"]})
        total = time.perf_counter() - start
        writing = sum(answer_times)
        if response.status_code == 200:
            body = response.json()
            answer, snippets = body["answer"], body["snippets"]
            graded = grade(item, answer, snippets)
        else:
            answer, snippets = f"ERROR {response.status_code}: {response.text}", []
            graded = {**grade(item, answer, snippets), "outcome": "error"}
        result = {**item, "answer": answer, **graded,
                  "titles": [s["title"] for s in snippets],
                  "search_s": round(total - writing, 2), "answer_s": round(writing, 2)}
        results.append(result)

        if args.locked:
            print(f"Question {item['id']} done", flush=True)
            continue
        where = {False: "  (search missed the note)"}.get(result["found"], "")
        print(f"{MARK[result['outcome']]:<5} {item['id']}. {item['question']}  "
              f"[search {result['search_s']:.1f}s, writing {result['answer_s']:.1f}s]{where}")
        print(f"      Truth: {item['truth']}")
        print(f"      Proof: {proof(item)}")
        print(f"      P_AI:  {' '.join(answer.split())}\n", flush=True)

    now = datetime.now()
    models = (f"{settings.LOCAL_EMBED_MODEL}, {settings.LOCAL_CHAT_MODEL}" if settings.USE_LOCAL
              else f"{settings.BEDROCK_EMBED_MODEL}, {settings.BEDROCK_CHAT_MODEL}")
    scores, diff = totals(results), changes(last_run(name), results)

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{name}-{now:%Y-%m-%d-%H%M%S}.json").write_text(
        json.dumps({"label": args.label, "set_version": SET_VERSION, "results": results},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    add_history(now, args.label, name, models, scores)

    print(f"\n{args.label} ({name} questions)")
    for key, value in scores.items():
        print(f"  {key:<16} {value}")
    if diff and not args.locked:
        print("\nChanged since the last run:")
        for line in diff:
            print(f"  {line}")
    if not args.locked:
        report = RESULTS / "latest-practice.md"
        write_report(report, f"{args.label}, {now:%Y-%m-%d %H:%M}", scores, results, diff)
        print(f"\nTable:   {report}")
    print(f"History: {HISTORY}")


if __name__ == "__main__":
    main()
