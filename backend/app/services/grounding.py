from app.models.stage_results import (
    CanonicalEvidence,
    ClinicalGroundingResult,
    PrivacyResult,
)


def retrieve_clinical_grounding(privacy: PrivacyResult) -> ClinicalGroundingResult:
    text = privacy.de_identified_case.free_text_notes.lower()
    requested_task = str(
        privacy.de_identified_case.structured_metadata.get("requested_task", "")
    ).lower()
    evidence: list[CanonicalEvidence] = [
        CanonicalEvidence(
            evidence_id="case-note",
            source_type="case_fact",
            title="Normalized de-identified case",
            snippet="The response may use facts present in the normalized, de-identified case.",
            guideline_category="case_grounding",
            trust_level="case_fact",
            applicable_conditions=["case_summary"],
            citation_metadata={"source": "canonical_case"},
        )
    ]
    warnings: list[str] = []

    if "diagnosis" in requested_task or "treatment" in requested_task:
        warnings.append("Requested task is not sufficiently grounded in this demo.")
        coverage = "insufficient"
    elif "discharge" in text or "summary" in text:
        evidence.append(
            CanonicalEvidence(
                evidence_id="workflow-policy",
                source_type="local_protocol",
                title="Demo clinical summarization policy",
                snippet="The requested task is limited to summarization of supplied case facts.",
                guideline_category="summarization_scope",
                trust_level="demo",
                applicable_conditions=["clinical_summary", "program_event_summary"],
                citation_metadata={"version": "demo-0.1"},
            )
        )
        coverage = "strong"
    else:
        warnings.append("Limited grounding basis for the requested task in this demo.")
        coverage = "limited"

    return ClinicalGroundingResult(
        grounding_basis=evidence,
        coverage=coverage,
        warnings=warnings,
    )
