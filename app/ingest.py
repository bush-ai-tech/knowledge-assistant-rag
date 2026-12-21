"""Ingest PDFs into Postgres: extract pages, chunk, embed, store.

Usage:  python -m app.ingest sample_docs/
Re-ingesting a changed file replaces its chunks; unchanged files are skipped.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from .config import get_settings
from .db import connect, init_db
from .embeddings import Embedder, get_embedder
from .pdf_loader import load_pdf_chunks


def doc_label(name: str) -> str:
    return Path(name).stem.replace("_", " ")


def ingest_file(path: Path, embedder: Embedder | None = None) -> str:
    s = get_settings()
    embedder = embedder or get_embedder()
    sha = hashlib.sha256(path.read_bytes()).hexdigest()

    with connect() as conn:
        row = conn.execute("SELECT id, sha256 FROM documents WHERE name = %s", (path.name,)).fetchone()
        if row and row[1] == sha:
            return "unchanged"

        chunks = load_pdf_chunks(path, s.chunk_chars, s.chunk_overlap)
        if not chunks:
            raise ValueError(f"No extractable text in {path.name} (scanned PDF? run OCR first)")
        # The document name is prepended for embedding so chunks carry their context.
        vectors = embedder.embed_documents([f"{doc_label(c.document)}: {c.text}" for c in chunks])
        pages = max(c.page for c in chunks)

        if row:
            conn.execute("DELETE FROM documents WHERE id = %s", (row[0],))
        doc_id = conn.execute(
            "INSERT INTO documents (name, pages, sha256) VALUES (%s, %s, %s) RETURNING id",
            (path.name, pages, sha),
        ).fetchone()[0]
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO chunks (document_id, page, chunk_index, content, embedding) "
                "VALUES (%s, %s, %s, %s, %s::vector)",
                [(doc_id, c.page, c.chunk_index, c.text, v) for c, v in zip(chunks, vectors)],
            )
        conn.commit()
    return "updated" if row else "added"


def main(argv: list[str]) -> None:
    init_db()
    target = Path(argv[0] if argv else "sample_docs")
    files = sorted(target.glob("*.pdf")) if target.is_dir() else [target]
    for f in files:
        print(f"{ingest_file(f):9s} {f.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
