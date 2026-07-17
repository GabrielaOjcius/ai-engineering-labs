from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from rag_lab import Document, HybridSearch

DOCUMENTS = (
    Document(
        "agent-loop",
        "Agentic loop",
        "A bounded agent alternates model decisions and allow-listed tool executions.",
        "labs/01-agentic-ai-patterns/README.md",
    ),
    Document(
        "fastapi",
        "FastAPI backend",
        "The API exposes health and retrieval endpoints with validated request schemas.",
        "labs/02-fastapi-ai-backend/README.md",
    ),
    Document(
        "rrf",
        "Hybrid retrieval",
        "Reciprocal Rank Fusion combines keyword and semantic ranked result lists.",
        "labs/03-rag-vector-search/README.md",
    ),
)
search_engine = HybridSearch(DOCUMENTS)
app = FastAPI(title="AI Engineering Labs API", version="0.2.0")


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)


class SearchResponse(BaseModel):
    id: str
    title: str
    content: str
    source: str
    score: float
    matched_by: tuple[str, ...]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-engineering-labs"}


@app.get("/health/live")
def liveness() -> dict[str, str]:
    """Process-level probe: it must not depend on external services."""

    return {"status": "alive"}


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    """MVP readiness probe; dependency checks will be added with live adapters."""

    return {"status": "ready", "mode": "offline"}


@app.post("/v1/search", response_model=list[SearchResponse])
def search(request: SearchRequest) -> list[SearchResponse]:
    try:
        results = search_engine.search(request.query, request.limit)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return [
        SearchResponse(
            id=result.document.id,
            title=result.document.title,
            content=result.document.content,
            source=result.document.source,
            score=result.score,
            matched_by=result.matched_by,
        )
        for result in results
    ]
