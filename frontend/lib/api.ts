/**
 * Typed API client. Every network call to the ThatContract backend goes
 * through here. Base URL comes from NEXT_PUBLIC_API_BASE.
 *
 * Errors are normalized to ApiClientError carrying { message, hint, status }
 * so the UI can render friendly, actionable error states (e.g. Ollama down).
 */
import type {
  AskRequest,
  AskResponse,
  ClauseExplainRequest,
  ClauseExplainResponse,
  CompareRequest,
  ComparisonReport,
  ContractReport,
  ContractSummary,
  DemoSample,
  OllamaStatus,
  ReportFormat,
} from "./types";

export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE?.replace(/\/$/, "") ||
  "http://localhost:8000";

export class ApiClientError extends Error {
  hint?: string;
  status?: number;
  constructor(message: string, hint?: string, status?: number) {
    super(message);
    this.name = "ApiClientError";
    this.hint = hint;
    this.status = status;
  }
}

/** Builds an absolute API URL for a given path (which should start with /api). */
export function apiUrl(path: string): string {
  return `${API_BASE}${path}`;
}

async function parseError(res: Response): Promise<ApiClientError> {
  let message = `Request failed (${res.status}).`;
  let hint: string | undefined;
  try {
    const data = (await res.json()) as { error?: string; hint?: string };
    if (data?.error) message = data.error;
    if (data?.hint) hint = data.hint;
  } catch {
    /* non-JSON error body — keep the default message */
  }
  return new ApiClientError(message, hint, res.status);
}

/** Wraps fetch with normalized error handling + network-failure friendliness. */
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(apiUrl(path), init);
  } catch {
    throw new ApiClientError(
      "Could not reach ThatContract's local service.",
      "Make sure the backend is running on " + API_BASE + "."
    );
  }
  if (!res.ok) {
    throw await parseError(res);
  }
  return (await res.json()) as T;
}

// ── Health & environment ──────────────────────────────────────

export function getHealth(): Promise<{ status: string; service: string }> {
  return request("/api/health");
}

export function getOllama(): Promise<OllamaStatus> {
  return request("/api/ollama");
}

// ── Analysis ──────────────────────────────────────────────────

export function analyze(
  file: File,
  model?: string
): Promise<ContractReport> {
  const form = new FormData();
  form.append("file", file);
  if (model) form.append("model", model);
  return request("/api/analyze", { method: "POST", body: form });
}

// ── Contracts (history + detail) ──────────────────────────────

export function listContracts(): Promise<ContractSummary[]> {
  return request("/api/contracts");
}

export function getContract(id: string): Promise<ContractReport> {
  return request(`/api/contracts/${encodeURIComponent(id)}`);
}

export function deleteContract(id: string): Promise<{ deleted: boolean }> {
  return request(`/api/contracts/${encodeURIComponent(id)}`, {
    method: "DELETE",
  });
}

export function deleteAllData(): Promise<{ deleted: boolean }> {
  return request("/api/data", { method: "DELETE" });
}

// ── Clause explanation ────────────────────────────────────────

export function explainClause(
  body: ClauseExplainRequest
): Promise<ClauseExplainResponse> {
  return request("/api/clause/explain", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

// ── Ask ───────────────────────────────────────────────────────

export function ask(body: AskRequest): Promise<AskResponse> {
  return request("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

// ── Compare ───────────────────────────────────────────────────

export function compare(body: CompareRequest): Promise<ComparisonReport> {
  return request("/api/compare", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

// ── Demo ──────────────────────────────────────────────────────

export function listDemos(): Promise<DemoSample[]> {
  return request("/api/demo");
}

export function analyzeDemo(
  key: string,
  model?: string
): Promise<ContractReport> {
  return request(`/api/demo/${encodeURIComponent(key)}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(model ? { model } : {}),
  });
}

// ── Report export ─────────────────────────────────────────────

/** Absolute URL for a downloadable/openable report in the given format. */
export function reportUrl(id: string, format: ReportFormat): string {
  return apiUrl(
    `/api/report/${encodeURIComponent(id)}?format=${encodeURIComponent(format)}`
  );
}
