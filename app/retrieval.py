"""Hybrid retrieval: pgvector cosine search + Postgres full-text search,
merged with reciprocal rank fusion (RRF).

Vector search finds paraphrases ("time off" -> "annual leave"); keyword search
catches exact terms such as fault codes ("E-205") and form numbers.
"""

from __future__ import annotations

from dataclasses import dataclass

from .db import connect
from .embeddings import Embedder, get_embedder

RRF_K = 60

HYBRID_SQL = """
WITH vec AS (
    SELECT c.id, 1 - (c.embedding <=> %(qvec)s::vector) AS similarity,
           row_number() OVER (ORDER BY c.embedding <=> %(qvec)s::vector) AS rnk
    FROM chunks c
    ORDER BY c.embedding <=> %(qvec)s::vector
    LIMIT %(pool)s
),
kw AS (
    SELECT c.id, row_number() OVER (ORDER BY ts_rank_cd(c.tsv, q) DESC) AS rnk
    FROM chunks c, websearch_to_tsquery('english', %(qtext)s) q0,
         LATERAL (SELECT to_tsquery('english', replace(q0::text, ' & ', ' | ')) AS q) q1
    WHERE q0::text <> '' AND c.tsv @@ q
    ORDER BY ts_rank_cd(c.tsv, q) DESC
    LIMIT %(pool)s
)
SELECT c.id, d.name, c.page, c.content,
       1 - (c.embedding <=> %(qvec)s::vector) AS similarity,
       COALESCE(1.0 / (%(k)s + vec.rnk), 0) + COALESCE(1.0 / (%(k)s + kw.rnk), 0) AS rrf
FROM chunks c
JOIN documents d ON d.id = c.document_id
LEFT JOIN vec ON vec.id = c.id
LEFT JOIN kw  ON kw.id = c.id
WHERE vec.id IS NOT NULL OR kw.id IS NOT NULL
ORDER BY rrf DESC
LIMIT %(top_k)s
"""


@dataclass
class Retrieved:
    chunk_id: int
    document: str
    page: int
    text: str
    similarity: float
    score: float

    @property
    def ref(self) -> str:
        return f"{self.document} p.{self.page}"


def search(question: str, top_k: int = 5, embedder: Embedder | None = None) -> list[Retrieved]:
    embedder = embedder or get_embedder()
    qvec = embedder.embed_query(question)
    params = {"qvec": qvec, "qtext": question, "pool": max(20, top_k * 4), "k": RRF_K, "top_k": top_k}
    with connect() as conn:
        rows = conn.execute(HYBRID_SQL, params).fetchall()
    return [Retrieved(r[0], r[1], r[2], r[3], float(r[4]), float(r[5])) for r in rows]
