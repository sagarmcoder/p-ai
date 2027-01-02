from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Chunk, Document, Embedding
from ..services import chunker, embeddings, layout_chunks, note_layout

router = APIRouter()


@router.post("/sync")
def sync_notes(db: Session = Depends(get_db)):
    folder = Path(settings.NOTES_DIR).expanduser()
    if not folder.is_dir():
        raise HTTPException(404, f"Notes folder not found: {folder}")

    notes = pieces = cut_by_size = 0
    for path in sorted(folder.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if settings.LAYOUT_CHUNKS:
            chunks, long_sections = layout_chunks.chunks(path.stem, text)
            cut_by_size += long_sections
        elif settings.NOTES_LEGEND:
            chunks = note_layout.chunks(path.stem, text)
        else:
            chunks = list(chunker.safe_chunks(text))
        if not chunks:
            continue
        vectors = embeddings.embed_texts(chunks)

        uri = path.as_uri()
        db.query(Document).filter(Document.s3_uri == uri).delete()

        doc = Document(title=path.stem, s3_uri=uri, mime="text/markdown")
        for seq, (text, vector) in enumerate(zip(chunks, vectors)):
            doc.chunks.append(Chunk(seq=seq, text=text, embedding=Embedding(vector=vector)))
        db.add(doc)
        notes += 1
        pieces += len(chunks)

    db.commit()
    return {"notes": notes, "pieces": pieces, "cut_by_size": cut_by_size}
