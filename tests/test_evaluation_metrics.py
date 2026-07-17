import pytest

from evaluation_lab.metrics import exact_match, groundedness, keyword_recall, relevance


def test_normalized_exact_and_phrase_keyword_recall():
    candidate = "¡El DATA Steward aprueba la clasificación!"

    assert exact_match(candidate, "El data steward aprueba la clasificacion") == 1.0
    assert keyword_recall(candidate, ("Data Steward", "clasificación")) == 1.0


def test_groundedness_exposes_unsupported_content_tokens():
    score = groundedness(
        "Buenos Aires es capital de Argentina y Marte",
        ("Buenos Aires es la capital de Argentina.",),
    )

    assert score == pytest.approx(4 / 5)


def test_relevance_is_expected_content_token_recall():
    assert relevance("FastAPI crea una API", "FastAPI crea una API validada en Python") == 0.6
