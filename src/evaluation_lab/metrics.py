from __future__ import annotations

import re
import unicodedata

from evaluation_lab.models import EvaluationCase, MetricScores

TOKEN_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)

# Function words are excluded from token-overlap metrics so the scores focus on
# domain content. Exact match still uses every normalized token.
STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "de",
        "del",
        "el",
        "en",
        "es",
        "esta",
        "is",
        "la",
        "las",
        "los",
        "of",
        "or",
        "the",
        "to",
        "un",
        "una",
        "y",
    }
)


def normalize_text(text: str) -> str:
    """Case-fold, remove accents/punctuation and collapse whitespace."""

    decomposed = unicodedata.normalize("NFKD", text.casefold())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(TOKEN_PATTERN.findall(without_accents))


def content_tokens(text: str) -> set[str]:
    return {token for token in normalize_text(text).split() if token not in STOP_WORDS}


def exact_match(candidate: str, expected: str) -> float:
    """Binary equality after deterministic text normalization."""

    return float(normalize_text(candidate) == normalize_text(expected))


def keyword_recall(candidate: str, required_keywords: tuple[str, ...]) -> float:
    """Fraction of normalized required phrases present in the candidate."""

    if not required_keywords:
        return 1.0
    normalized_candidate = f" {normalize_text(candidate)} "
    matches = sum(
        f" {normalize_text(keyword)} " in normalized_candidate for keyword in required_keywords
    )
    return matches / len(required_keywords)


def groundedness(candidate: str, context: tuple[str, ...]) -> float:
    """Share of unique candidate content tokens supported by supplied context.

    A context-free case receives a neutral score of 1.0. An empty candidate with
    context receives 0.0.
    """

    if not context:
        return 1.0
    candidate_tokens = content_tokens(candidate)
    if not candidate_tokens:
        return 0.0
    context_tokens = content_tokens(" ".join(context))
    return len(candidate_tokens & context_tokens) / len(candidate_tokens)


def relevance(candidate: str, expected: str) -> float:
    """Recall of unique expected content tokens in the candidate answer."""

    expected_tokens = content_tokens(expected)
    if not expected_tokens:
        return exact_match(candidate, expected)
    return len(content_tokens(candidate) & expected_tokens) / len(expected_tokens)


def score_case(case: EvaluationCase, candidate: str) -> MetricScores:
    return MetricScores(
        exact_match=exact_match(candidate, case.expected_answer),
        keyword_recall=keyword_recall(candidate, case.required_keywords),
        groundedness=groundedness(candidate, case.context),
        relevance=relevance(candidate, case.expected_answer),
    )

