"""Deterministic LLM evaluation and local observability primitives."""

from evaluation_lab.dataset import load_cases
from evaluation_lab.evaluator import EvaluationRunner, Evaluator, ModelPricing
from evaluation_lab.metrics import score_case
from evaluation_lab.models import (
    EvaluationCase,
    EvaluationResult,
    MetricScores,
    ModelResponse,
    RegressionThresholds,
    TokenUsage,
)
from evaluation_lab.observability import EvaluationReport, JsonlTraceWriter

__all__ = [
    "EvaluationCase",
    "EvaluationReport",
    "EvaluationResult",
    "EvaluationRunner",
    "Evaluator",
    "JsonlTraceWriter",
    "MetricScores",
    "ModelPricing",
    "ModelResponse",
    "RegressionThresholds",
    "TokenUsage",
    "load_cases",
    "score_case",
]
