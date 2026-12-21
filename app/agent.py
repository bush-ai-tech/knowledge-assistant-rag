"""Answer generation with PydanticAI.

Flow:
1. Hybrid search returns the top-k chunks for the question.
2. Refusal gate: if the best chunk is not similar enough, refuse without calling the LLM.
3. The LLM gets only the retrieved excerpts, each tagged [S1], [S2], ..., and must return
   a structured `Answer` (found flag, answer text, list of source tags).
4. An output validator rejects answers that cite a tag that was not retrieved, or that
   claim found=True without any citation, and asks the model to try again.
5. Source tags are mapped back to document name + page for the response.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass

from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from .config import get_settings
from .retrieval import Retrieved, search

NOT_FOUND_MESSAGE = (
    "I could not find this in the company documents. "
    "Please check with the document owner or rephrase the question."
)

INSTRUCTIONS = """\
You are the internal knowledge assistant of Kilima Roads & Asphalt Ltd.
Answer staff questions using ONLY the document excerpts provided in the user message.

Rules:
- Every fact in your answer must come from the excerpts. Do not use outside knowledge.
- Cite the excerpts you used by their tags, e.g. ["S1", "S3"].
- If the excerpts do not contain the answer, set found=false, leave sources empty, and do not guess.
- If the excerpts answer only part of the question, answer that part and say what is missing.
- Be short and specific: give the number, limit, form or step the person needs.
"""


class Answer(BaseModel):
    """Structured answer the model must return."""

    found: bool = Field(description="True only if the excerpts contain the answer.")
    answer: str = Field(description="The answer in plain language, or a short note on what is missing.")
    sources: list[str] = Field(default_factory=list, description='Tags of the excerpts used, e.g. ["S1"].')


class Citation(BaseModel):
    document: str
    page: int
    excerpt: str


class AskResponse(BaseModel):
    question: str
    found: bool
    answer: str
    citations: list[Citation]
    top_similarity: float | None
    latency_ms: int


@dataclass
class Deps:
    sources: dict[str, Retrieved]


def build_prompt(question: str, retrieved: list[Retrieved]) -> tuple[str, dict[str, Retrieved]]:
    tagged = {f"S{i}": r for i, r in enumerate(retrieved, start=1)}
    blocks = [f"[{tag}] ({r.document}, page {r.page})\n{r.text}" for tag, r in tagged.items()]
    prompt = "Document excerpts:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"
    return prompt, tagged


# --------------------------------------------------------------------------
# Offline "extractive" model: no LLM, quotes the best-matching sentence.
# Lets the whole pipeline (API, validator, evaluation) run without an API key.
# --------------------------------------------------------------------------

_STOP = set(
    "a an the is are was were be of to in on for and or what how many much do does did i we our "
    "can must should who when where which with by at from it this that there any my me per".split()
)


def _terms(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9\-]+", text.lower()) if t not in _STOP and len(t) > 1}


def _weight(terms: set[str]) -> float:
    # codes and numbers ("e-205", "300,000") are stronger evidence than ordinary words
    return sum(2.0 if any(ch.isdigit() for ch in t) else 1.0 for t in terms)


def _extractive(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    prompt = ""
    for part in messages[-1].parts:
        if getattr(part, "part_kind", "") == "user-prompt":
            prompt = part.content if isinstance(part.content, str) else str(part.content)
    question = prompt.rsplit("Question:", 1)[-1]
    q = _terms(question)
    best: tuple[float, str, str] = (0.0, "", "")
    for m in re.finditer(r"\[(S\d+)\] \([^)]*\)\n(.*?)(?=\n\n\[S\d+\]|\n\nQuestion:)", prompt, re.S):
        tag, body = m.group(1), m.group(2)
        for sent in re.split(r"(?<=[.!?])\s+", body):
            overlap = _weight(q & _terms(sent)) / (_weight(q) or 1)
            if overlap > best[0]:
                best = (overlap, tag, sent.strip())
    found = best[0] >= 0.25
    args = Answer(found=found, answer=best[2] if found else NOT_FOUND_MESSAGE, sources=[best[1]] if found else [])
    tool = info.output_tools[0].name
    return ModelResponse(parts=[ToolCallPart(tool, args.model_dump())])


def _make_model(name: str):
    return FunctionModel(_extractive, model_name="extractive") if name == "extractive" else name


agent = Agent[Deps, Answer](
    output_type=Answer,
    deps_type=Deps,
    instructions=INSTRUCTIONS,
    retries=2,
    defer_model_check=True,
)


@agent.output_validator
def check_citations(ctx: RunContext[Deps], out: Answer) -> Answer:
    unknown = [s for s in out.sources if s not in ctx.deps.sources]
    if unknown:
        raise ModelRetry(f"Sources {unknown} do not exist. Only cite these tags: {list(ctx.deps.sources)}")
    if out.found and not out.sources:
        raise ModelRetry("found=true needs at least one source tag. Cite the excerpt(s) you used.")
    return out


async def ask(question: str, top_k: int | None = None, model: str | None = None) -> AskResponse:
    s = get_settings()
    t0 = time.perf_counter()
    retrieved = search(question, top_k or s.top_k)
    top_sim = max((r.similarity for r in retrieved), default=None)

    def done(found: bool, answer: str, cites: list[Citation]) -> AskResponse:
        ms = int((time.perf_counter() - t0) * 1000)
        return AskResponse(question=question, found=found, answer=answer, citations=cites,
                           top_similarity=top_sim, latency_ms=ms)

    # Refusal gate: nothing relevant enough was retrieved -> do not let the LLM guess.
    if top_sim is None or top_sim < s.min_similarity:
        return done(False, NOT_FOUND_MESSAGE, [])

    prompt, tagged = build_prompt(question, retrieved)
    result = await agent.run(prompt, deps=Deps(tagged), model=_make_model(model or s.answer_model))
    out = result.output
    if not out.found:
        return done(False, out.answer or NOT_FOUND_MESSAGE, [])

    seen: set[tuple[str, int]] = set()
    cites: list[Citation] = []
    for tag in out.sources:
        r = tagged[tag]
        if (r.document, r.page) not in seen:
            seen.add((r.document, r.page))
            cites.append(Citation(document=r.document, page=r.page, excerpt=r.text[:300]))
    return done(True, out.answer, cites)
