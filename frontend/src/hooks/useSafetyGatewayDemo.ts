"use client";

import { useMemo, useState } from "react";

import { runSafetyGatewayDemo } from "@/lib/safety/client";
import {
  DEFAULT_DESTINATION_INTENT,
  DEFAULT_MESSAGE_INPUT,
  DEFAULT_PATIENT_CONTEXT,
  DEFAULT_RAW_INPUT,
  DEFAULT_SOURCE_TYPE,
} from "@/lib/safety/demo-inputs";
import { parsePatientContext } from "@/lib/safety/patient-context";
import { PIPELINE_STAGES, buildPipelineStages } from "@/lib/safety/pipeline";
import type {
  SafetyGatewayRunRequest,
  SafetyGatewayRunResponse,
  SourceType,
} from "@/lib/safety/types";

export function useSafetyGatewayDemo() {
  const [rawInput, setRawInput] = useState(DEFAULT_RAW_INPUT);
  const [messageInput, setMessageInput] = useState(DEFAULT_MESSAGE_INPUT);
  const [jsonPayload, setJsonPayload] = useState(DEFAULT_PATIENT_CONTEXT);
  const [sourceType, setSourceType] = useState<SourceType>(
    DEFAULT_SOURCE_TYPE,
  );
  const [destinationIntent, setDestinationIntent] = useState(
    DEFAULT_DESTINATION_INTENT,
  );
  const [activeStageIndex, setActiveStageIndex] = useState<number | null>(null);
  const [result, setResult] = useState<SafetyGatewayRunResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isRunning, setIsRunning] = useState(false);

  const stages = useMemo(
    () => buildPipelineStages({ activeStageIndex, isRunning, result }),
    [activeStageIndex, isRunning, result],
  );

  async function runDemo() {
    setIsRunning(true);
    setError(null);
    setResult(null);
    setActiveStageIndex(0);

    const interval = setInterval(() => {
      setActiveStageIndex((current) => {
        if (current === null) {
          return 0;
        }

        return Math.min(current + 1, PIPELINE_STAGES.length - 1);
      });
    }, 220);

    try {
      const payload: SafetyGatewayRunRequest = {
        source_type: sourceType,
        raw_payload: `${rawInput}\n\n${messageInput}`,
        patient_context: parsePatientContext(jsonPayload),
        destination_intent: destinationIntent,
      };
      const response = await runSafetyGatewayDemo(payload);
      setResult(response);
      setActiveStageIndex(PIPELINE_STAGES.length - 1);
    } catch (caughtError) {
      const message =
        caughtError instanceof Error
          ? caughtError.message
          : "Unable to run safety gateway demo.";
      setError(message);
      setActiveStageIndex(null);
    } finally {
      clearInterval(interval);
      setIsRunning(false);
    }
  }

  return {
    destinationIntent,
    error,
    isRunning,
    jsonPayload,
    messageInput,
    rawInput,
    result,
    sourceType,
    stages,
    runDemo,
    setDestinationIntent,
    setJsonPayload,
    setMessageInput,
    setRawInput,
    setSourceType,
  };
}

