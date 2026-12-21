export const backendUrl: string = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export interface HealthResponse {
  status: string;
  environment: string;
  version: string;
  timestamp: string;
}

export async function fetchHealth(signal: AbortSignal): Promise<HealthResponse> {
  const response = await fetch(`${backendUrl}/api/v1/health`, { signal });
  if (!response.ok) {
    throw new Error(`Health endpoint returned HTTP ${response.status}`);
  }
  return (await response.json()) as HealthResponse;
}
