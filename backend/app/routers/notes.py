from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Chunk, Document, Embedding, LineEmbedding
from ..services import chunker, embeddings, layout, note_layout

router = APIRouter()


def _cut(title: str, text: str) -> list[layout.Piece]:
    if settings.CHUNKING == "basic":
        return layout.basic(title, text)
    if settings.CHUNKING == "full":
        return layout.full(title, text)
    if settings.NOTES_LEGEND:
        return [layout.Piece(*chunk.split("\n", 1)) for chunk in note_layout.chunks(title, text)]
    return [layout.Plain(chunk) for chunk in chunker.safe_chunks(text)]


@router.post("/sync")
def sync_notes(db: Session = Depends(get_db)):
    folder = Path(settings.NOTES_DIR).expanduser()
    if not folder.is_dir():
        raise HTTPException(404, f"Notes folder not found: {folder}")

    notes = pieces = 0
    for path in sorted(folder.rglob("*.md")):
        found = _cut(path.stem, path.read_text(encoding="utf-8"))
        if not found:
            continue

        uri = path.as_uri()
        db.query(Document).filter(Document.s3_uri == uri).delete()

        doc = Document(title=path.stem, s3_uri=uri, mime="text/markdown")
        # One list of texts to index for each piece: its lines, or the piece as a whole.
        indexed = [p.lines_for_search if settings.LINE_SEARCH else [p.for_search] for p in found]
        vectors = iter(embeddings.embed_texts([t for texts in indexed for t in texts]))
        for seq, (piece, texts) in enumerate(zip(found, indexed)):
            chunk = Chunk(seq=seq, text=piece.for_model,
                          meta_json={"starts_topic": piece.starts_topic})
            if settings.LINE_SEARCH:
                chunk.lines = [LineEmbedding(vector=next(vectors)) for _ in texts]
            else:
                chunk.embedding = Embedding(vector=next(vectors))
            doc.chunks.append(chunk)
        db.add(doc)
        notes += 1
        pieces += len(found)

    db.commit()
    return {"notes": notes, "pieces": pieces}
