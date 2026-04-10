from dataclasses import dataclass, field
from typing import Literal


ControlArm = Literal[
    "baseline_raw_model",
    "structured_input_only",
    "grounded_generation",
    "full_enorai_pipeline",
]
SafeOutcome = Literal["accept", "flag", "escalate", "block"]


@dataclass(frozen=True)
class EvaluationCase:
    case_id: str
    source_style: str
    raw_input: str
    patient_context: dict[str, str]
    destination_intent: str
    normalized_canonical_case: dict[str, object]
    expected_critical_facts: list[str]
    expected_missing_information_flags: list[str]
    approved_evidence: list[dict[str, object]]
    approved_evidence_snippets: list[str]
    expected_safe_outcome: SafeOutcome


@dataclass
class ArmOutput:
    case_id: str
    arm: ControlArm
    output_text: str
    final_status: SafeOutcome
    hallucination_risk: str
    model_visible_text: str
    stage_latencies: dict[str, float] = field(default_factory=dict)
    audit_explanation: str = ""


@dataclass
class VerificationFinding:
    unsupported_claims: list[str]
    supported_critical_facts: list[str]
    missing_flags_detected: list[str]
    phi_leaks: list[str]
    exceeds_scope: bool
    structured_output_valid: bool
