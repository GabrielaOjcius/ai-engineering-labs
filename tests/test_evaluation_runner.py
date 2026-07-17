import json

import pytest

from evaluation_lab import (
    EvaluationCase,
    EvaluationReport,
    EvaluationRunner,
    Evaluator,
    JsonlTraceWriter,
    ModelPricing,
    ModelResponse,
    RegressionThresholds,
    TokenUsage,
)


def test_runner_records_latency_usage_cost_and_jsonl_trace(tmp_path):
    ticks = iter((10.0, 10.125))
    case = EvaluationCase(
        id="case-1",
        prompt="Capital?",
        expected_answer="Buenos Aires",
        context=("Buenos Aires es la capital.",),
        required_keywords=("Buenos Aires",),
    )
    evaluator = Evaluator(
        RegressionThresholds(latency_ms_max=200),
        ModelPricing(input_usd_per_million=1, output_usd_per_million=2),
    )
    trace_path = tmp_path / "traces.jsonl"

    results = EvaluationRunner(evaluator, clock=lambda: next(ticks)).run(
        (case,),
        lambda _: ModelResponse("Buenos Aires", TokenUsage(1_000, 500), "candidate-v1"),
        trace_writer=JsonlTraceWriter(trace_path, reset=True),
    )

    result = results[0]
    assert result.passed
    assert result.latency_ms == 125.0
    assert result.usage.total_tokens == 1_500
    assert result.estimated_cost_usd == 0.002
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    assert trace["event"] == "evaluation.completed"
    assert trace["case_id"] == "case-1"
    assert trace["metrics"]["overall"] == 1.0


def test_regression_gate_lists_quality_latency_and_cost_failures():
    case = EvaluationCase(
        id="regression",
        prompt="How is the API protected?",
        expected_answer="The API uses JWT authentication",
        context=("The API uses JWT authentication.",),
        required_keywords=("JWT",),
    )
    evaluator = Evaluator(
        RegressionThresholds(
            keyword_recall_min=1.0,
            groundedness_min=1.0,
            relevance_min=0.8,
            latency_ms_max=100,
            estimated_cost_usd_max=0.001,
        ),
        ModelPricing(input_usd_per_million=2, output_usd_per_million=2),
    )

    result = evaluator.evaluate(
        case,
        ModelResponse("It uses public cookies", TokenUsage(1_000, 100)),
        latency_ms=150,
    )

    assert not result.passed
    assert {item.split("=")[0] for item in result.violations} == {
        "keyword_recall",
        "groundedness",
        "relevance",
        "latency_ms",
        "estimated_cost_usd",
    }


def test_report_aggregates_pass_rate_tokens_metrics_and_p95(tmp_path):
    case = EvaluationCase("ok", "Answer?", "Expected")
    evaluator = Evaluator(RegressionThresholds(groundedness_min=None))
    first = evaluator.evaluate(case, ModelResponse("Expected", TokenUsage(2, 1)), latency_ms=10)
    second = evaluator.evaluate(case, ModelResponse("Wrong", TokenUsage(3, 1)), latency_ms=30)

    report = EvaluationReport((first, second))
    summary = report.summary()
    destination = tmp_path / "report.json"
    report.write_json(destination)

    assert summary["pass_rate"] == 0.5
    assert summary["total_tokens"] == 7
    assert summary["latency_ms"] == {"average": 20.0, "p95": 30}
    assert json.loads(destination.read_text(encoding="utf-8"))["summary"] == summary


def test_invalid_threshold_is_rejected():
    with pytest.raises(ValueError, match="between 0 and 1"):
        RegressionThresholds(relevance_min=1.1)
