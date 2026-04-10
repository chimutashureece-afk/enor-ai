export type SourceType =
  | "openmrs"
  | "dhis2"
  | "whatsapp"
  | "csv"
  | "excel"
  | "rest_fhir";

export type RiskLevel = "low" | "medium" | "high";
export type GroundingCoverage = "strong" | "limited" | "insufficient";
export type InputChannel = "api" | "message" | "file_upload" | "rest_fhir";
export type OutputDecision = "accept" | "flag" | "escalate" | "block";
export type SafetyStatus = "passed" | "flagged" | "escalated" | "blocked";
export type FinalStatus =
  | "accepted"
  | "flagged"
  | "escalated_for_human_review"
  | "blocked";

export type SafetyGatewayRunRequest = {
  source_type: SourceType;
  raw_payload: string;
  patient_context: Record<string, unknown>;
  destination_intent: string;
};

export type CanonicalCase = {
  case_id: string;
  source_system: SourceType;
  input_channel: InputChannel;
  encounter_type: string;
  patient_context: Record<string, string | number | boolean | null>;
  symptoms: string[];
  history: string[];
  vitals: Record<string, string | number | null>;
  observations: string[];
  medications: string[];
  allergies: string[];
  lab_results: Record<string, string | number | null>;
  free_text_notes: string;
  structured_metadata: Record<string, string | number | boolean | null>;
  missing_critical_fields: string[];
  pii_flags: string[];
  source_trace: string[];
};

export type CanonicalEvidence = {
  evidence_id: string;
  source_type: "case_fact" | "local_protocol" | "clinical_guideline" | "program_rule";
  title: string;
  snippet: string;
  guideline_category: string;
  trust_level: "case_fact" | "local" | "external_reviewed" | "demo";
  applicable_conditions: string[];
  citation_metadata: Record<string, string | number | boolean | null>;
};

export type CanonicalModelOutput = {
  case_summary: string;
  findings_used: string[];
  missing_information: string[];
  evidence_used: string[];
  recommendation: string;
  confidence: number;
  uncertainty_flags: string[];
  hallucination_risk: RiskLevel;
  safety_status: SafetyStatus;
  final_decision: OutputDecision;
  audit_explanation: string;
};

export type StageLatency = {
  stage: string;
  milliseconds: number;
};

export type SafetyGatewayRunResponse = {
  request_id: string;
  product: string;
  tagline: string;
  raw_input: string;
  normalized_input: CanonicalCase;
  source_adapter: {
    adapter: SourceType;
    normalized_case: CanonicalCase;
    warnings: string[];
  };
  privacy: {
    redacted_payload: string;
    de_identified_case: CanonicalCase;
    tokenized_fields: Record<string, string[]>;
    pii_types_detected: string[];
    risk_level: RiskLevel;
  };
  grounding: {
    grounding_basis: Array<{
      evidence_id: string;
      source_type: CanonicalEvidence["source_type"];
      title: string;
      snippet: string;
      guideline_category: string;
      trust_level: CanonicalEvidence["trust_level"];
      applicable_conditions: string[];
      citation_metadata: Record<string, string | number | boolean | null>;
    }>;
    coverage: GroundingCoverage;
    warnings: string[];
  };
  orchestration: {
    ai_api: string | null;
    draft_output: string;
    canonical_output: CanonicalModelOutput;
    grounded: boolean;
    reason: string;
  };
  verification: {
    passed: boolean;
    hallucination_risk: RiskLevel;
    final_status: FinalStatus;
    reason: string;
    signals: string[];
  };
  audit_event: {
    event_id: string;
    action: string;
    final_status: FinalStatus;
    source_type: SourceType;
    destination_intent: string;
    ai_api: string | null;
    hallucination_risk: RiskLevel;
    trace: string[];
  };
  stage_latencies: StageLatency[];
  total_latency_ms: number;
};
