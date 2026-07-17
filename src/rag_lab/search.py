from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(r"[\wáéíóúñ]+", re.IGNORECASE)


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    content: str
    source: str


@dataclass(frozen=True)
class SearchResult:
    document: Document
    score: float
    matched_by: tuple[str, ...]


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def reciprocal_rank_fusion(
    result_lists: Iterable[list[tuple[Document, float]]], *, k: int = 60
) -> list[SearchResult]:
    """Fuse ranked lists using the RRF pattern reused from the Zoomcamp notebook."""

    scores: dict[str, float] = {}
    documents: dict[str, Document] = {}
    methods: dict[str, list[str]] = {}
    for method_index, results in enumerate(result_lists):
        method = ("keyword", "semantic")[min(method_index, 1)]
        for rank, (document, _) in enumerate(results, start=1):
            scores[document.id] = scores.get(document.id, 0.0) + 1 / (k + rank)
            documents[document.id] = document
            methods.setdefault(document.id, []).append(method)
    return [
        SearchResult(documents[doc_id], round(score, 6), tuple(methods[doc_id]))
        for doc_id, score in sorted(scores.items(), key=lambda item: item[1], reverse=True)
    ]


class HybridSearch:
    """Offline lexical + lightweight semantic search, replaceable by pgvector later."""

    def __init__(self, documents: Iterable[Document]):
        self.documents = tuple(documents)
        if not self.documents:
            raise ValueError("at least one document is required")

    def _rank(self, query: str, semantic: bool) -> list[tuple[Document, float]]:
        query_counts = Counter(_tokens(query))
        ranked = []
        for document in self.documents:
            doc_counts = Counter(_tokens(f"{document.title} {document.content}"))
            overlap = sum(min(count, doc_counts[token]) for token, count in query_counts.items())
            if semantic:
                denominator = math.sqrt(sum(query_counts.values()) * sum(doc_counts.values())) or 1
                score = overlap / denominator
            else:
                score = float(overlap)
            if score > 0:
                ranked.append((document, score))
        return sorted(ranked, key=lambda item: item[1], reverse=True)

    def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        if not query.strip():
            raise ValueError("query is required")
        return reciprocal_rank_fusion(
            [self._rank(query, semantic=False), self._rank(query, semantic=True)]
        )[:limit]
