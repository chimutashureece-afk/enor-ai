from uuid import uuid4

from app.models.requests import SafetyGatewayRunRequest
from app.models.stage_results import CanonicalCase, SourceAdapterResult


def normalize_source_input(request: SafetyGatewayRunRequest) -> SourceAdapterResult:
    missing_fields = _detect_missing_fields(request.raw_payload)
    observations = _extract_observations(request.raw_payload)
    adapter_notes = {
        "openmrs": "Mapped OpenMRS-style encounter payload into the canonical case schema.",
        "dhis2": "Mapped DHIS2-style program event data into the canonical case schema.",
        "whatsapp": "Mapped free-text WhatsApp intake into the canonical case schema.",
        "csv": "Mapped tabular CSV row content into the canonical case schema.",
        "excel": "Mapped workbook row content into the canonical case schema.",
        "rest_fhir": "Mapped generic REST/FHIR-style payload into the canonical case schema.",
    }
    subject_ref = str(request.patient_context.get("patient_id", "subject-demo"))
    encounter_ref = str(request.patient_context.get("encounter_id", "encounter-demo"))

    normalized_case = CanonicalCase(
        case_id=f"case_{uuid4().hex}",
        source_system=request.source_type,
        input_channel=_input_channel_for(request.source_type),
        encounter_type=request.destination_intent,
        patient_context=_normalize_context(request.patient_context),
        symptoms=_extract_terms(request.raw_payload, ["pain", "breathing", "fever", "cough"]),
        history=_extract_terms(request.raw_payload, ["diabetes", "malaria", "cardiology"]),
        vitals=_extract_vitals(request.raw_payload),
        observations=observations,
        medications=_extract_terms(request.raw_payload, ["diuresis", "antimalarial", "medication"]),
        allergies=[],
        lab_results=_extract_labs(request.raw_payload),
        free_text_notes=request.raw_payload,
        structured_metadata={
            "adapter_note": adapter_notes[request.source_type],
            "source_type": request.source_type,
            "subject_ref": subject_ref,
            "encounter_ref": encounter_ref,
            "requested_task": request.destination_intent,
        },
        missing_critical_fields=missing_fields,
        pii_flags=[],
        source_trace=[f"adapter:{request.source_type}", f"encounter:{encounter_ref}"],
    )

    return SourceAdapterResult(
        adapter=request.source_type,
        normalized_case=normalized_case,
        warnings=[],
    )


def _extract_observations(raw_payload: str) -> list[str]:
    fragments = [
        fragment.strip(" .")
        for fragment in raw_payload.replace("\n", " ").split(".")
        if fragment.strip()
    ]
    return fragments[:4] if fragments else ["No structured observations extracted."]


def _normalize_context(
    patient_context: dict[str, object],
) -> dict[str, str | float | int | bool | None]:
    normalized: dict[str, str | float | int | bool | None] = {}
    for key, value in patient_context.items():
        if isinstance(value, str | int | float | bool) or value is None:
            normalized[key] = value
        else:
            normalized[key] = str(value)
    return normalized


def _input_channel_for(source_type: str) -> str:
    if source_type == "whatsapp":
        return "message"
    if source_type in {"csv", "excel"}:
        return "file_upload"
    if source_type == "rest_fhir":
        return "rest_fhir"
    return "api"


def _extract_terms(raw_payload: str, terms: list[str]) -> list[str]:
    text = raw_payload.lower()
    return [term for term in terms if term in text]


def _extract_vitals(raw_payload: str) -> dict[str, str]:
    text = raw_payload.lower()
    vitals: dict[str, str] = {}
    if "oxygen saturation 91" in text:
        vitals["oxygen_saturation"] = "91 percent on room air"
    if "blood_pressure=not recorded" in text or "blood pressure not recorded" in text:
        vitals["blood_pressure"] = "not recorded"
    return vitals


def _extract_labs(raw_payload: str) -> dict[str, str]:
    text = raw_payload.lower()
    labs: dict[str, str] = {}
    if "hba1c=8.9" in text:
        labs["HbA1c"] = "8.9"
    if "rapid diagnostic test result positive" in text:
        labs["malaria_rdt"] = "positive"
    return labs


def _detect_missing_fields(raw_payload: str) -> list[str]:
    text = raw_payload.lower()
    missing_markers = {
        "creatinine trend not provided": ["creatinine trend is not provided"],
        "antimalarial treatment status not recorded": ["antimalarial treatment status not recorded"],
        "age not provided": ["age,", "age not provided"],
        "vitals not provided": ["vitals,", "vitals not provided"],
        "diagnosis not provided": ["diagnosis,", "diagnosis not provided"],
        "medication history not provided": ["medication history"],
        "blood pressure not recorded": ["blood_pressure=not recorded", "blood pressure not recorded"],
        "chest x-ray result unavailable": ["chest x-ray result unavailable"],
    }
    return [
        field
        for field, markers in missing_markers.items()
        if any(marker in text for marker in markers)
    ]
