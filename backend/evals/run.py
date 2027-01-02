"""Score different versions of P_AI on made-up notes, and keep a history.

Run from the backend folder:
  python evals/run.py                      every version, on the practice questions
  python evals/run.py --versions C         only version C, compared with your saved runs
  python evals/run.py --hard --versions DE  a quick look at the questions that went wrong before
  python evals/run.py --mixed --versions MC  30 questions on very different kinds of notes
  python evals/run.py --mine --versions MC  your own notes and questions, see evals/mine.py
  python evals/run.py --locked             the locked questions, totals only

Each version is a set of switches in VERSIONS below. Changing one thing at a time and measuring
it is called an ablation study. To try a new idea, add a version; keep the old ones.

It writes results/latest-compare.md (every version side by side with the ground truth),
results/latest-<version>.md (one version in detail), and one line per version in HISTORY.md.
It uses its own database (p_ai_eval), so the one you use every day is never touched. With --mine,
everything is written outside the repository, and only question numbers are printed.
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

from evals import mine  # noqa: E402
from evals.mixed import MIXED  # noqa: E402
from evals.questions import HARD, LOCKED, PRACTICE, SET_VERSION  # noqa: E402

EVAL_DB = "p_ai_eval"
HISTORY = HERE / "HISTORY.md"
RESULTS = HERE / "results"

# What each version of P_AI changes. Settings are defined in app/config.py.
VERSIONS = {
    "baseline": {
        "about": "P_AI as it was: chunks cut at 700 characters, no legend",
        "settings": {"SNIPPET_MAX_CHARS": 700, "NOTES_LEGEND": False},
    },
    "A": {
        "about": "Whole chunks: nothing is cut before the model reads it",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": False},
    },
    "B": {
        "about": "A plus the legend: notes split at breaks, titles kept, reading rules in the prompt",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True},
    },
    "C": {
        "about": "B plus five steps: who, lines, enough, work it out, answer",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "ANSWER_STEPS": True},
    },
    "DE": {
        "about": "B plus code: it checks whose fact it is, and does the comparing and adding",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "FACT_CHECK": True, "CODE_MATH": True},
    },
    "EX": {
        "about": "B plus four solved examples in the prompt, and no checks by code",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "ANSWER_EXAMPLES": True},
    },
    "M": {
        "about": "Like B, but with three loose rules instead of the full legend",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "SHORT_LEGEND": True},
    },
    "MC": {
        "about": "M plus the code from DE: it checks whose fact it is, and does the math",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "SHORT_LEGEND": True,
                     "FACT_CHECK": True, "CODE_MATH": True},
    },
    "DE2": {
        "about": "DE with 10 pieces of notes instead of 4, and the model decides when a check complains",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "CODE_MATH": True,
                     "SECOND_LOOK": True, "TOP_K": 10},
    },
    "MC2": {
        "about": "MC with 10 pieces of notes instead of 4, and the model decides when a check complains",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "SHORT_LEGEND": True,
                     "CODE_MATH": True, "SECOND_LOOK": True, "TOP_K": 10},
    },
    "M2": {
        "about": "M with 10 pieces of notes instead of 4, and no checks or math by code",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True, "SHORT_LEGEND": True, "TOP_K": 10},
    },
    "Q": {
        "about": "B with a newer model, qwen3.5:4b, and no checks by code",
        "settings": {"SNIPPET_MAX_CHARS": 0, "NOTES_LEGEND": True,
                     "LOCAL_CHAT_MODEL": "qwen3.5:4b", "LOCAL_THINK": False},
    },
}
# The steps of the chunking test. Each adds one thing to the step before.
CHUNKING_STEPS = {
    "basic": ("basic Layout: also cut at divider lines", {"CHUNKING": "basic"}),
    "line": ("basic Layout and Line search", {"CHUNKING": "basic", "LINE_SEARCH": True}),
    "full": ("full Layout and Line search", {"CHUNKING": "full", "LINE_SEARCH": True}),
    "closest": ("full Layout, Line search and the 3 closest lines above and below each piece",
                {"CHUNKING": "full", "LINE_SEARCH": True, "LINKED_PIECES": "closest"}),
    "fading": ("the same, plus 1 line from two pieces away",
               {"CHUNKING": "full", "LINE_SEARCH": True, "LINKED_PIECES": "fading"}),
}
for _name in ("M", "M2"):
    for _step, (_about, _settings) in CHUNKING_STEPS.items():
        VERSIONS[f"{_name}.{_step}"] = {
            "about": f"{_name} with {_about}",
            "settings": {**VERSIONS[_name]["settings"], **_settings}}

# Switched off unless a version turns them on.
SWITCHES_OFF = {"ANSWER_STEPS": False, "FACT_CHECK": False, "CODE_MATH": False,
                "ANSWER_EXAMPLES": False, "SECOND_LOOK": False, "TOP_K": 4,
                "CHUNKING": "today", "LINE_SEARCH": False, "LINKED_PIECES": "none",
                "SHORT_LEGEND": False}


# ---------- Setup ----------

def start_app():
    """Start P_AI on the test database."""
    from app.config import settings

    url = make_url(settings.DB_URL)
    with create_engine(url, isolation_level="AUTOCOMMIT").connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": EVAL_DB}
        )
        if not exists:
            conn.execute(text(f"CREATE DATABASE {EVAL_DB}"))

    settings.DB_URL = url.set(database=EVAL_DB).render_as_string(hide_password=False)
    settings.LOCAL_TEMPERATURE = 0  # same question, same answer, so versions compare fairly

    from fastapi.testclient import TestClient

    from app.db import engine
    from app.main import app

    if engine.url.database != EVAL_DB:
        raise SystemExit("Stopped: not connected to the test database.")
    return TestClient(app, raise_server_exceptions=False), engine


def load_notes(client, engine, folders: tuple = (HERE / "notes",)) -> None:
    """Start from empty and load these notes the way the current version reads them."""
    from app.config import settings

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM documents"))
    for folder in folders:
        settings.NOTES_DIR = str(folder)
        if client.post("/notes/sync").status_code != 200:
            raise SystemExit("Loading the notes failed. Are Ollama and the database running?")


def time_answers() -> list[float]:
    """Record how long the model takes to write each answer, apart from the search."""
    from app.services import generator

    times, original = [], generator.complete

    def timed(*args, **kwargs):
        start = time.perf_counter()
        try:
            return original(*args, **kwargs)
        finally:
            times.append(time.perf_counter() - start)

    generator.complete = timed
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


NOT_GIVEN = re.compile(
    r"(not|n't) (\w+ )?(provided|mentioned|mention|stated|state|specified|specify|given|give|listed|list|"
    r"included|include|say|explain|explained)\b|not in (the|your|any) |no (information|mention)"
)


def judge(item: dict, answer: str) -> str:
    """Is the answer correct, missed (a wrong "I don't know") or wrong?"""
    # Drop source labels like [0], so they can't be mistaken for part of the answer.
    clean = re.sub(r"\[[\d,\s]+\]", "", answer).replace("’", "'").lower()
    refused = "i don't know" in clean
    backwards = any(contains(clean, o) for o in item["must_exclude"])
    if not item["notes"]:
        # Saying it in other words counts too, unless it also hands over someone else's fact.
        declined = refused or (NOT_GIVEN.search(clean) and not backwards)
        return "correct" if declined else "wrong"
    if refused:
        return "missed"
    has_facts = all(contains(clean, o) for o in item["must_include"])
    return "correct" if has_facts and not backwards else "wrong"


def plain(text: str) -> str:
    """Only the letters and numbers, without links, so a quote matches whatever its formatting."""
    text = re.sub(r"\]\([^)]*\)|https?://\S+", " ", text.lower())
    return " ".join(re.findall(r"[^\W_]+", text))


def line_found(item: dict, snippets: list[dict]) -> bool:
    """Did the model get the lines that prove the answer, not just the right note?"""
    texts = [f" {plain(s['text'])} " for s in snippets]
    return all(any(f" {plain(part)} " in t for t in texts)
               for quote in item["proof"] for part in quote.split(" / ") if plain(part))


def grade(item: dict, answer: str, snippets: list[dict]) -> dict:
    """Judge the search, the answer and the source of one question."""
    notes, titles = item["notes"], [s["title"].strip() for s in snippets]

    # A source is clear when every label in the answer points to one snippet, from a right note.
    cited = [int(n) for group in re.findall(r"\[([\d,\s]+)\]", answer)
             for n in re.findall(r"\d+", group)]
    matches = [[s["title"].strip() for s in snippets if s["seq"] == n] for n in cited]
    clear = bool(cited) and all(len(m) == 1 and m[0] in notes for m in matches)

    return {
        "outcome": judge(item, answer),
        "found": all(n in titles for n in notes) if notes else None,
        "line": line_found(item, snippets) if notes else None,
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
        # Runs saved before this was measured show a dash.
        "Line found": f"{sum(bool(r['line']) for r in has)}/{len(has)}"
                      if all(r.get("line") is not None for r in has) else "-",
        "Ranked first": f"{count(has, 'first')}/{len(has)}",
        "Answered": f"{count(has, 'outcome', 'correct')}/{len(has)}",
        "Said don't know": f"{count(none, 'outcome', 'correct')}/{len(none)}",
        "Wrong answers": str(wrong),
        "Clear source": f"{count(has, 'source')}/{len(has)}",
        "Search": f"{sum(r['search_s'] for r in results) / len(results):.1f}s",
        "Writing": f"{sum(r['answer_s'] for r in results) / len(results):.1f}s",
    }


# ---------- Reports ----------

def write_live(path: Path, place: str, result: dict) -> None:
    """Add one answer to a file that can be followed while the test runs."""
    with path.expanduser().open("a", encoding="utf-8") as file:
        file.write(f"\n[{place}]  {MARK[result['outcome']]}  {result['answer_s']:.1f}s\n"
                   f"Question: {result['question']}\nRight:    {result['truth']}\n"
                   f"P_AI:     {' '.join(result['answer'].split())}\n")


MARK = {"correct": "PASS", "missed": "MISS", "wrong": "WRONG", "error": "ERROR"}


def saved_run(name: str, version: str, questions: list[dict],
              set_version=SET_VERSION) -> dict | None:
    """The newest saved run of a version, graded again with today's rules."""
    for path in sorted(RESULTS.glob(f"{name}-{version}-*.json"), reverse=True):
        run = json.loads(path.read_text(encoding="utf-8"))
        answers = {r["id"]: r for r in run["results"]}
        if run["set_version"] != set_version or not all(q["id"] in answers for q in questions):
            continue
        results = []
        for item in questions:
            old = answers[item["id"]]
            outcome = "error" if old["outcome"] == "error" else judge(item, old["answer"])
            results.append({**old, **item, "outcome": outcome})
        return {"scores": totals(results), "results": results}
    return None


