from typing import Any

from pydantic import BaseModel, Field

from app.models.common import SourceType


class SafetyGatewayRunRequest(BaseModel):
    source_type: SourceType = Field(
        ...,
        examples=["openmrs"],
        description="Source adapter used to normalize the incoming payload.",
    )
    raw_payload: str = Field(
        ...,
        min_length=1,
        description="Healthcare-related payload before normalization and safety checks.",
    )
    patient_context: dict[str, Any] = Field(
        default_factory=dict,
        description="Structured patient context supplied by the source system.",
    )
    destination_intent: str = Field(
        ...,
        examples=["clinical_summary"],
        description="Intended AI use case or downstream consumer purpose.",
    )

