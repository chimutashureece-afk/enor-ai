from pydantic import BaseModel

from app.models.stage_results import (
    AuditEvent,
    AIOrchestrationResult,
    CanonicalCase,
    ClinicalGroundingResult,
    PrivacyResult,
    SourceAdapterResult,
    VerificationResult,
)


class StageLatency(BaseModel):
    stage: str
    milliseconds: float


class SafetyGatewayRunResponse(BaseModel):
    request_id: str
    product: str
    tagline: str
    raw_input: str
    normalized_input: CanonicalCase
    source_adapter: SourceAdapterResult
    privacy: PrivacyResult
    grounding: ClinicalGroundingResult
    orchestration: AIOrchestrationResult
    verification: VerificationResult
    audit_event: AuditEvent
    stage_latencies: list[StageLatency]
    total_latency_ms: float

