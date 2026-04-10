from pydantic import BaseModel, Field

from app.models.common import (
    EvidenceSourceType,
    EvidenceTrustLevel,
    FinalStatus,
    GroundingCoverage,
    InputChannel,
    OutputDecision,
    RiskLevel,
    SafetyStatus,
    SourceType,
)


class CanonicalCase(BaseModel):
    case_id: str
    source_system: SourceType
    input_channel: InputChannel
    encounter_type: str
    patient_context: dict[str, str | float | int | bool | None]
    symptoms: list[str]
    history: list[str]
    vitals: dict[str, str | float | int | None]
    observations: list[str]
    medications: list[str]
    allergies: list[str]
    lab_results: dict[str, str | float | int | None]
    free_text_notes: str
    structured_metadata: dict[str, str | float | int | bool | None]
    missing_critical_fields: list[str]
    pii_flags: list[str]
    source_trace: list[str]


class SourceAdapterResult(BaseModel):
    adapter: SourceType
    normalized_case: CanonicalCase
    warnings: list[str]


class PrivacyResult(BaseModel):
    redacted_payload: str
    de_identified_case: CanonicalCase
    tokenized_fields: dict[str, list[str]]
    pii_types_detected: list[str]
    risk_level: RiskLevel


class CanonicalEvidence(BaseModel):
    evidence_id: str
    source_type: EvidenceSourceType
    title: str
    snippet: str
    guideline_category: str
    trust_level: EvidenceTrustLevel
    applicable_conditions: list[str]
    citation_metadata: dict[str, str | float | int | bool | None]


class CanonicalModelOutput(BaseModel):
    case_summary: str
    findings_used: list[str]
    missing_information: list[str]
    evidence_used: list[str]
    recommendation: str
    confidence: float = Field(..., ge=0, le=1)
    uncertainty_flags: list[str]
    hallucination_risk: RiskLevel
    safety_status: SafetyStatus
    final_decision: OutputDecision
    audit_explanation: str


class ClinicalGroundingResult(BaseModel):
    grounding_basis: list[CanonicalEvidence]
    coverage: GroundingCoverage
    warnings: list[str]


class AIOrchestrationResult(BaseModel):
    ai_api: str | None
    draft_output: str
    canonical_output: CanonicalModelOutput
    grounded: bool
    reason: str


class VerificationResult(BaseModel):
    passed: bool
    hallucination_risk: RiskLevel
    final_status: FinalStatus
    reason: str
    signals: list[str]


class AuditEvent(BaseModel):
    event_id: str
    action: str = "safety_gateway.run"
    final_status: FinalStatus
    source_type: SourceType
    destination_intent: str
    ai_api: str | None
    hallucination_risk: RiskLevel
    trace: list[str]

