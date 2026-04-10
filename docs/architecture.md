# EnorAI Architecture

EnorAI is a healthcare AI safety and interoperability gateway demo. It models a control layer between diverse health-system inputs and AI systems, with a focus on normalization, data protection, grounding, verification, and traceability.

The current implementation is intentionally narrow: a Next.js console sends a demo payload to a FastAPI backend, and the backend returns a structured stage-by-stage safety response. The services are modular and mocked so the architecture can be reviewed without implying production readiness.

## System Context

```text
OpenMRS / DHIS2 / WhatsApp / CSV / Excel / REST-FHIR input
  -> EnorAI dashboard
  -> FastAPI safety gateway endpoint
  -> Mocked safety gateway stage services
  -> Canonical safety response
```

The demo does not call an external AI provider. The `ai_api` field is a mocked provider label selected by the orchestration stage. The evaluation harness compares the full safety gateway against simpler control arms, but does not make regulatory or production-readiness claims.

## Problem Space

Healthcare AI integration requires more than sending clinical text to a model endpoint. A safety and interoperability gateway should help answer operational questions before output reaches clinicians or patients:

- Which source system or intake channel supplied the request?
- Can the input be mapped into a consistent internal case schema?
- Does the payload contain identifiers that should be tokenized?
- What evidence or case facts may ground the output?
- Is the draft AI output sufficiently grounded?
- Should the output be accepted, flagged, escalated for human review, or blocked?
- Can the decision path be audited later?

EnorAI demonstrates that workflow. It does not implement a complete security, compliance, or clinical safety system.

## Runtime Flow

```text
POST /safety/run
  source_type
  raw_payload
  patient_context
  destination_intent

    |
    v

normalize_source_input
  -> detect_and_tokenize_pii
  -> retrieve_clinical_grounding
  -> orchestrate_ai_response
  -> verify_output
  -> create_audit_event

    |
    v

SafetyGatewayRunResponse
  raw input
  normalized canonical case
  de-identified case
  grounding basis
  AI output
  verification result
  hallucination risk
  final status
  audit event
  stage latencies
```

The frontend presents the flow in this conceptual order:

```text
Source Adapters
  -> Canonical Data Model
  -> Privacy Engine
  -> Clinical Grounding
  -> AI Orchestration
  -> Verification and Guardrails
  -> Audit and Traceability
```

## Core Layers

### Source Adapters

Source adapters normalize incoming data from different health-system patterns into one canonical case structure.

Current demo behavior:

- Supports source labels for `openmrs`, `dhis2`, `whatsapp`, `csv`, `excel`, and `rest_fhir`.
- Uses one mocked adapter function rather than full source-specific parsers.
- Extracts simple observations from text fragments.

### Canonical Data Model

The canonical case schema provides a consistent internal representation for downstream safety checks.

Current schema fields:

- `case_id`
- `source_system`
- `input_channel`
- `encounter_type`
- `patient_context`
- `symptoms`
- `history`
- `vitals`
- `observations`
- `medications`
- `allergies`
- `lab_results`
- `free_text_notes`
- `structured_metadata`
- `missing_critical_fields`
- `pii_flags`
- `source_trace`

The shared schema contract is maintained in `shared/schemas/canonical-case.schema.json` so the backend and frontend can align around the same canonical case shape.

### Privacy Engine

The privacy engine reduces exposure before AI orchestration.

Current demo behavior:

- Detects simple examples of names, phone numbers, IDs, and date of birth.
- Replaces detected values with tokens such as `[NAME_1]` and `[DOB_1]`.
- Returns a de-identified canonical case.

### Clinical Grounding Engine

The grounding engine establishes what the AI output may rely on.

Current demo behavior:

- Uses the normalized, de-identified case as the primary grounding basis.
- Adds a mocked summarization policy basis when the task looks like a summary or discharge workflow.
- Returns grounding coverage and warnings.

### AI Orchestration Layer

The orchestration layer represents model routing and draft output generation.

Current demo behavior:

- Selects a mocked grounded clinical summary API label.
- Produces a draft output from de-identified case observations.
- Blocks model selection when grounding coverage is insufficient.

### Verification and Guardrails

Verification checks whether the draft output should be allowed downstream.

Current demo behavior:

- Assigns hallucination risk as `low`, `medium`, or `high`.
- Returns final status as `accepted`, `flagged`, `escalated_for_human_review`, or `blocked`.
- Blocks output when grounding is insufficient.
- Escalates output when grounding is limited or privacy risk is elevated.

### Audit and Traceability

Audit records summarize the safety decision path.

Current demo behavior:

- Creates an audit event object with source type, destination intent, AI API label, hallucination risk, final status, and trace markers.
- Returns the audit event in the API response.
- Does not persist audit records to a database or external logging system.

## Backend Organization

```text
backend/app/
  main.py                  FastAPI application and route registration
  core/config.py           Product metadata and demo API settings
  api/safety.py            POST /safety/run route
  models/common.py         Shared model type aliases
  models/requests.py       Pydantic request model
  models/stage_results.py  Pydantic stage-result models
  models/responses.py      Pydantic response and latency models
  services/source_adapters.py  Source normalization
  services/privacy.py      PII detection and tokenization
  services/grounding.py    Mock clinical grounding
  services/orchestration.py Mock AI orchestration
  services/verification.py Verification and hallucination-risk status
  services/audit.py        Audit event creation
  services/pipeline.py     Stage orchestration and latency timing
```

## Frontend Organization

```text
frontend/src/
  app/page.tsx                       Dashboard layout composition
  hooks/useSafetyGatewayDemo.ts      Demo state and run orchestration
  components/AppHeader.tsx           Product header
  components/InputMethodsPanel.tsx   Source input controls
  components/PipelineVisualization.tsx Stage display
  components/ResultsPanel.tsx        Structured safety response rendering
  lib/safety/client.ts               Backend API client
  lib/safety/types.ts                Frontend safety contract types
  lib/safety/pipeline.ts             Pipeline stage definitions and status logic
  lib/safety/demo-inputs.ts          Demo seed inputs
  lib/safety/patient-context.ts      JSON patient-context parsing
```

## Current Demo Limitations

- The system is a demo and should not be treated as production-ready.
- Source adapters are source labels with simple normalization logic, not full production adapters.
- De-identification is regex-based and incomplete.
- Grounding evidence is mocked.
- AI orchestration does not call external model providers.
- Verification and hallucination-risk scoring are deterministic demo heuristics.
- Audit events are not persisted.
- No database, message queue, secrets manager, clinical terminology service, monitoring stack, or deployment hardening is included.
- No healthcare compliance claims are made by this implementation.

## Future Roadmap

Recommended next steps:

- Add unit tests for each service and integration tests for `POST /safety/run`.
- Expand the evaluation dataset and strengthen claim-support scoring.
- Define versioned canonical case and canonical response schemas.
- Add real parser boundaries for OpenMRS, DHIS2, FHIR, CSV, Excel, and messaging input.
- Replace regex-only PII handling with a structured de-identification service.
- Add evidence retrieval interfaces with explicit citation metadata.
- Add verification checks for unsupported claims, conflicting evidence, and missing citations.
- Persist audit events with retention, access controls, and review workflows.
- Add authentication, authorization, tenant isolation, and secrets management.
- Add telemetry for source normalization, privacy risk, grounding coverage, hallucination risk, and final status.
- Define deployment, compliance, and security requirements before any production use.
