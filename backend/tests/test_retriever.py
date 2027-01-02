"""Retrieval tests against a real pgvector database (set TEST_DB_URL to run them)."""
import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

TEST_DB_URL = os.getenv("TEST_DB_URL")

# app.config needs these at import time; nothing here calls AWS or uses DB_URL.
os.environ.setdefault("DB_URL", TEST_DB_URL or "postgresql+psycopg2://unused/unused")
os.environ.setdefault("S3_BUCKET", "unused")

from app.db import Base  # noqa: E402
from app.models import Chunk, Document, Embedding, LineEmbedding  # noqa: E402
from app.services.links import with_neighbours  # noqa: E402
from app.services.retriever import top_k_by_vector  # noqa: E402

pytestmark = pytest.mark.skipif(not TEST_DB_URL, reason="TEST_DB_URL is not set")

DIM = 1024


def vec(x: float) -> list[float]:
    """A vector at distance |x| from the origin."""
    return [x] + [0.0] * (DIM - 1)


@pytest.fixture
def db():
    engine = create_engine(TEST_DB_URL)
    with engine.connect() as conn:
        tx = conn.begin()
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.execute(text("CREATE SCHEMA retriever_test"))
        conn.execute(text("SET LOCAL search_path TO retriever_test, public"))
        # checkfirst=False: otherwise tables already in public count as existing and get used.
        Base.metadata.create_all(conn, checkfirst=False)
        with Session(bind=conn) as session:
            yield session
        tx.rollback()
    engine.dispose()


def add_document(db: Session, title: str, distances: list[float]) -> None:
    """Insert one chunk per distance, in the given order."""
    doc = Document(title=title, s3_uri=f"s3://test/{title}", mime="application/pdf")
    for seq, distance in enumerate(distances):
        chunk = Chunk(seq=seq, text=f"{title}-{seq}", meta_json={})
        chunk.embedding = Embedding(vector=vec(distance))
        doc.chunks.append(chunk)
    db.add(doc)
    db.flush()


def test_returns_nearest_chunks_not_first_inserted(db):
    # The closest chunks are inserted last, so ordering by id would miss them.
    add_document(db, "doc", [9.0, 8.0, 7.0, 2.0, 1.0])

    rows = top_k_by_vector(db, vec(0.0), top_k=2)

    assert [r["text"] for r in rows] == ["doc-4", "doc-3"]
    assert [r["distance"] for r in rows] == pytest.approx([1.0, 2.0])


def test_searches_across_documents(db):
    add_document(db, "old", [5.0, 3.0])
    add_document(db, "new", [4.0, 1.0])

    rows = top_k_by_vector(db, vec(0.0), top_k=3)

    assert [(r["title"], r["seq"]) for r in rows] == [("new", 1), ("old", 1), ("new", 0)]


def test_top_k_larger_than_corpus_returns_everything_in_order(db):
    add_document(db, "doc", [2.0, 1.0])

    rows = top_k_by_vector(db, vec(0.0), top_k=10)

    assert [r["seq"] for r in rows] == [1, 0]


def test_line_search_gives_each_chunk_one_place(db):
    doc = Document(title="doc", s3_uri="s3://test/doc", mime="text/markdown")
    for seq, distances in enumerate([[5.0, 4.0], [1.0, 2.0, 9.0], [3.0]]):
        doc.chunks.append(Chunk(seq=seq, text=f"piece {seq}", meta_json={},
                                lines=[LineEmbedding(vector=vec(d)) for d in distances]))
    db.add(doc)
    db.flush()

    rows = top_k_by_vector(db, vec(0.0), top_k=2, by_line=True)

    assert [(r["seq"], r["distance"]) for r in rows] == [(1, 1.0), (2, 3.0)]


def chain(db, *pieces):
    """One note whose pieces sit in this order. A piece starting with + carries on the one before."""
    doc = Document(title="n", s3_uri="s3://test/n", mime="text/markdown")
    for seq, body in enumerate(pieces):
        doc.chunks.append(Chunk(seq=seq, text="n\n" + body.lstrip("+"),
                                meta_json={"starts_topic": not body.startswith("+")}))
    db.add(doc)
    db.flush()
    return lambda *seqs: [{"document_id": doc.id, "seq": s, "text": doc.chunks[s].text} for s in seqs]


def test_closest_lines_come_from_the_pieces_next_to_it(db):
    add_document(db, "another note", [1.0])
    found = chain(db, "far", "a\nb\n\nc\nd", "here", "+e\nf\ng\nh", "far")

    [row] = with_neighbours(db, found(2), "closest")

    assert row["text"] == (
        "(just above it in the same note, a separate topic nearby:)\nb\nc\nd\n\n"
        "n\nhere\n\n(just below it in the same note:)\ne\nf\ng")


def test_fading_adds_one_line_from_two_steps_away_and_then_nothing(db):
    found = chain(db, "too far", "a\nb", "c", "here")

    [row] = with_neighbours(db, found(3), "fading")

    assert row["text"] == (
        "(further above it in the same note, a separate topic nearby:)\nb\n\n"
        "(just above it in the same note, a separate topic nearby:)\nc\n\nn\nhere")


def test_nothing_is_shown_twice(db):
    found = chain(db, "one", "two", "three", "four")

    rows = with_neighbours(db, found(0, 1, 3), "fading")

    assert "".join(r["text"] for r in rows).count("three") == 1
    assert all("".join(r["text"] for r in rows).count(w) == 1 for w in ("one", "two", "four"))


def test_search_results_can_be_linked(db):
    doc = Document(title="n", s3_uri="s3://test/n", mime="text/markdown")
    for seq, distance in enumerate([5.0, 1.0]):
        doc.chunks.append(Chunk(seq=seq, text=f"n\npiece {seq}", meta_json={"starts_topic": True},
                                lines=[LineEmbedding(vector=vec(distance))]))
    db.add(doc)
    db.flush()

    [row] = with_neighbours(db, top_k_by_vector(db, vec(0.0), top_k=1, by_line=True), "closest")

    assert row["text"].endswith("n\npiece 1") and "piece 0" in row["text"]
