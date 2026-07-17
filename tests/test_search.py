from rag_lab.search import Document, HybridSearch, reciprocal_rank_fusion


def test_rrf_promotes_document_found_by_both_methods():
    first = Document("1", "Agent", "tool calling", "a.md")
    second = Document("2", "RAG", "vector search", "b.md")

    results = reciprocal_rank_fusion([[(first, 1.0), (second, 0.5)], [(second, 0.9)]])

    assert results[0].document.id == "2"
    assert results[0].matched_by == ("keyword", "semantic")


def test_hybrid_search_returns_source_for_citation():
    engine = HybridSearch([Document("1", "FastAPI", "validated Python API backend", "backend.md")])

    result = engine.search("Python backend")[0]

    assert result.document.source == "backend.md"
