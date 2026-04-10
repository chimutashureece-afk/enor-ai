import type { CanonicalCase, SafetyGatewayRunResponse } from "@/lib/safety/types";

export function ResultsPanel({
  result,
  error,
}: {
  result: SafetyGatewayRunResponse | null;
  error: string | null;
}) {
  return (
    <section className="space-y-5">
      <div>
        <p className="eyebrow">Results panel</p>
        <h2 className="mt-2 text-lg font-semibold text-ink">
          Structured safety output
        </h2>
      </div>

      {error ? (
        <div className="rounded border border-signal bg-white px-4 py-3 text-sm text-signal">
          {error}
        </div>
      ) : null}

      {!result ? (
        <div className="rounded border border-line bg-white px-4 py-10 text-center text-sm text-muted">
          Run the safety gateway demo to inspect normalization, de-identification,
          grounding, verification, hallucination risk, and final status.
        </div>
      ) : (
        <div className="space-y-4">
          <ResultBlock title="Raw input">
            <pre className="whitespace-pre-wrap text-sm leading-6">
              {result.raw_input}
            </pre>
          </ResultBlock>

          <ResultBlock title="Normalized input">
            <CanonicalCaseView value={result.normalized_input} />
          </ResultBlock>

          <ResultBlock title="De-identified input">
            <pre className="whitespace-pre-wrap text-sm leading-6">
              {result.privacy.redacted_payload}
            </pre>
          </ResultBlock>

          <ResultBlock title="Retrieved evidence / grounding basis">
            <ul className="space-y-3 text-sm text-muted">
              {result.grounding.grounding_basis.map((evidence) => (
                <li key={evidence.evidence_id}>
                  <span className="font-semibold text-ink">{evidence.title}</span>
                  <br />
                  {evidence.snippet}
                </li>
              ))}
            </ul>
          </ResultBlock>

          <ResultBlock title="AI output">
            <pre className="whitespace-pre-wrap text-sm leading-6">
              {result.orchestration.draft_output || result.orchestration.reason}
            </pre>
          </ResultBlock>

          <div className="grid gap-3 sm:grid-cols-2">
            <Metric label="Verification result" value={result.verification.passed ? "Passed" : "Blocked"} />
            <Metric label="AI API" value={result.orchestration.ai_api ?? "Blocked"} />
            <Metric
              label="Hallucination risk"
              value={result.verification.hallucination_risk}
            />
            <Metric label="Grounding coverage" value={result.grounding.coverage} />
            <Metric label="Risk level" value={result.privacy.risk_level} />
            <Metric label="Final status" value={result.verification.final_status} />
            <Metric
              label="Latency"
              value={`${result.total_latency_ms.toFixed(3)} ms`}
            />
          </div>

          <ResultBlock title="Audit summary">
            <dl className="space-y-2 text-sm">
              <Row label="Event ID" value={result.audit_event.event_id} />
              <Row label="Status" value={result.audit_event.final_status} />
              <Row label="Action" value={result.audit_event.action} />
              <Row label="Intent" value={result.audit_event.destination_intent} />
            </dl>
          </ResultBlock>

          <ResultBlock title="Verification signals">
            <ul className="space-y-2 text-sm text-muted">
              {result.verification.signals.map((signal) => (
                <li key={signal}>{signal}</li>
              ))}
            </ul>
          </ResultBlock>
        </div>
      )}
    </section>
  );
}

function CanonicalCaseView({ value }: { value: CanonicalCase }) {
  return (
    <dl className="space-y-2 text-sm">
      <Row label="Case ID" value={value.case_id} />
      <Row label="Source" value={value.source_system} />
      <Row label="Channel" value={value.input_channel} />
      <Row label="Encounter" value={value.encounter_type} />
      <Row label="Facts" value={value.observations.join(" | ")} />
      <Row label="Missing" value={value.missing_critical_fields.join(" | ") || "None detected"} />
    </dl>
  );
}

function ResultBlock({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="rounded border border-line bg-white px-4 py-4">
      <p className="mb-3 text-sm font-semibold text-ink">{title}</p>
      {children}
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-line bg-white px-4 py-3">
      <p className="text-xs uppercase text-muted">{label}</p>
      <p className="mt-2 text-sm font-semibold capitalize text-ink">{value}</p>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid gap-2 sm:grid-cols-[96px_1fr]">
      <dt className="text-muted">{label}</dt>
      <dd className="break-words text-ink">{value}</dd>
    </div>
  );
}
