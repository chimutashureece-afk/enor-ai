from uuid import uuid4

from app.models.requests import SafetyGatewayRunRequest
from app.models.stage_results import (
    AIOrchestrationResult,
    AuditEvent,
    SourceAdapterResult,
    VerificationResult,
)


def create_audit_event(
    request: SafetyGatewayRunRequest,
    source_adapter: SourceAdapterResult,
    orchestration: AIOrchestrationResult,
    verification: VerificationResult,
) -> AuditEvent:
    return AuditEvent(
        event_id=f"audit_{uuid4().hex}",
        final_status=verification.final_status,
        source_type=request.source_type,
        destination_intent=request.destination_intent,
        ai_api=orchestration.ai_api,
        hallucination_risk=verification.hallucination_risk,
        trace=[
            f"adapter:{source_adapter.adapter}",
            f"case:{source_adapter.normalized_case.case_id}",
            f"status:{verification.final_status}",
        ],
    )
