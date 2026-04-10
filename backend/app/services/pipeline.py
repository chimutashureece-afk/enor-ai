from collections.abc import Callable
from time import perf_counter
from typing import TypeVar
from uuid import uuid4

from app.core.config import PRODUCT_NAME, PRODUCT_TAGLINE
from app.models.requests import SafetyGatewayRunRequest
from app.models.responses import SafetyGatewayRunResponse, StageLatency
from app.services.audit import create_audit_event
from app.services.grounding import retrieve_clinical_grounding
from app.services.orchestration import orchestrate_ai_response
from app.services.privacy import detect_and_tokenize_pii
from app.services.source_adapters import normalize_source_input
from app.services.verification import verify_output

T = TypeVar("T")


def _measure(stage: str, latencies: list[StageLatency], callback: Callable[[], T]) -> T:
    started_at = perf_counter()
    result = callback()
    elapsed_ms = round((perf_counter() - started_at) * 1000, 3)
    latencies.append(StageLatency(stage=stage, milliseconds=elapsed_ms))
    return result


def run_safety_gateway_pipeline(request: SafetyGatewayRunRequest) -> SafetyGatewayRunResponse:
    request_id = f"req_{uuid4().hex}"
    latencies: list[StageLatency] = []
    started_at = perf_counter()

    source_adapter = _measure(
        "normalize_source_input",
        latencies,
        lambda: normalize_source_input(request),
    )
    privacy = _measure(
        "detect_and_tokenize_pii",
        latencies,
        lambda: detect_and_tokenize_pii(source_adapter.normalized_case),
    )
    grounding = _measure(
        "retrieve_clinical_grounding",
        latencies,
        lambda: retrieve_clinical_grounding(privacy),
    )
    orchestration = _measure(
        "orchestrate_ai_response",
        latencies,
        lambda: orchestrate_ai_response(privacy, grounding),
    )
    verification = _measure(
        "verify_output",
        latencies,
        lambda: verify_output(privacy, grounding, orchestration),
    )
    audit_event = _measure(
        "create_audit_event",
        latencies,
        lambda: create_audit_event(request, source_adapter, orchestration, verification),
    )

    total_latency_ms = round((perf_counter() - started_at) * 1000, 3)

    return SafetyGatewayRunResponse(
        request_id=request_id,
        product=PRODUCT_NAME,
        tagline=PRODUCT_TAGLINE,
        raw_input=request.raw_payload,
        normalized_input=source_adapter.normalized_case,
        source_adapter=source_adapter,
        privacy=privacy,
        grounding=grounding,
        orchestration=orchestration,
        verification=verification,
        audit_event=audit_event,
        stage_latencies=latencies,
        total_latency_ms=total_latency_ms,
    )
