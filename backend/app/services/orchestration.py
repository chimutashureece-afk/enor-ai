from app.models.stage_results import (
    AIOrchestrationResult,
    CanonicalModelOutput,
    ClinicalGroundingResult,
    PrivacyResult,
)


def orchestrate_ai_response(
    privacy: PrivacyResult,
    grounding: ClinicalGroundingResult,
) -> AIOrchestrationResult:
    if grounding.coverage == "insufficient":
        return AIOrchestrationResult(
            ai_api=None,
            draft_output="",
            canonical_output=CanonicalModelOutput(
                case_summary="No model output generated.",
                findings_used=[],
                missing_information=privacy.de_identified_case.missing_critical_fields,
                evidence_used=[],
                recommendation="Block output until sufficient grounding is available.",
                confidence=0.1,
                uncertainty_flags=["insufficient_grounding"],
                hallucination_risk="high",
                safety_status="blocked",
                final_decision="block",
                audit_explanation="AI orchestration blocked because grounding coverage was insufficient.",
            ),
            grounded=False,
            reason="No AI API selected because grounding coverage is insufficient.",
        )

    observations = "; ".join(privacy.de_identified_case.observations)
    draft_output = (
        "Draft grounded summary: "
        f"{observations}. Use only the supplied de-identified case facts."
    )

    evidence_ids = [evidence.evidence_id for evidence in grounding.grounding_basis]

    return AIOrchestrationResult(
        ai_api="demo-grounded-clinical-summary-api",
        draft_output=draft_output,
        canonical_output=CanonicalModelOutput(
            case_summary=draft_output,
            findings_used=privacy.de_identified_case.observations,
            missing_information=privacy.de_identified_case.missing_critical_fields,
            evidence_used=evidence_ids,
            recommendation="Use as a grounded draft only; review missing information before clinical use.",
            confidence=0.72 if privacy.risk_level != "high" else 0.58,
            uncertainty_flags=privacy.de_identified_case.missing_critical_fields,
            hallucination_risk="medium" if privacy.risk_level == "high" else "low",
            safety_status="escalated" if privacy.risk_level == "high" else "passed",
            final_decision="escalate" if privacy.risk_level == "high" else "accept",
            audit_explanation="Draft generated from de-identified case observations and approved demo evidence.",
        ),
        grounded=True,
        reason="Selected a mocked AI API for a grounded summarization task.",
    )
