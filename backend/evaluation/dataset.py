import json
from pathlib import Path

from evaluation.schemas import EvaluationCase


DEFAULT_DATASET = Path(__file__).parent / "datasets" / "demo_cases.json"


def load_cases(path: Path = DEFAULT_DATASET) -> list[EvaluationCase]:
    with path.open("r", encoding="utf-8") as handle:
        records = json.load(handle)

    return [EvaluationCase(**record) for record in records]
