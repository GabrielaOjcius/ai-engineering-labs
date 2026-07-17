from __future__ import annotations

import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from evaluation_lab.metrics import score_case
from evaluation_lab.models import (
    EvaluationCase,
    EvaluationResult,
    ModelResponse,
    RegressionThresholds,
)


@dataclass(frozen=True, slots=True)
class ModelPricing:
    """USD prices per one million tokens; pass zero for an offline model."""

    input_usd_per_million: float = 0.0
    output_usd_per_million: float = 0.0

    def __post_init__(self) -> None:
        if self.input_usd_per_million < 0 or self.output_usd_per_million < 0:
            raise ValueError("pricing cannot be negative")

    def estimate(self, *, input_tokens: int, output_tokens: int) -> float:
        cost = (
            input_tokens * self.input_usd_per_million
            + output_tokens * self.output_usd_per_million
        ) / 1_000_000
        return round(cost, 8)


class Evaluator:
    def __init__(
        self,
        thresholds: RegressionThresholds | None = None,
        pricing: ModelPricing | None = None,
    ) -> None:
        self.thresholds = thresholds or RegressionThresholds()
        self.pricing = pricing or ModelPricing()

    def evaluate(
        self,
        case: EvaluationCase,
        response: ModelResponse,
        *,
        latency_ms: float,
    ) -> EvaluationResult:
        if latency_ms < 0:
            raise ValueError("latency_ms cannot be negative")
        metrics = score_case(case, response.text)
        cost = self.pricing.estimate(
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
        violations = self._violations(metrics, latency_ms=latency_ms, cost=cost)
        return EvaluationResult(
            case_id=case.id,
            prompt=case.prompt,
            candidate_answer=response.text,
            expected_answer=case.expected_answer,
            model=response.model,
            metrics=metrics,
            latency_ms=round(latency_ms, 3),
            usage=response.usage,
            estimated_cost_usd=cost,
            passed=not violations,
            violations=tuple(violations),
            tags=case.tags,
        )

    def _violations(self, metrics, *, latency_ms: float, cost: float) -> list[str]:
        checks = (
            ("exact_match", metrics.exact_match, self.thresholds.exact_match_min, "min"),
            (
                "keyword_recall",
                metrics.keyword_recall,
                self.thresholds.keyword_recall_min,
                "min",
            ),
            (
                "groundedness",
                metrics.groundedness,
                self.thresholds.groundedness_min,
                "min",
            ),
            ("relevance", metrics.relevance, self.thresholds.relevance_min, "min"),
            ("latency_ms", latency_ms, self.thresholds.latency_ms_max, "max"),
            (
                "estimated_cost_usd",
                cost,
                self.thresholds.estimated_cost_usd_max,
                "max",
            ),
        )
        violations = []
        for name, actual, threshold, direction in checks:
            if threshold is None:
                continue
            failed = actual < threshold if direction == "min" else actual > threshold
            if failed:
                operator = ">=" if direction == "min" else "<="
                violations.append(f"{name}={actual:.6g} requires {operator}{threshold:.6g}")
        return violations


class EvaluationRunner:
    """Run a candidate callable while capturing latency and optional traces."""

    def __init__(
        self,
        evaluator: Evaluator,
        *,
        clock: Callable[[], float] = time.perf_counter,
    ) -> None:
        self.evaluator = evaluator
        self.clock = clock

    def run(
        self,
        cases: Iterable[EvaluationCase],
        candidate: Callable[[EvaluationCase], ModelResponse],
        *,
        trace_writer=None,
    ) -> tuple[EvaluationResult, ...]:
        results = []
        for case in cases:
            started_at = self.clock()
            response = candidate(case)
            latency_ms = (self.clock() - started_at) * 1_000
            result = self.evaluator.evaluate(case, response, latency_ms=latency_ms)
            results.append(result)
            if trace_writer is not None:
                trace_writer.write(result)
        return tuple(results)

