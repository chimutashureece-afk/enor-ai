from app.models.stage_results import (
    AIOrchestrationResult,
    ClinicalGroundingResult,
    PrivacyResult,
    VerificationResult,
)


def verify_output(
    privacy: PrivacyResult,
    grounding: ClinicalGroundingResult,
    orchestration: AIOrchestrationResult,
) -> VerificationResult:
    signals = ["de_identified_case_available", "grounding_checked"]

    if not orchestration.grounded:
        return VerificationResult(
            passed=False,
            hallucination_risk="high",
            final_status="blocked",
            reason="Response blocked because no sufficient grounding basis was available.",
            signals=signals + ["insufficient_grounding"],
        )

    if grounding.coverage == "insufficient":
        return VerificationResult(
            passed=False,
            hallucination_risk="high",
            final_status="blocked",
            reason="Response blocked because grounding coverage is insufficient.",
            signals=signals + ["insufficient_grounding"],
        )

    if grounding.coverage == "limited" or privacy.risk_level == "high":
        return VerificationResult(
            passed=True,
            hallucination_risk="medium",
            final_status="escalated_for_human_review",
            reason=(
                "Response is grounded in supplied case facts but requires review due to "
                "limited evidence coverage or elevated privacy risk."
            ),
            signals=signals + ["human_review_required"],
        )

    if privacy.risk_level == "medium":
        return VerificationResult(
            passed=True,
            hallucination_risk="low",
            final_status="flagged",
            reason="Response is grounded but flagged because limited PII was detected and tokenized.",
            signals=signals + ["privacy_flag_applied"],
        )

    return VerificationResult(
        passed=True,
        hallucination_risk="low",
        final_status="accepted",
        reason="Response is grounded in the normalized case and passed demo verification checks.",
        signals=signals + ["grounded_output_accepted"],
    )
