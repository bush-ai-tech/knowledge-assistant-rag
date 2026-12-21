"""FastAPI service.

POST /ask         {"question": "..."} -> answer + document/page citations
POST /documents   upload a PDF (multipart) -> ingested immediately
GET  /documents   list ingested documents
GET  /health
"""

from __future__ import annotations

import json
import shutil
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field

from .agent import AskResponse, ask
from .db import connect, init_db
from .ingest import ingest_file


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Company Knowledge Assistant", version="1.0.0", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    top_k: int | None = Field(default=None, ge=1, le=20)


@app.post("/ask", response_model=AskResponse)
async def ask_endpoint(req: AskRequest) -> AskResponse:
    res = await ask(req.question, req.top_k)
    with connect() as conn:
        conn.execute(
            "INSERT INTO query_log (question, found, answer, citations, top_similarity, latency_ms) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (res.question, res.found, res.answer, json.dumps([c.model_dump() for c in res.citations]),
             res.top_similarity, res.latency_ms),
        )
        conn.commit()
    return res


@app.post("/documents")
async def upload_document(file: UploadFile) -> dict:
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / Path(file.filename).name
        with path.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        try:
            status = ingest_file(path)
        except ValueError as e:
            raise HTTPException(422, str(e))
    return {"document": path.name, "status": status}


@app.get("/documents")
def list_documents() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT d.name, d.pages, count(c.id), d.ingested_at FROM documents d "
            "LEFT JOIN chunks c ON c.document_id = d.id GROUP BY d.id ORDER BY d.name"
        ).fetchall()
    return [{"document": r[0], "pages": r[1], "chunks": r[2], "ingested_at": r[3].isoformat()} for r in rows]


@app.get("/health")
def health() -> dict:
    with connect() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}
