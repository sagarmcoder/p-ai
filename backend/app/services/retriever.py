# retriever.py — pgvector search retriever
from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session


def _to_pgvector_literal(vec: List[float]) -> str:
    # pgvector expects "[v1,v2,...]"
    return "[" + ",".join(f"{x:.6f}" for x in vec) + "]"


def top_k_by_vector(db: Session, query_vec: List[float], top_k: int = 4,
                    by_line: bool = False) -> List[Dict[str, Any]]:
    """
    Returns the top_k chunks nearest to query_vec (L2), closest first.
    With by_line, a chunk is as close as its closest line, so it never takes two places.
    Each item is a dict: {seq, title, text, distance}
    """
    vec_lit = _to_pgvector_literal(query_vec)

    table = "line_embeddings" if by_line else "embeddings"
    sql = text(f"""
        SELECT
            c.seq                                 AS seq,
            d.title                               AS title,
            c.text                                AS text,
            MIN(e.vector <-> CAST(:query_vec AS vector)) AS distance
        FROM {table} e
        JOIN chunks     c ON c.id = e.chunk_id
        JOIN documents  d ON d.id = c.document_id
        GROUP BY c.id, d.title
        ORDER BY distance, c.id
        LIMIT :top_k
    """)

    rows = db.execute(sql, {"query_vec": vec_lit, "top_k": top_k}).mappings().all()

    return [
        {"seq": r["seq"], "title": r["title"], "text": r["text"], "distance": r["distance"]}
        for r in rows
    ]
