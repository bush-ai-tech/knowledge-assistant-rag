# Company Knowledge Assistant (RAG)

Staff ask a question in plain language. The assistant answers **only** from the company's own PDFs
(procedures, manuals, tender documents), shows the **document and page** behind every answer, and
says so when the answer is not in the documents.

**Stack:** Python 3.11+, FastAPI, PostgreSQL 16 + pgvector, PydanticAI, fastembed (local bge-small embeddings)

```
POST /ask  {"question": "What does fault code E-205 mean and what should I do?"}

{
  "found": true,
  "answer": "E-205 Baghouse high differential pressure (above 2.5 kPa): run the pulse cleaning cycle;
             if the alarm stays on, inspect bags for blinding.",
  "citations": [{"document": "OPS-010_Asphalt_Plant_Operating_Manual.pdf", "page": 5, "excerpt": "..."}],
  "top_similarity": 0.64,
  ...
}
```
(Real output from the offline mode. With an LLM the answer is phrased rather than quoted.)

## How it works

```
PDF ──► page text ──► strip headers/footers ──► sentence-packed chunks (page kept) ──► bge-small embeddings
                                                                                       │
                                                         Postgres: chunks(content, page, vector(384), tsvector)
                                                                                       │
question ──► hybrid search: pgvector cosine  +  Postgres full-text  ──►  reciprocal rank fusion ──► top 5
                                                                                       │
            refusal gate: best similarity < MIN_SIMILARITY ──► "not found" (LLM is never called)
                                                                                       │
            PydanticAI agent ──► structured Answer {found, answer, sources: ["S1", ...]}
                                   output validator: cited tags must exist; found=true needs a citation
                                   (otherwise ModelRetry, the model must fix it)
                                                                                       │
            tags mapped back to document + page ──► response, logged to query_log
```

Design choices worth noting:

* **Hybrid retrieval.** Vector search handles paraphrases ("time off" → "annual leave"); keyword search
  catches exact tokens such as fault codes (`E-205`), form numbers and amounts. Both run inside Postgres,
  fused with RRF in one SQL query (`app/retrieval.py`).
* **Page-level citations by construction.** Chunks never cross a page boundary, so every citation is an
  exact page. The model cites opaque tags (`S1`, `S2`); the server, not the model, turns them into
  document names and pages, so the model cannot invent a source.
* **Two layers of refusal.** A cheap similarity gate stops clearly off-topic questions before any LLM
  call. Questions that look on-topic but are not answered in the documents (e.g. "warranty period of
  the AB-160 burner") must be caught by the model's `found=false`, which the prompt and schema require.
* **Local embeddings.** Documents are embedded on CPU; only the 5 retrieved excerpts are sent to the LLM.
* **Re-ingest is idempotent.** Files are keyed by SHA-256; changed files replace their chunks.
* **Offline mode.** `ANSWER_MODEL=extractive` swaps the LLM for a PydanticAI `FunctionModel` that quotes
  the best-matching sentence. Used for demos without an API key and as a baseline in the evaluation.

## Results

Evaluation set: 30 questions written in staff language (`eval/test_set.json`): 24 answerable from the
documents and 6 that are not, including tricky near-misses that use the same vocabulary as the documents.
A question is correct only if the answer contains the expected fact **and** cites the expected document
and page; an out-of-scope question is correct only if the assistant refuses. The refusal threshold was
tuned on a separate 10-question dev set (`eval/dev_set.json`), not on the test set.

| Metric (30-question test set, run 2026-12-21) | Retrieval + offline extractive answerer |
|---|---|
| Right page ranked **1st** by hybrid retrieval | **24/24 (100%)** |
| Correct document and page cited | 23/24 |
| Answerable questions fully correct | 20/24 |
| Out-of-scope questions refused | 2/6 |
| **Overall** | **22/30 (73%)** |
| Median time per question (CPU, no LLM) | 0.05 s |

Full per-question output: [`eval/results/test_extractive.md`](eval/results/test_extractive.md).

What this shows: retrieval is solid (the right page was the top hit for every answerable question).
The offline answerer is a keyword baseline: it cannot reason ("60 workers at 1 first aider per 25") and
it refuses only clearly off-topic questions. Refusing in-domain near-misses is the LLM's job, so the
headline number for the full system comes from the LLM run below.

Run the full system with an LLM:

```bash
python -m eval.run_eval --set test --model anthropic:claude-sonnet-5-5   # or openai:gpt-4.1-mini, etc.
```

Results are written to `eval/results/test_<model>.md` and `.json`.

## Run it

```bash
docker compose up -d db                       # Postgres 16 + pgvector
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                          # set ANSWER_MODEL and your API key

python scripts/make_sample_docs.py sample_docs   # (PDFs are already included)
python -m app.ingest sample_docs                 # downloads the embedding model on first run (~30 MB)
uvicorn app.api:app --reload                     # http://localhost:8000/docs

curl -s localhost:8000/ask -H 'content-type: application/json' \
     -d '{"question": "How many days of annual leave do I get?"}' | jq
curl -s -F file=@my_manual.pdf localhost:8000/documents      # add a document
pytest -q                                                    # unit tests, no DB or LLM needed
```

## Project layout

```
app/
  pdf_loader.py   page extraction, header/footer removal, page-aware chunking
  embeddings.py   fastembed (bge-small-en-v1.5) + hashing embedder for tests
  db.py           schema: documents, chunks (vector + tsvector, HNSW + GIN indexes), query_log
  ingest.py       CLI and function used by the upload endpoint
  retrieval.py    hybrid search with reciprocal rank fusion, one SQL query
  agent.py        PydanticAI agent, structured output, citation validator, refusal gate, offline model
  api.py          FastAPI endpoints
eval/
  build_sets.py   test (30) and dev (10) question sets with expected document, page and facts
  run_eval.py     runs a set, scores it, writes JSON + Markdown; --sweep tunes the refusal threshold
  results/        saved runs
sample_docs/      5 generated PDFs (23 pages) for a fictional road construction company
scripts/make_sample_docs.py
tests/            unit tests (chunking, footer removal, citation validator)
```

## Sample data

The PDFs describe **Kilima Roads & Asphalt Ltd, a fictional company**: a leave policy, a site safety
procedure, an asphalt plant operating manual with fault codes, a procurement and expenses procedure, and
a tender for an 8.4 km road rehabilitation from a fictional county roads agency. All names, numbers and
phone numbers are invented. Regenerate or edit them in `scripts/make_sample_docs.py`.

## Limits and next steps

* Scanned PDFs need OCR first (the ingester rejects files with no text layer).
* Tables are read as plain text; a layout-aware parser would help for tender BoQs.
* Add access control per document group, and Langfuse/Logfire tracing of each answer.
