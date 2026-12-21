"""PDF text extraction and page-aware chunking.

Every chunk keeps the document name and the 1-based page number it came from,
so answers can cite "document, page N".
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class Chunk:
    document: str
    page: int
    chunk_index: int
    text: str


def extract_pages(path: Path) -> list[str]:
    reader = PdfReader(str(path))
    pages = [(p.extract_text() or "") for p in reader.pages]
    return strip_repeated_lines(pages)


def strip_repeated_lines(pages: list[str]) -> list[str]:
    """Remove running headers/footers: lines that appear on most pages.

    Trailing page numbers are normalised first, so "... | Page 3" and "... | Page 4"
    count as the same line.
    """
    if len(pages) < 3:
        return pages

    def norm(line: str) -> str:
        return re.sub(r"(?i)(page\s*\d+(\s*(of|/)\s*\d+)?|^\d+)\s*$", "#", line.strip())

    counts = Counter()
    for page in pages:
        counts.update({norm(l) for l in page.splitlines() if l.strip()})
    threshold = max(2, int(len(pages) * 0.6))
    repeated = {line for line, n in counts.items() if n >= threshold}
    return ["\n".join(l for l in page.splitlines() if norm(l) not in repeated) for page in pages]


def _clean(text: str) -> str:
    text = re.sub(r"-\n(?=[a-z])", "", text)  # re-join hyphenated words
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n(?=\d+\.\s)", text)
    return [p.strip() for p in parts if p.strip()]


def chunk_page(text: str, max_chars: int, overlap: int) -> list[str]:
    """Greedy sentence packing into chunks of up to max_chars, with sentence overlap."""
    sentences = _split_sentences(_clean(text).replace("\n", " \n"))
    chunks: list[str] = []
    current: list[str] = []
    for sent in sentences:
        if current and len(" ".join(current)) + len(sent) + 1 > max_chars:
            chunks.append(" ".join(current))
            # carry trailing sentences forward as overlap
            tail: list[str] = []
            for s in reversed(current):
                if len(" ".join(tail)) + len(s) > overlap:
                    break
                tail.insert(0, s)
            current = tail
        current.append(sent)
    if current:
        chunks.append(" ".join(current))
    return [re.sub(r"\s+", " ", c).strip() for c in chunks if c.strip()]


def load_pdf_chunks(path: Path, max_chars: int = 700, overlap: int = 120) -> list[Chunk]:
    chunks: list[Chunk] = []
    for page_no, page_text in enumerate(extract_pages(path), start=1):
        for i, text in enumerate(chunk_page(page_text, max_chars, overlap)):
            chunks.append(Chunk(document=path.name, page=page_no, chunk_index=i, text=text))
    return chunks
