from fastapi import APIRouter

from app.models.requests import SafetyGatewayRunRequest
from app.models.responses import SafetyGatewayRunResponse
from app.services.pipeline import run_safety_gateway_pipeline

router = APIRouter(prefix="/safety", tags=["safety-gateway"])


@router.post("/run", response_model=SafetyGatewayRunResponse)
def run_safety_gateway(request: SafetyGatewayRunRequest) -> SafetyGatewayRunResponse:
    return run_safety_gateway_pipeline(request)

