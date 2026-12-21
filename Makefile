db:        ; docker compose up -d db
docs:      ; python scripts/make_sample_docs.py sample_docs
ingest:    ; python -m app.ingest sample_docs
serve:     ; uvicorn app.api:app --reload
test:      ; pytest -q
eval:      ; python -m eval.run_eval --set test
eval-offline: ; python -m eval.run_eval --set test --model extractive
.PHONY: db docs ingest serve test eval eval-offline
