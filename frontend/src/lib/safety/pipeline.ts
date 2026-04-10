import type { SafetyGatewayRunResponse, StageLatency } from "./types";

export type PipelineStageStatus = "idle" | "loading" | "complete" | "blocked";

export type PipelineStageDefinition = {
  key: string;
  label: string;
};

export type PipelineStage = PipelineStageDefinition & {
  status: PipelineStageStatus;
  latencyMs?: number;
};

export const PIPELINE_STAGES: PipelineStageDefinition[] = [
  { key: "normalize_source_input", label: "Source Adapters" },
  { key: "detect_and_tokenize_pii", label: "Privacy Engine" },
  { key: "retrieve_clinical_grounding", label: "Clinical Grounding" },
  { key: "orchestrate_ai_response", label: "AI Orchestration" },
  { key: "verify_output", label: "Verification and Guardrails" },
  { key: "create_audit_event", label: "Audit and Traceability" },
];

export function buildPipelineStages({
  activeStageIndex,
  isRunning,
  result,
}: {
  activeStageIndex: number | null;
  isRunning: boolean;
  result: SafetyGatewayRunResponse | null;
}): PipelineStage[] {
  return PIPELINE_STAGES.map((stage, index) => ({
    ...stage,
    status: getStageStatus(stage.key, index, activeStageIndex, isRunning, result),
    latencyMs: findLatency(result?.stage_latencies, stage.key),
  }));
}

function findLatency(latencies: StageLatency[] | undefined, stage: string) {
  return latencies?.find((latency) => latency.stage === stage)?.milliseconds;
}

function getStageStatus(
  key: string,
  index: number,
  activeStageIndex: number | null,
  isRunning: boolean,
  result: SafetyGatewayRunResponse | null,
): PipelineStageStatus {
  if (result) {
    if (key === "verify_output" && result.verification.final_status === "blocked") {
      return "blocked";
    }

    return "complete";
  }

  if (!isRunning || activeStageIndex === null) {
    return "idle";
  }

  if (index < activeStageIndex) {
    return "complete";
  }

  if (index === activeStageIndex) {
    return "loading";
  }

  return "idle";
}

