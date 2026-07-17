from __future__ import annotations

import json
from pathlib import Path

from evaluation_lab.models import EvaluationCase


def load_cases(path: str | Path) -> tuple[EvaluationCase, ...]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("evaluation dataset must be a JSON list")
    return tuple(
        EvaluationCase(
            id=item["id"],
            prompt=item["prompt"],
            expected_answer=item["expected_answer"],
            context=tuple(item.get("context", ())),
            required_keywords=tuple(item.get("required_keywords", ())),
            tags=tuple(item.get("tags", ())),
        )
        for item in payload
    )

