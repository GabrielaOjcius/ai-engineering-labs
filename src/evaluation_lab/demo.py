from __future__ import annotations

import argparse
from pathlib import Path

from evaluation_lab.dataset import load_cases
from evaluation_lab.evaluator import EvaluationRunner, Evaluator, ModelPricing
from evaluation_lab.models import EvaluationCase, ModelResponse, RegressionThresholds, TokenUsage
from evaluation_lab.observability import EvaluationReport, JsonlTraceWriter


def local_candidate(case: EvaluationCase) -> ModelResponse:
    """Predictable stand-in: replace this callable with an OpenAI adapter later."""

    return ModelResponse(
        text=case.expected_answer,
        usage=TokenUsage(
            input_tokens=len(case.prompt.split()) + sum(len(item.split()) for item in case.context),
            output_tokens=len(case.expected_answer.split()),
        ),
        model="deterministic-demo-v1",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local LLM evaluation demo")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=Path("artifacts/evaluation-traces.jsonl"))
    parser.add_argument("--report", type=Path, default=Path("artifacts/evaluation-report.json"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    evaluator = Evaluator(
        thresholds=RegressionThresholds(),
        # Illustrative rates only; production pricing must come from configuration.
        pricing=ModelPricing(input_usd_per_million=0.15, output_usd_per_million=0.60),
    )
    results = EvaluationRunner(evaluator).run(
        load_cases(args.dataset),
        local_candidate,
        trace_writer=JsonlTraceWriter(args.trace, reset=True),
    )
    report = EvaluationReport(results)
    report.write_json(args.report)
    summary = report.summary()
    print(
        f"evaluated={summary['case_count']} passed={summary['passed']} "
        f"pass_rate={summary['pass_rate']:.0%} cost_usd={summary['estimated_cost_usd']:.8f}"
    )
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