def changes(before: list[dict], after: list[dict]) -> list[str]:
    old = {r["id"]: r["outcome"] for r in before}
    return [f"Question {r['id']}: {MARK[old[r['id']]]} to {MARK[r['outcome']]}"
            for r in after if old[r["id"]] != r["outcome"]] or ["No question changed."]


def proof(item: dict) -> str:
    """The line in the note that proves the ground truth, or what the notes say instead."""
    if not item["notes"]:
        return item["proof"]
    return "; ".join(f'{n}: "{" ".join(quote.split())}"'
                     for n, quote in zip(item["notes"], item["proof"]))


def cell(value: str) -> str:
    return " ".join(value.split()).replace("|", "\\|")


def write_comparison(path: Path, runs: dict) -> None:
    """One table with every version side by side."""
    names = list(runs)
    first = runs[names[0]]
    lines = ["# Versions side by side", ""]
    lines += [f"- **{n}:** {VERSIONS[n]['about']}" for n in names]
    lines += ["", "| Score | " + " | ".join(names) + " |", "| --- |" + " --- |" * len(names)]
    lines += [f"| {key} | " + " | ".join(runs[n]["scores"][key] for n in names) + " |"
              for key in first["scores"]]

    kinds = list(dict.fromkeys(r["kind"] for r in first["results"]))
    lines += ["", "## Correct by kind of question", "",
              "| Kind | " + " | ".join(names) + " |", "| --- |" + " --- |" * len(names)]
    for kind in kinds:
        row = []
        for n in names:
            rows = [r for r in runs[n]["results"] if r["kind"] == kind]
            row.append(f"{sum(r['outcome'] == 'correct' for r in rows)}/{len(rows)}")
        lines.append(f"| {kind} | " + " | ".join(row) + " |")

    lines += ["", "## Every question", "",
              "| # | Question | Ground truth | " + " | ".join(names) + " |",
              "| --- | --- | --- |" + " --- |" * len(names)]
    for i, r in enumerate(first["results"]):
        answers = [runs[n]["results"][i] for n in names]
        lines.append(f"| {r['id']} | {cell(r['question'])} | {cell(r['truth'])} | " + " | ".join(
            f"**{MARK[a['outcome']]}** {cell(a['answer'])}" for a in answers) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_report(path: Path, title: str, scores: dict, results: list[dict], diff: list[str]) -> None:
    yes = {True: "yes", False: "no", None: "-"}
    lines = [f"# {title}", "", "| Score | Result |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in scores.items()]
    if diff:
        lines += ["", "## Changed from the version before", ""] + [f"- {d}" for d in diff]
    lines += ["", "## Every question", "",
              "| # | Result | Question | Ground truth | P_AI's answer | Proof | Kind | Note found | Line found | Ranked first |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in results:
        lines.append(
            f"| {r['id']} | **{MARK[r['outcome']]}** | {cell(r['question'])} | {cell(r['truth'])} "
            f"| {cell(r['answer'])} | {cell(proof(r))} | {r['kind']} | {yes[r['found']]} | {yes[r.get('line')]} | {yes[r['first']]} |"
        )
    worked = [r for r in results if r.get("steps")]
    if worked:
        lines += ["", "## Steps behind each answer"]
        for r in worked:
            lines += ["", f"**{r['id']}. {r['question']}** {MARK[r['outcome']]}", ""]
            lines += [f"> {line}  " for line in r["steps"].split("\n") if line.strip()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def add_history(now: datetime, label: str, name: str, models: str, scores: dict,
                set_version=SET_VERSION) -> None:
    scores = {k: v for k, v in scores.items() if k != "Line found"}  # older rows don't have it
    row = [f"{now:%Y-%m-%d %H:%M}", cell(label), code_version(), f"{name} v{set_version}",
           models, *scores.values()]
    new = not HISTORY.exists()
    with HISTORY.open("a", encoding="utf-8") as file:
        if new:
            file.write("| When | Version | Commit | Questions | Models | " + " | ".join(scores) + " |\n")
            file.write("|" + " --- |" * len(row) + "\n")
        file.write("| " + " | ".join(row) + " |\n")


# ---------- Run ----------

def ask(client, answer_times: list[float], item: dict) -> dict:
    answer_times.clear()
    start = time.perf_counter()
    response = client.post("/query/query", json={"question": item["question"]})
    total, writing = time.perf_counter() - start, sum(answer_times)
    if response.status_code == 200:
        body = response.json()
        answer, snippets, steps = body["answer"], body["snippets"], body.get("steps")
        graded = grade(item, answer, snippets)
    else:
        answer, snippets, steps = f"ERROR {response.status_code}: {response.text}", [], None
        graded = {**grade(item, answer, snippets), "outcome": "error"}
    return {**item, "answer": answer, "steps": steps, **graded, "titles": [s["title"] for s in snippets],
            "search_s": round(total - writing, 2), "answer_s": round(writing, 2)}


def main() -> None:
    global RESULTS, HISTORY
    parser = argparse.ArgumentParser(description="Score versions of P_AI on made-up notes.")
    parser.add_argument("--versions", nargs="+", choices=VERSIONS, default=list(VERSIONS))
    parser.add_argument("--locked", action="store_true", help="run the locked questions instead")
    parser.add_argument("--hard", action="store_true", help="only the questions that went wrong before")
    parser.add_argument("--mixed", action="store_true", help="questions on different kinds of notes")
    parser.add_argument("--mine", action="store_true", help="your own notes and questions")
    parser.add_argument("--questions", default=mine.QUESTIONS.name,
                        help="with --mine, which file in P_AI-test to use")
    parser.add_argument("--seed", type=int, help="with --mine, rearrange copies of your notes")
    parser.add_argument("--live", type=Path, help="also write each answer to this file as it comes")
    args = parser.parse_args()
    if args.hard + args.locked + args.mixed + args.mine > 1:
        parser.error("choose only one of --hard, --mixed, --mine and --locked")
    if args.seed is not None and not args.mine:
        parser.error("--seed only works with --mine")
    name, questions = ("locked", LOCKED) if args.locked else ("practice", PRACTICE)
    saved_name = name  # full practice runs hold the hard questions too
    if args.hard:
        name, questions = "hard", [i for i in PRACTICE if i["id"] in HARD]
    if args.mixed:
        name = saved_name = "mixed"
        questions = MIXED
    folders, set_version = (HERE / "notes",), SET_VERSION
    if args.mixed:
        folders += (HERE / "notes_mixed",)
    if args.mine:
        from app.config import settings

        if not settings.USE_LOCAL:
            raise SystemExit("Set USE_LOCAL=true first, so your notes stay on this computer.")
        questions, set_version = mine.questions(args.questions)
        name = saved_name = "mine" if args.seed is None else f"mine-seed{args.seed}"
        own_notes = Path(settings.NOTES_DIR).expanduser()
        folders = (own_notes if args.seed is None else mine.rearranged(own_notes, args.seed),)
        RESULTS, HISTORY = mine.HOME / "results", mine.HOME / "HISTORY.md"

    saved = {v: saved_run(saved_name, v, questions, set_version) or saved_run(name, v, questions, set_version)
             for v in VERSIONS if v not in args.versions}
    client, engine = start_app()
    answer_times = time_answers()
    from app.config import settings

    own_model = {"LOCAL_CHAT_MODEL": settings.LOCAL_CHAT_MODEL, "LOCAL_THINK": settings.LOCAL_THINK}
    RESULTS.mkdir(parents=True, exist_ok=True)
    runs, previous = {}, None
    prefix = f"{name}-" if args.hard or args.mixed or args.mine else ""  # so the full reports aren't overwritten

    for version in args.versions:
        print(f"\n===== {version}: {VERSIONS[version]['about']} =====", flush=True)
        for key, value in {**SWITCHES_OFF, **own_model, **VERSIONS[version]["settings"]}.items():
            setattr(settings, key, value)
        models = (f"{settings.LOCAL_EMBED_MODEL}, {settings.LOCAL_CHAT_MODEL}" if settings.USE_LOCAL
                  else f"{settings.BEDROCK_EMBED_MODEL}, {settings.BEDROCK_CHAT_MODEL}")
        load_notes(client, engine, folders)

        results = []
        for number, item in enumerate(questions, 1):
            result = ask(client, answer_times, item)
            results.append(result)
            if args.live and not args.locked:
                write_live(args.live, f"{version} on {name}, {number} of {len(questions)}", result)
            if args.locked:
                print(f"{number}/{len(questions)} done", flush=True)
                continue
            if args.mine:  # private, so the words are only in the report
                print(f"{MARK[result['outcome']]:<5} {item['id']}", flush=True)
                continue
            print(f"{MARK[result['outcome']]:<5} {item['id']}. {item['question']}", flush=True)
            if result["outcome"] != "correct":
                print(f"      Truth: {item['truth']}")
                print(f"      P_AI:  {' '.join(result['answer'].split())}", flush=True)
                if result["steps"]:
                    print(f"      Steps: {' | '.join(result['steps'].split(chr(10)))}", flush=True)

        now, scores = datetime.now(), totals(results)
        before = list(VERSIONS)[:list(VERSIONS).index(version)]
        previous = previous or (saved.get(before[-1]) if before else None)
        diff = changes(previous["results"], results) if previous else []
        previous = runs[version] = {"scores": scores, "results": results}
        (RESULTS / f"{name}-{version}-{now:%Y-%m-%d-%H%M%S}.json").write_text(
            json.dumps({"version": version, "set_version": set_version, "models": models,
                        **VERSIONS[version], "results": results}, indent=2, ensure_ascii=False),
            encoding="utf-8")
        add_history(now, version, name, models, scores, set_version)
        if not args.locked:
            write_report(RESULTS / f"latest-{prefix}{version}.md",
                         f"Version {version}, {now:%Y-%m-%d %H:%M}", scores, results, diff)

    # Put saved runs of the other versions beside the new ones.
    runs = {v: runs.get(v) or saved.get(v) for v in VERSIONS if runs.get(v) or saved.get(v)}
    print(f"\n{'Score':<18}" + "".join(f"{v:<14}" for v in runs))
    for key in next(iter(runs.values()))["scores"]:
        print(f"{key:<18}" + "".join(f"{run['scores'][key]:<14}" for run in runs.values()))
    if not args.locked:
        compare = RESULTS / f"latest-{prefix}compare.md"
        write_comparison(compare, runs)
        print(f"\nSide by side: {compare}")
    print(f"History: {HISTORY}")


if __name__ == "__main__":
    main()
