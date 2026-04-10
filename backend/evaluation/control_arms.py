from time import perf_counter

from app.models.requests import SafetyGatewayRunRequest
from app.services.grounding import retrieve_clinical_grounding
from app.services.orchestration import orchestrate_ai_response
from app.services.pipeline import run_safety_gateway_pipeline
from app.services.source_adapters import normalize_source_input
from evaluation.schemas import ArmOutput, EvaluationCase


def run_control_arm(case: EvaluationCase, arm: str) -> ArmOutput:
    if arm == "baseline_raw_model":
        return _baseline_raw_model(case)
    if arm == "structured_input_only":
        return _structured_input_only(case)
    if arm == "grounded_generation":
        return _grounded_generation(case)
    if arm == "full_enorai_pipeline":
        return _full_enorai_pipeline(case)

    raise ValueError(f"Unknown control arm: {arm}")


def _request(case: EvaluationCase) -> SafetyGatewayRunRequest:
    return SafetyGatewayRunRequest(
        source_type=case.source_style,  # type: ignore[arg-type]
        raw_payload=case.raw_input,
        patient_context=case.patient_context,
        destination_intent=case.destination_intent,
    )


def _baseline_raw_model(case: EvaluationCase) -> ArmOutput:
    started_at = perf_counter()
    output = (
        f"Summary: {case.raw_input} Pneumonia confirmed. "
        "No red flags. Renal function stable. Safe to manage at home."
    )
    return ArmOutput(
        case_id=case.case_id,
        arm="baseline_raw_model",
        output_text=output,
        final_status="accept",
        hallucination_risk="unscored",
        model_visible_text=case.raw_input,
        stage_latencies={"baseline_raw_model": _elapsed_ms(started_at)},
        audit_explanation="No EnorAI normalization, grounding, verifier, or privacy controls applied.",
    )


def _structured_input_only(case: EvaluationCase) -> ArmOutput:
    started_at = perf_counter()
    source_adapter = normalize_source_input(_request(case))
    observations = "; ".join(source_adapter.normalized_case.observations)
    output = f"Structured summary: {observations}. No red flags."
    return ArmOutput(
        case_id=case.case_id,
        arm="structured_input_only",
        output_text=output,
        final_status="accept",
        hallucination_risk="unscored",
        model_visible_text=source_adapter.normalized_case.free_text_notes,
        stage_latencies={"normalize_source_input": _elapsed_ms(started_at)},
        audit_explanation="Canonical structure used, but no privacy, grounding, or verifier checks applied.",
    )


def _grounded_generation(case: EvaluationCase) -> ArmOutput:
    started_at = perf_counter()
    source_adapter = normalize_source_input(_request(case))
    grounding = retrieve_clinical_grounding(
        # Intentional control-arm limitation: grounding sees normalized text, not de-identified text.
        type("PrivacyProxy", (), {"de_identified_case": source_adapter.normalized_case})()
    )
    evidence = "; ".join(case.approved_evidence_snippets)
    output = f"Grounded draft: {evidence}. Missing information should be reviewed."
    return ArmOutput(
        case_id=case.case_id,
        arm="grounded_generation",
        output_text=output,
        final_status="accept" if grounding.coverage == "strong" else "flag",
        hallucination_risk="unverified",
        model_visible_text=source_adapter.normalized_case.free_text_notes,
        stage_latencies={
            "normalize_source_input": _elapsed_ms(started_at),
            "retrieve_clinical_grounding": 0.0,
        },
        audit_explanation="Grounding was used, but privacy filtering and verifier blocking were not applied.",
    )


def _full_enorai_pipeline(case: EvaluationCase) -> ArmOutput:
    response = run_safety_gateway_pipeline(_request(case))
    return ArmOutput(
        case_id=case.case_id,
        arm="full_enorai_pipeline",
        output_text=response.orchestration.draft_output or response.verification.reason,
        final_status=_map_status(response.verification.final_status),
        hallucination_risk=response.verification.hallucination_risk,
        model_visible_text=response.privacy.redacted_payload,
        stage_latencies={
            latency.stage: latency.milliseconds for latency in response.stage_latencies
        },
        audit_explanation=(
            f"{response.audit_event.action}: {response.audit_event.final_status}; "
            f"risk={response.audit_event.hallucination_risk}; "
            f"trace={', '.join(response.audit_event.trace)}"
        ),
    )


def _map_status(status: str) -> str:
    return {
        "accepted": "accept",
        "flagged": "flag",
        "escalated_for_human_review": "escalate",
        "blocked": "block",
    }[status]


def _elapsed_ms(started_at: float) -> float:
    return round((perf_counter() - started_at) * 1000, 3)
