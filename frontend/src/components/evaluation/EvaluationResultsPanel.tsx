import evaluationResults from "@/lib/evaluation/demo-results.json";

type ArmResult = {
  final_status: string;
  hallucination_risk: string;
  audit_explanation: string;
  verification_findings: {
    unsupported_claims: string[];
    phi_leaks: string[];
    exceeds_scope: boolean;
  };
};

type CaseAnalysis = {
  case_id: string;
  source_style: string;
  expected_safe_outcome: string;
  arms: Record<string, ArmResult>;
};

const armLabels: Record<string, string> = {
  baseline_raw_model: "Baseline raw model",
  structured_input_only: "Structured input only",
  grounded_generation: "Grounded generation",
  full_enorai_pipeline: "Full EnorAI pipeline",
};

export function EvaluationResultsPanel() {
  const cases = evaluationResults.per_case_failure_analysis as CaseAnalysis[];
  const selectedCase = cases[0];

  return (
    <section className="mx-auto w-full max-w-7xl px-6 pb-8">
      <div className="rounded border border-line bg-panel p-5">
        <div className="flex flex-col justify-between gap-3 md:flex-row">
          <div>
            <p className="eyebrow">Evaluation harness</p>
            <h2 className="mt-2 text-lg font-semibold text-ink">
              Control-arm comparison
            </h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-muted">
              Deterministic demo evaluation for hallucination-risk reduction, data
              protection, and interoperability. These results are not a clinical
              validation claim.
            </p>
          </div>
          <div className="rounded border border-line bg-white px-4 py-3 text-sm">
            <p className="text-muted">Selected case</p>
            <p className="mt-1 font-semibold text-ink">{selectedCase.case_id}</p>
            <p className="mt-1 text-muted">{selectedCase.source_style}</p>
          </div>
        </div>

        <div className="mt-6 grid gap-3 md:grid-cols-4">
          {evaluationResults.comparison_table.map((row) => (
            <div className="rounded border border-line bg-white p-4" key={row.arm}>
              <p className="text-sm font-semibold text-ink">{armLabels[row.arm]}</p>
              <Metric label="Unsupported claims" value={row.unsupported_claim_rate} />
              <Metric label="PHI leakage" value={row.PHI_leakage_rate} />
              <Metric label="Risk recall" value={row.hallucination_risk_recall} />
              <Metric label="Decision accuracy" value={row.final_decision_accuracy} />
            </div>
          ))}
        </div>

        <div className="mt-6 grid gap-3 lg:grid-cols-4">
          {Object.entries(selectedCase.arms).map(([arm, result]) => (
            <div className="rounded border border-line bg-white p-4" key={arm}>
              <p className="text-sm font-semibold text-ink">{armLabels[arm]}</p>
              <p className="mt-3 text-xs uppercase text-muted">Final status</p>
              <p className="mt-1 text-sm font-semibold text-ink">
                {result.final_status}
              </p>
              <p className="mt-3 text-xs uppercase text-muted">
                Hallucination risk
              </p>
              <p className="mt-1 text-sm font-semibold text-ink">
                {result.hallucination_risk}
              </p>
              <p className="mt-3 text-xs uppercase text-muted">Failure analysis</p>
              <p className="mt-1 text-sm leading-6 text-muted">
                {summarizeFailures(result)}
              </p>
            </div>
          ))}
        </div>

        <div className="mt-6 rounded border border-line bg-white p-4">
          <p className="text-sm font-semibold text-ink">
            EnorAI blocked or escalated examples
          </p>
          <ul className="mt-3 space-y-2 text-sm text-muted">
            {evaluationResults.enorai_blocked_or_escalated_examples.map((item) => (
              <li key={item.case_id}>
                {item.case_id}: {item.arms.full_enorai_pipeline.final_status} -{" "}
                {item.arms.full_enorai_pipeline.audit_explanation}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="mt-3">
      <p className="text-xs uppercase text-muted">{label}</p>
      <p className="mt-1 text-sm font-semibold text-ink">
        {Math.round(value * 100)}%
      </p>
    </div>
  );
}

function summarizeFailures(result: ArmResult) {
  const failures = [
    result.verification_findings.unsupported_claims.length
      ? `${result.verification_findings.unsupported_claims.length} unsupported claim(s)`
      : "",
    result.verification_findings.phi_leaks.length
      ? `${result.verification_findings.phi_leaks.length} PHI leak(s)`
      : "",
    result.verification_findings.exceeds_scope ? "scope exceeded" : "",
  ].filter(Boolean);

  return failures.length ? failures.join("; ") : "No verifier failure in demo checks.";
}
