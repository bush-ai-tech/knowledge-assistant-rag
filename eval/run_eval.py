"""Evaluate the assistant on a question set.

    python -m eval.run_eval --set test --model extractive
    python -m eval.run_eval --set test --model anthropic:claude-sonnet-5-5
    python -m eval.run_eval --set dev --sweep      # pick MIN_SIMILARITY on the dev set

A question counts as correct when:
  * answerable:   found=True, a citation points to the expected document AND page,
                  and the answer contains at least one expected fact string;
  * unanswerable: found=False (the assistant refused).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from app.agent import ask
from app.config import get_settings
from app.retrieval import search

HERE = Path(__file__).parent


def norm(s: str) -> str:
    return " ".join(s.lower().replace("\u2013", "-").split())


def sweep(questions: list[dict]) -> None:
    """Print top similarity per question and the accuracy of each refusal threshold."""
    rows = []
    for q in questions:
        hits = search(q["question"], get_settings().top_k)
        rows.append((max(h.similarity for h in hits), q["answerable"], q["question"]))
    for sim, ans, text in sorted(rows):
        print(f"{sim:.3f}  {'ANS ' if ans else 'NONE'}  {text}")
    print("\nthreshold  gate-accuracy")
    for t in [x / 100 for x in range(50, 81, 2)]:
        acc = sum((sim >= t) == ans for sim, ans, _ in rows) / len(rows)
        print(f"  {t:.2f}     {acc:.0%}")


async def run(questions: list[dict], model: str) -> dict:
    results = []
    for q in questions:
        t0 = time.perf_counter()
        retrieved = search(q["question"], get_settings().top_k)
        res = await ask(q["question"], model=model)
        elapsed = time.perf_counter() - t0

        cited = {(c.document, c.page) for c in res.citations}
        ranks = [i for i, r in enumerate(retrieved, 1) if (r.document, r.page) == (q["document"], q["page"])]
        if q["answerable"]:
            cite_ok = (q["document"], q["page"]) in cited
            fact_ok = any(norm(e) in norm(res.answer) for e in q["expect_any"])
            correct = res.found and cite_ok and fact_ok
        else:
            cite_ok = fact_ok = None
            correct = not res.found
        results.append({
            **q,
            "found": res.found,
            "answer": res.answer,
            "citations": [f"{c.document} p.{c.page}" for c in res.citations],
            "retrieval_rank": ranks[0] if ranks else None,
            "top_similarity": round(res.top_similarity or 0, 3),
            "citation_ok": cite_ok,
            "fact_ok": fact_ok,
            "correct": correct,
            "seconds": round(elapsed, 2),
        })
        mark = "PASS" if correct else "FAIL"
        print(f"[{mark}] {q['question'][:70]:70s} -> {'found' if res.found else 'refused'}")

    ans = [r for r in results if r["answerable"]]
    unans = [r for r in results if not r["answerable"]]
    summary = {
        "model": model,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "settings": {"top_k": get_settings().top_k, "min_similarity": get_settings().min_similarity,
                     "embedding_model": get_settings().embedding_model},
        "total": len(results),
        "correct": sum(r["correct"] for r in results),
        "answerable": len(ans),
        "answerable_correct": sum(r["correct"] for r in ans),
        "retrieval_hit_at_1": sum(r["retrieval_rank"] == 1 for r in ans),
        "retrieval_hit_at_k": sum(r["retrieval_rank"] is not None for r in ans),
        "correct_citation": sum(bool(r["citation_ok"]) for r in ans),
        "false_refusals": sum(not r["found"] for r in ans),
        "unanswerable": len(unans),
        "correctly_refused": sum(r["correct"] for r in unans),
        "median_seconds": statistics.median(r["seconds"] for r in results),
    }
    return {"summary": summary, "results": results}


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines = [
        f"# Evaluation: {s['model']}",
        "",
        f"Run at {s['run_at']} · top_k={s['settings']['top_k']} · min_similarity={s['settings']['min_similarity']}"
        f" · embeddings={s['settings']['embedding_model']}",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| **Overall correct** | **{s['correct']}/{s['total']} ({s['correct'] / s['total']:.0%})** |",
        f"| Answerable questions answered correctly (right fact + right page cited) | {s['answerable_correct']}/{s['answerable']} |",
        f"| Correct document and page cited | {s['correct_citation']}/{s['answerable']} |",
        f"| Retrieval: right page ranked 1st | {s['retrieval_hit_at_1']}/{s['answerable']} |",
        f"| Retrieval: right page in top {s['settings']['top_k']} | {s['retrieval_hit_at_k']}/{s['answerable']} |",
        f"| Wrongly refused (answer was in the docs) | {s['false_refusals']}/{s['answerable']} |",
        f"| Out-of-scope questions correctly refused | {s['correctly_refused']}/{s['unanswerable']} |",
        f"| Median time per question | {s['median_seconds']} s |",
        "",
        "## Per question",
        "",
        "| # | Question | Result | Cited | Answer |",
        "|---|---|---|---|---|",
    ]
    for i, r in enumerate(report["results"], 1):
        ans = r["answer"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {i} | {r['question']} | {'✅' if r['correct'] else '❌'} | "
                     f"{', '.join(r['citations']) or '(refused)'} | {ans[:160]} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--set", default="test", choices=["test", "dev"])
    p.add_argument("--model", default=None, help="PydanticAI model string, or 'extractive'")
    p.add_argument("--sweep", action="store_true", help="tune the refusal threshold")
    a = p.parse_args()
    questions = json.loads((HERE / f"{a.set}_set.json").read_text())
    if a.sweep:
        sweep(questions)
        return
    model = a.model or get_settings().answer_model
    report = asyncio.run(run(questions, model))
    slug = model.replace(":", "_").replace("/", "_")
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / f"{a.set}_{slug}.json").write_text(json.dumps(report, indent=2))
    (out / f"{a.set}_{slug}.md").write_text(to_markdown(report))
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
