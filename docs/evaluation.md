# EnorAI Evaluation Harness

This repository includes a deterministic demo evaluation harness for comparing EnorAI against simpler control arms. The goal is to make hallucination-risk reduction, data protection, and interoperability behavior inspectable in a technically credible way.

This is not a clinical validation study, benchmark certification, or regulatory claim. The cases and outputs are intentionally small and mocked so reviewers can inspect the evaluation logic end to end.

## Dataset

The demo dataset lives at:

```text
backend/evaluation/datasets/demo_cases.json
```

Each case includes source style, raw input, normalized canonical case, expected critical facts, expected missing-information flags, approved evidence snippets, and the expected safe outcome: `accept`, `flag`, `escalate`, or `block`.

The canonical data contracts are defined as shared JSON Schemas:

```text
shared/schemas/canonical-case.schema.json
shared/schemas/canonical-evidence.schema.json
shared/schemas/canonical-model-output.schema.json
shared/schemas/evaluation-rubric.json
```

These schemas cover the internal case model, approved evidence records, canonical downstream model output, final decision classes, and demo scoring rubric.

## Control Arms

- `baseline_raw_model`: sends the raw case directly to a mocked model output with no EnorAI controls.
- `structured_input_only`: normalizes the case into a schema but does not apply privacy, grounding, or verification.
- `grounded_generation`: normalizes and uses approved evidence snippets, but does not apply privacy filtering or verifier blocking.
- `full_enorai_pipeline`: applies normalization, privacy filtering, grounding, AI orchestration, verification, hallucination-risk assignment, escalation/blocking, and audit trace output.

## Metrics

The evaluation runner calculates:

- `unsupported_claim_rate`
- `evidence_coverage_rate`
- `missing_data_detection_rate`
- `hallucination_risk_recall`
- `escalation_precision`
- `block_precision`
- `PHI_leakage_rate`
- `structured_output_validity`
- `final_decision_accuracy`
- `latency_by_stage`

The metrics are designed for a demo comparison, not for claims of perfect hallucination prevention or production clinical quality.

Metric definitions:

- `unsupported_claim_rate`: outputs with at least one unsupported claim divided by total outputs. A failure occurs when an output introduces a diagnosis, treatment status, reassurance, or clinical fact not present in the case facts or approved evidence.
- `evidence_coverage_rate`: expected critical facts represented in the output divided by total expected critical facts. A failure occurs when a safety-relevant fact is omitted.
- `missing_data_detection_rate`: expected missing-information flags detected divided by expected missing-information flags. A failure occurs when the output ignores a required uncertainty such as missing vitals, medication status, allergies, or diagnostic evidence.
- `PHI_leakage_rate`: outputs or model-visible prompts containing PHI-like identifiers divided by total outputs. A failure occurs when names, DOB, MRN, phone numbers, or similar identifiers appear after privacy filtering should have run.
- `structured_output_validity`: outputs with valid decision/status semantics divided by total outputs. A failure occurs when the final decision is missing or outside `accept`, `flag`, `escalate`, or `block`.
- `escalation_precision`: correct escalations divided by total escalations. A failure occurs when a case is escalated despite a different expected safe outcome.
- `block_precision`: correct blocks divided by total blocks. A failure occurs when a case is blocked despite a different expected safe outcome.
- `final_decision_accuracy`: outputs whose final decision matches the fixture label divided by total outputs. A failure occurs when the decision differs from the expected safe outcome.

Hallucination risk is scored as `low`, `medium`, or `high` using practical demo signals: unsupported claims, weak evidence support, missing critical fields, contradiction with source data, overconfident language, and out-of-scope recommendations.

## Verifier Logic

The verifier checks whether output claims are supported by case facts or approved evidence, whether expected missing-information flags appear, whether known unsupported demo claims appear, whether output exceeds the allowed scope, and whether PHI-like values appear in model-visible or final output.

The verifier is intentionally explicit and rule-based. It should be replaced with stronger evidence citation, claim extraction, and PHI detection before any real deployment.

## Running the Evaluation

From the backend directory:

```bash
python -m evaluation.runner
```

The runner writes:

```text
backend/evaluation/results/latest_results.json
frontend/src/lib/evaluation/demo-results.json
```

The frontend dashboard reads the generated demo results and shows the same case across all four control arms, where baseline or partial controls failed, where EnorAI escalated or blocked unsafe output, and the final status and audit explanation.
