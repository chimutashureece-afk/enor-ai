# EnorAI

Healthcare AI safety and interoperability gateway.

EnorAI is a technical demo of a gateway layer for healthcare AI systems. It standardizes input from diverse health systems, protects sensitive data, grounds AI output in trusted case evidence, verifies responses for hallucination risk, and returns a consistent status that downstream systems can consume.

This repository is not a production healthcare system. It demonstrates a credible architecture and API shape for a safety gateway, with mocked services and explicit limitations.

## Problem

Healthcare AI integrations often need to accept data from different systems and formats, including EHR APIs, public-health systems, messaging intake, spreadsheets, and FHIR-style services. Without a safety and interoperability layer, teams risk sending inconsistent, identifiable, or insufficiently grounded payloads into AI systems.

EnorAI focuses on four concerns:

- Interoperability: map diverse source inputs into a canonical internal case schema.
- Data protection: de-identify sensitive values before AI orchestration.
- Grounding: constrain AI output to supplied case facts and demo evidence.
- Safety status: accept, flag, escalate for human review, or block output when grounding is insufficient.

The demo reduces hallucination risk by enforcing a grounded-output workflow. It does not claim perfect accuracy, clinical safety validation, or regulatory compliance.

## Current Demo

The demo contains:

- A Next.js dashboard in `frontend/` for submitting source payloads and viewing safety-gateway output.
- A FastAPI service in `backend/` with `POST /safety/run`.
- A deterministic evaluation harness in `backend/evaluation/` comparing EnorAI with simpler control arms.
- Architecture notes in `docs/`.

The backend endpoint accepts:

- `source_type`: `openmrs`, `dhis2`, `whatsapp`, `csv`, `excel`, or `rest_fhir`
- `raw_payload`
- `patient_context`
- `destination_intent`

It returns a structured canonical response containing:

- raw input
- normalized canonical case
- de-identified case
- grounding evidence
- AI orchestration result
- verification result
- hallucination risk
- final status
- audit event
- stage latency measurements

## Safety Gateway Flow

```text
Health-system source
  -> Source adapters
  -> Canonical data model
  -> Privacy engine
  -> Clinical grounding engine
  -> AI orchestration layer
  -> Verification and guardrails
  -> Audit and traceability
  -> Canonical safety response
```

## Core Layers

- Source adapters: normalize OpenMRS-style, DHIS2-style, WhatsApp, CSV, Excel, and generic REST/FHIR inputs into one internal shape.
- Canonical data model: represents the case as source system, input channel, encounter type, patient context, symptoms, history, vitals, observations, medications, allergies, labs, notes, missing critical fields, PII flags, and source trace.
- Privacy engine: tokenizes simple demo PII patterns for names, phone numbers, IDs, and date of birth.
- Clinical grounding engine: returns a mocked grounding basis that constrains what the AI output may use.
- AI orchestration layer: selects a mocked grounded clinical AI API and produces a draft response from de-identified case facts.
- Verification and guardrails: assigns hallucination risk and final status based on grounding and privacy signals.
- Audit and traceability: returns an audit event with source, intent, AI API label, hallucination risk, final status, and trace markers.

## Project Structure

```text
enor-ai/
  backend/
    app/
      api/        FastAPI route definitions
      core/       Product metadata and API configuration
      models/     Pydantic request, response, and stage-result models
      services/   Modular safety gateway stage functions
    requirements.txt
  frontend/
    src/app/       Next.js app entry
    src/components Modular dashboard components
    src/hooks/     Dashboard orchestration hooks
    src/lib/       Safety API client, types, and stage utilities
  docs/
    architecture.md
    evaluation.md
  shared/
    schemas/       JSON Schemas for canonical case, evidence, model output, and evaluation rubric
```

## Local Development

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard runs at `http://localhost:3000` and calls the backend at `http://127.0.0.1:8000` by default. Set `NEXT_PUBLIC_ENORAI_API_URL` if the API is hosted elsewhere.

### Evaluation Harness

```bash
cd backend
python -m evaluation.runner
```

The runner produces aggregate metrics, per-case failure analysis, a comparison table, and examples where the full EnorAI pipeline escalated or blocked unsafe output. The output is written to `backend/evaluation/results/latest_results.json` and mirrored to `frontend/src/lib/evaluation/demo-results.json` for the dashboard.

## Demo Limitations

- Source adapters are mocked and do not parse full OpenMRS, DHIS2, FHIR, CSV, or Excel specifications.
- PII detection uses simple regular expressions, not a clinical-grade de-identification engine.
- Grounding evidence is mocked and does not retrieve from a clinical knowledge base.
- AI orchestration does not call external model providers.
- Verification and hallucination-risk scoring are deterministic demo heuristics.
- The evaluation harness is a small deterministic comparison, not a clinical validation benchmark.
- Audit events are returned in the response and are not persisted.
- No database, authentication, authorization, tenant isolation, secrets management, monitoring, or deployment hardening is included.
- The project has not been validated for HIPAA, clinical safety, regulatory compliance, or production deployment.

## Roadmap

Near-term technical work:

- Add tests for each safety-gateway service and `POST /safety/run`.
- Add schema validation tests and versioning for canonical case and canonical response contracts.
- Replace mocked adapters with explicit OpenMRS, DHIS2, FHIR, CSV, and Excel mapping boundaries.
- Add structured evidence retrieval interfaces for grounding.
- Expand verification checks for unsupported claims, missing citations, and conflicting evidence.

Later platform work:

- Add real authentication, authorization, tenant boundaries, and secrets management.
- Persist audit events with retention and review workflows.
- Add provider adapter interfaces and response-side verification before downstream delivery.
- Add telemetry for normalization failures, privacy risk, grounding coverage, hallucination risk, and final status.
- Define deployment, security, and compliance requirements before any production use.
