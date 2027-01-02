"""Score P_AI on 20 questions over made-up notes.

Run from the backend folder:  python -m evals.run
It uses its own database (p_ai_eval), so your real notes are never touched.
"""
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

HERE = Path(__file__).parent
EVAL_DB = "p_ai_eval"


def use_eval_database() -> None:
    """Point the app at the test database and the made-up notes before it starts."""
    from app.config import Settings

    url = make_url(Settings().DB_URL)
    with create_engine(url, isolation_level="AUTOCOMMIT").connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": EVAL_DB}
        )
        if not exists:
            conn.execute(text(f"CREATE DATABASE {EVAL_DB}"))

    from app.config import settings

    settings.DB_URL = url.set(database=EVAL_DB).render_as_string(hide_password=False)
    settings.NOTES_DIR = str(HERE / "notes")


def contains(answer: str, options: str) -> bool:
    """True if the answer has any of the options, for example "60|sixty", as whole words."""
    return any(
        re.search(rf"(?<!\w){re.escape(option)}(?!\w)", answer) for option in options.split("|")
    )


def grade(item: dict, answer: str, titles: list[str]) -> dict:
    """Return what was right. Search is only scored when a note holds the answer."""
    # Drop source labels like [0], so they can't be mistaken for part of the answer.
    clean = re.sub(r"\[\d+\]", "", answer).replace("’", "'").lower()
    refused = "i don't know" in clean
    if item["note"] is None:
        return {"found": None, "correct": refused}
    has_facts = all(contains(clean, options) for options in item["must_include"])
    return {"found": item["note"] in titles, "correct": has_facts and not refused}


def main() -> None:
    use_eval_database()
    from fastapi.testclient import TestClient

    from app.config import settings
    from app.main import app

    client = TestClient(app, raise_server_exceptions=False)
    print("Loading the made-up notes...", flush=True)
    sync = client.post("/notes/sync")
    if sync.status_code != 200:
        raise SystemExit("Loading the notes failed. Are Ollama and the database running?")

    results = []
    for item in json.loads((HERE / "questions.json").read_text(encoding="utf-8")):
        start = time.perf_counter()
        response = client.post("/query/query", json={"question": item["question"]})
        seconds = round(time.perf_counter() - start, 1)
        if response.status_code == 200:
            body = response.json()
            answer, titles = body["answer"], [s["title"].strip() for s in body["snippets"]]
        else:
            answer, titles = f"ERROR {response.status_code}: {response.text}", []

        result = {**item, "answer": answer, "titles": titles, "seconds": seconds}
        result |= grade(item, answer, titles)
        results.append(result)

        mark = "PASS" if result["correct"] else "FAIL"
        missed = "  (search missed the note)" if result["found"] is False else ""
        print(f"\n{mark} {item['id']:>2}. {item['question']}  [{seconds}s]{missed}")
        print(f"        {' '.join(answer.split())}", flush=True)

    answerable = [r for r in results if r["note"] is not None]
    unanswerable = [r for r in results if r["note"] is None]
    print(f"\nModels: {settings.LOCAL_EMBED_MODEL} + {settings.LOCAL_CHAT_MODEL}"
          if settings.USE_LOCAL else
          f"\nModels: {settings.BEDROCK_EMBED_MODEL} + {settings.BEDROCK_CHAT_MODEL}")
    print(f"Search found the right note:  {sum(r['found'] for r in answerable)}/{len(answerable)}")
    print(f"Answered correctly:           {sum(r['correct'] for r in answerable)}/{len(answerable)}")
    print(f"Said \"I don't know\" correctly: {sum(r['correct'] for r in unanswerable)}/{len(unanswerable)}")
    print(f"TOTAL:                        {sum(r['correct'] for r in results)}/{len(results)}")

    folder = HERE / "results"
    folder.mkdir(exist_ok=True)
    path = folder / f"{datetime.now():%Y-%m-%d-%H%M%S}.json"
    path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved to {path}")


if __name__ == "__main__":
    main()
