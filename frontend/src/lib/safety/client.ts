import type { SafetyGatewayRunRequest, SafetyGatewayRunResponse } from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_ENORAI_API_URL ?? "http://127.0.0.1:8000";

export async function runSafetyGatewayDemo(
  payload: SafetyGatewayRunRequest,
): Promise<SafetyGatewayRunResponse> {
  const response = await fetch(`${API_BASE_URL}/safety/run`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Safety gateway request failed with ${response.status}`);
  }

  return response.json() as Promise<SafetyGatewayRunResponse>;
}

