from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def _validate_score(name: str, value: float) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1")


@dataclass(frozen=True, slots=True)
class EvaluationCase:
    """One versioned, deterministic example in an LLM evaluation dataset."""

    id: str
    prompt: str
    expected_answer: str
    context: tuple[str, ...] = ()
    required_keywords: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("case id is required")
        if not self.prompt.strip():
            raise ValueError("prompt is required")
        if not self.expected_answer.strip():
            raise ValueError("expected_answer is required")


@dataclass(frozen=True, slots=True)
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0

    def __post_init__(self) -> None:
        if self.input_tokens < 0 or self.output_tokens < 0:
            raise ValueError("token counts cannot be negative")

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True, slots=True)
class ModelResponse:
    text: str
    usage: TokenUsage = field(default_factory=TokenUsage)
    model: str = "local-candidate"


@dataclass(frozen=True, slots=True)
class MetricScores:
    exact_match: float
    keyword_recall: float
    groundedness: float
    relevance: float

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            _validate_score(name, value)

    @property
    def overall(self) -> float:
        values = (
            self.exact_match,
            self.keyword_recall,
            self.groundedness,
            self.relevance,
        )
        return sum(values) / len(values)


@dataclass(frozen=True, slots=True)
class RegressionThresholds:
    """Per-case quality gates. ``None`` disables a gate for that metric."""

    exact_match_min: float | None = None
    keyword_recall_min: float | None = 1.0
    groundedness_min: float | None = 0.8
    relevance_min: float | None = 0.7
    latency_ms_max: float | None = 2_000.0
    estimated_cost_usd_max: float | None = None

    def __post_init__(self) -> None:
        for name in (
            "exact_match_min",
            "keyword_recall_min",
            "groundedness_min",
            "relevance_min",
        ):
            value = getattr(self, name)
            if value is not None:
                _validate_score(name, value)
        for name in ("latency_ms_max", "estimated_cost_usd_max"):
            value = getattr(self, name)
            if value is not None and value < 0:
                raise ValueError(f"{name} cannot be negative")


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    case_id: str
    prompt: str
    candidate_answer: str
    expected_answer: str
    model: str
    metrics: MetricScores
    latency_ms: float
    usage: TokenUsage
    estimated_cost_usd: float
    passed: bool
    violations: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["metrics"]["overall"] = round(self.metrics.overall, 6)
        return payload

