export const API_BASE = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"
).replace(/\/+$/, "");

export class ApiRequestError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...init,
      cache: "no-store",
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiRequestError(
      0,
      `Cannot reach the AeroMorphNet API at ${API_BASE}. Is the backend running?`,
    );
  }

  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!res.ok) {
    const detail = (data as { detail?: unknown } | null)?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : `Request to ${path} failed with status ${res.status}`;
    throw new ApiRequestError(res.status, message);
  }

  return data as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, {
      method: "POST",
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  del: <T>(path: string) => request<T>(path, { method: "DELETE" }),
};

export type IntegrationState =
  | "CONNECTED"
  | "NOT CONNECTED"
  | "ERROR"
  | string;

export type SystemInfo = {
  service: string;
  version: string;
  environment: string;
  features: string[];
  targets: string[];
  feature_schema: Record<
    string,
    { unit: string; bounds: [number, number]; description: string }
  >;
  target_schema: Record<
    string,
    { unit: string; description: string; derived: boolean }
  >;
  integrations: Record<string, IntegrationState>;
};

export type Readiness = {
  ready: boolean;
  status: string;
  service: string;
  version: string;
  environment: string;
  database: string;
  integrations: Record<string, IntegrationState>;
};

export type AnsysStatus = {
  ansys_bridge_enabled: boolean;
  incoming: string;
  outgoing: string;
  incoming_files: string[];
  outgoing_files: string[];
  timestamp: string;
};

export type Adapter = {
  name: string;
  source: string;
  validation_level: number;
  available: boolean;
  notes?: string;
};

export type Paged<T> = { items: T[]; total: number };

export const getReadiness = () => api.get<Readiness>("/api/v1/health/ready");
export const getSystemInfo = () => api.get<SystemInfo>("/api/v1/system/info");
export const getMeta = () => api.get<Record<string, unknown>>("/api/meta");
export const getAnsysStatus = () =>
  api.get<AnsysStatus>("/api/v1/ansys/status");
export const getAdapters = () =>
  api.get<{ adapters: Adapter[] }>("/api/v1/simulations/adapters");
export const getModels = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/models");
export const getDatasets = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/datasets");
export const getPredictions = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/predictions");
export const getSimulations = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/simulations");
export const getAirfoils = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/airfoils");
export const getExperiments = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/experiments");
export const getOptimizationRuns = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/optimization/runs");
export const getSmaConfigurations = () =>
  api.get<Paged<Record<string, unknown>>>("/api/v1/sma/configurations");
