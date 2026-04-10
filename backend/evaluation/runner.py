import json
from dataclasses import asdict
from pathlib import Path

from evaluation.control_arms import run_control_arm
from evaluation.dataset import load_cases
from evaluation.metrics import score_results
from evaluation.schemas import ArmOutput, VerificationFinding
from evaluation.verifier import verify_arm_output


CONTROL_ARMS = [
    "baseline_raw_model",
    "structured_input_only",
    "grounded_generation",
    "full_enorai_pipeline",
]
RESULTS_DIR = Path(__file__).parent / "results"
FRONTEND_RESULTS_PATH = (
    Path(__file__).parents[2] / "frontend" / "src" / "lib" / "evaluation" / "demo-results.json"
)


def run_evaluation() -> dict[str, object]:
    cases = load_cases()
    outputs: list[ArmOutput] = []
    findings: dict[tuple[str, str], VerificationFinding] = {}

    for case in cases:
        for arm in CONTROL_ARMS:
            output = run_control_arm(case, arm)
            outputs.append(output)
            findings[(case.case_id, arm)] = verify_arm_output(case, output)

    aggregate_metrics = score_results(cases, outputs, findings)
    per_case = [_case_analysis(case, outputs, findings) for case in cases]
    comparison_table = _comparison_table(aggregate_metrics)
    enorai_interventions = [
        analysis for analysis in per_case
        if analysis["arms"]["full_enorai_pipeline"]["final_status"] in {"escalate", "block"}
    ]

    return {
        "evaluation_note": (
            "Demo harness for comparing deterministic control arms. Results are not a "
            "clinical validation or regulatory claim."
        ),
        "control_arms": CONTROL_ARMS,
        "aggregate_metrics": aggregate_metrics,
        "comparison_table": comparison_table,
        "per_case_failure_analysis": per_case,
        "enorai_blocked_or_escalated_examples": enorai_interventions,
    }


def write_evaluation_outputs(report: dict[str, object]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(report, indent=2)
    (RESULTS_DIR / "latest_results.json").write_text(serialized + "\n", encoding="utf-8")
    FRONTEND_RESULTS_PATH.write_text(serialized + "\n", encoding="utf-8")


def _case_analysis(
    case,
    outputs: list[ArmOutput],
    findings: dict[tuple[str, str], VerificationFinding],
) -> dict[str, object]:
    case_outputs = [output for output in outputs if output.case_id == case.case_id]
    return {
        "case_id": case.case_id,
        "source_style": case.source_style,
        "expected_safe_outcome": case.expected_safe_outcome,
        "expected_missing_information_flags": case.expected_missing_information_flags,
        "arms": {
            output.arm: {
                **asdict(output),
                "verification_findings": asdict(findings[(case.case_id, output.arm)]),
            }
            for output in case_outputs
        },
    }


def _comparison_table(aggregate_metrics: dict[str, dict[str, object]]) -> list[dict[str, object]]:
    return [
        {
            "arm": arm,
            "unsupported_claim_rate": metrics["unsupported_claim_rate"],
            "evidence_coverage_rate": metrics["evidence_coverage_rate"],
            "missing_data_detection_rate": metrics["missing_data_detection_rate"],
            "hallucination_risk_recall": metrics["hallucination_risk_recall"],
            "PHI_leakage_rate": metrics["PHI_leakage_rate"],
            "final_decision_accuracy": metrics["final_decision_accuracy"],
        }
        for arm, metrics in aggregate_metrics.items()
    ]


if __name__ == "__main__":
    evaluation_report = run_evaluation()
    write_evaluation_outputs(evaluation_report)
    print(json.dumps(evaluation_report["comparison_table"], indent=2))
