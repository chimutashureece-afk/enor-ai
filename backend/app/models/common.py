from typing import Literal


RiskLevel = Literal["low", "medium", "high"]
SourceType = Literal["openmrs", "dhis2", "whatsapp", "csv", "excel", "rest_fhir"]
InputChannel = Literal["api", "message", "file_upload", "rest_fhir"]
FinalStatus = Literal["accepted", "flagged", "escalated_for_human_review", "blocked"]
GroundingCoverage = Literal["strong", "limited", "insufficient"]
OutputDecision = Literal["accept", "flag", "escalate", "block"]
SafetyStatus = Literal["passed", "flagged", "escalated", "blocked"]
EvidenceSourceType = Literal["case_fact", "local_protocol", "clinical_guideline", "program_rule"]
EvidenceTrustLevel = Literal["case_fact", "local", "external_reviewed", "demo"]

