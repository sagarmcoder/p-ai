"""Linked pieces: the pieces of a note form a chain, and each one is shown with its neighbours.

A piece's place in the chain is its document and seq, so its neighbours are one step up or down.
Only the writer's own lines are shown from a neighbour, never its heading. A heading may not
describe what is under it.
"""
from sqlalchemy.orm import Session

from ..models import Chunk
from .layout import lines_with_words

# How many lines to show from one step away, two steps away and so on. Further counts less.
REACH = {"closest": (3,), "fading": (3, 1)}


def _mark(distance: int, above: bool, separate: bool) -> str:
    where = f"{'just' if distance == 1 else 'further'} {'above' if above else 'below'}"
    return f"({where} it in the same note{', a separate topic nearby' if separate else ''}:)"


def with_neighbours(db: Session, rows: list[dict], kind: str) -> list[dict]:
    """Add the closest lines around each found piece. No line of a note is shown twice."""
    reach = REACH[kind]
    found = {(r["document_id"], r["seq"]) for r in rows}
    shown = set()
    linked = []
    for row in rows:
        note, here = row["document_id"], row["seq"]
        near = {c.seq: c for c in db.query(Chunk).filter(
            Chunk.document_id == note, Chunk.seq.between(here - len(reach), here + len(reach)))}
        above, below = [], []
        for distance, count in enumerate(reach, start=1):
            for seq, is_above in ((here - distance, True), (here + distance, False)):
                if seq not in near or (note, seq) in found:
                    continue
                lines = list(enumerate(lines_with_words(near[seq].text.split("\n", 1)[1])))
                closest = lines[-count:] if is_above else lines[:count]
                new = [line for i, line in closest if (note, seq, i) not in shown]
                shown.update((note, seq, i) for i, _ in closest)
                if not new:
                    continue
                between = range(seq + 1, here + 1) if is_above else range(here + 1, seq + 1)
                separate = any(near[s].meta_json["starts_topic"] for s in between)
                block = "\n".join([_mark(distance, is_above, separate), *new])
                above.insert(0, block) if is_above else below.append(block)
        linked.append({**row, "text": "\n\n".join([*above, row["text"], *below])})
    return linked
