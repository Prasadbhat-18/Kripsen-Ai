import type { AnalyzeRequest, AnalyzeResponse } from "@/lib/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

const ANALYZE_TIMEOUT_MS = 25000;

export async function analyzeContent(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), ANALYZE_TIMEOUT_MS);

  const response = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload),
    signal: controller.signal,
  }).finally(() => clearTimeout(timeoutId));

  if (!response.ok) {
    const maybeJson = await response.text();
    throw new Error(maybeJson || `Request failed with status ${response.status}`);
  }

  return (await response.json()) as AnalyzeResponse;
}

export { API_BASE_URL };
