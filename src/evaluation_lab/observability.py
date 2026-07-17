from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evaluation_lab.models import EvaluationResult


class JsonlTraceWriter:
    """Append one structured evaluation span per line for local inspection."""

    def __init__(self, path: str | Path, *, reset: bool = False) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if reset:
            self.path.write_text("", encoding="utf-8")

    def write(self, result: EvaluationResult) -> None:
        record = {"event": "evaluation.completed", **result.to_dict()}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


@dataclass(frozen=True, slots=True)
class EvaluationReport:
    results: tuple[EvaluationResult, ...]

    def summary(self) -> dict[str, Any]:
        count = len(self.results)
        if not count:
            return {
                "case_count": 0,
                "passed": 0,
                "failed": 0,
                "pass_rate": 0.0,
                "total_tokens": 0,
                "estimated_cost_usd": 0.0,
                "latency_ms": {"average": 0.0, "p95": 0.0},
                "metric_averages": {},
            }

        passed = sum(result.passed for result in self.results)
        latencies = sorted(result.latency_ms for result in self.results)
        p95_index = max(0, math.ceil(0.95 * count) - 1)
        metric_names = ("exact_match", "keyword_recall", "groundedness", "relevance")
        return {
            "case_count": count,
            "passed": passed,
            "failed": count - passed,
            "pass_rate": round(passed / count, 6),
            "total_tokens": sum(result.usage.total_tokens for result in self.results),
            "estimated_cost_usd": round(
                sum(result.estimated_cost_usd for result in self.results), 8
            ),
            "latency_ms": {
                "average": round(sum(latencies) / count, 3),
                "p95": round(latencies[p95_index], 3),
            },
            "metric_averages": {
                name: round(
                    sum(getattr(result.metrics, name) for result in self.results) / count,
                    6,
                )
                for name in metric_names
            },
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": self.summary(),
            "results": [result.to_dict() for result in self.results],
        }

    def write_json(self, path: str | Path) -> None:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(self.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

