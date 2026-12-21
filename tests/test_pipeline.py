"""Unit tests that run without a database, an embedding model or an LLM."""

import asyncio
from pathlib import Path

import pytest
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models.function import FunctionModel

from app.agent import Answer, Deps, agent, build_prompt
from app.pdf_loader import chunk_page, load_pdf_chunks, strip_repeated_lines
from app.retrieval import Retrieved

DOCS = Path(__file__).resolve().parent.parent / "sample_docs"


def test_repeated_footer_is_removed():
    pages = [f"Body {i}\nACME confidential | Page {i}" for i in range(1, 5)]
    cleaned = strip_repeated_lines(pages)
    assert all("confidential" not in p for p in cleaned)
    assert cleaned[2] == "Body 3"


def test_chunks_respect_size_and_keep_overlap():
    text = " ".join(f"Sentence number {i} is here." for i in range(60))
    chunks = chunk_page(text, max_chars=200, overlap=60)
    assert len(chunks) > 5
    assert all(len(c) <= 230 for c in chunks)
    last_sentence = chunks[0].split(". ")[-1]
    assert last_sentence.rstrip(".") in chunks[1]


def test_sample_pdf_chunks_have_page_numbers():
    chunks = load_pdf_chunks(DOCS / "OPS-010_Asphalt_Plant_Operating_Manual.pdf")
    pages = {c.page for c in chunks}
    assert pages == {1, 2, 3, 4, 5, 6}
    e205 = [c for c in chunks if "E-205" in c.text]
    assert e205 and e205[0].page == 5
    assert not any("Sample document for a fictional company" in c.text for c in chunks)


def _sources():
    r = Retrieved(1, "doc.pdf", 3, "Annual leave is 24 days.", 0.8, 0.03)
    return build_prompt("How much leave?", [r])


def _scripted(*answers: Answer) -> FunctionModel:
    calls = iter(answers)

    def fn(messages, info):
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, next(calls).model_dump())])

    return FunctionModel(fn)


def test_validator_rejects_invented_source_then_accepts_retry():
    prompt, tagged = _sources()
    model = _scripted(
        Answer(found=True, answer="24 days", sources=["S9"]),  # cites a tag that was never retrieved
        Answer(found=True, answer="24 days", sources=["S1"]),
    )
    out = asyncio.run(agent.run(prompt, deps=Deps(tagged), model=model)).output
    assert out.sources == ["S1"]


def test_validator_requires_citation_when_found():
    prompt, tagged = _sources()
    model = _scripted(*[Answer(found=True, answer="24 days", sources=[])] * 5)
    with pytest.raises(Exception):
        asyncio.run(agent.run(prompt, deps=Deps(tagged), model=model))


def test_not_found_answer_needs_no_sources():
    prompt, tagged = _sources()
    model = _scripted(Answer(found=False, answer="Not in the documents.", sources=[]))
    out = asyncio.run(agent.run(prompt, deps=Deps(tagged), model=model)).output
    assert out.found is False
